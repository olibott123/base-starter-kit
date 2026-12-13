"""The one way work runs (DESIGN.md section 4). Every run is one `runs` row from start to end.
  py core/run.py status | stop | backup | morning | watch | weekly | <section> <action> [args]
A section's actions are the functions in .claude/skills/<section>/<section>.py.
"""
import datetime as dt
import importlib.util
import os
import sys
import threading
import traceback

import psutil

import db

SKILLS = os.path.join(db.ROOT, ".claude", "skills")
TIMEOUT = 300
# Timed runs: (section, action) steps; a step whose section isn't built yet is skipped (so 'mail' is just an example).
TIMED = {"morning": [("core", "backup"), ("notes", "today")],
         "watch": [("notes", "watch")],
         "weekly": [("mail", "clean")]}
LIMITS = {"CLAUDE.md": 100, "HARD_LINES.md": 20, "core": 300, "section": 300, "SKILL.md": 80}

def section(name: str):
    if not name.isidentifier() or name.startswith("_"):
        return None
    path = os.path.join(SKILLS, name, f"{name}.py")
    if not os.path.exists(path):
        return None
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def call(sec: str, action: str, args: list) -> object:
    if sec == "core":
        return {"backup": db.backup, "stop": stop}[action](*args)
    if sec == "timed":
        return steps(action)
    mod = section(sec)
    fn = getattr(mod,action,None)
    if action.startswith("_") or not callable(fn) or getattr(fn,"__module__",None)!=sec:
        raise SystemExit(f"error: no action '{action}' in section '{sec}'")
    return fn(*args)

def run(sec: str, action: str, args: list, timed: bool = False) -> object:
    con = db.connect()
    me = psutil.Process()
    rid = con.execute("INSERT INTO runs (started, section, action, pid, pid_born) VALUES (?,?,?,?,?)",
                      (db.now(), sec, action, me.pid, me.create_time())).lastrowid

    def end(state: str, detail: str = "") -> None:
        con.execute("UPDATE runs SET ended=?, state=?, detail=? WHERE id=?", (db.now(), state, detail[:2000], rid))

    if timed:  # a hung timed run must not sit there all night
        def overrun():
            end("killed", f"over {TIMEOUT}s")
            os._exit(2)
        t = threading.Timer(TIMEOUT, overrun)
        t.daemon = True
        t.start()
    try:
        out = call(sec, action, args)
    except BaseException as e:
        end("failed", "".join(traceback.format_exception_only(type(e), e)).strip())
        raise
    end("ok", "" if out is None else str(out))
    return out

def alive(row) -> bool:
    """True only if the recorded PID is still the same process (PIDs get reused)."""
    try:
        return abs(psutil.Process(row["pid"]).create_time() - row["pid_born"]) < 1
    except (psutil.NoSuchProcess, TypeError):
        return False

def running(con) -> list:
    rows = con.execute("SELECT * FROM runs WHERE state='running'").fetchall()
    for r in rows:
        if not alive(r) and r["pid"] != os.getpid():
            con.execute("UPDATE runs SET state='failed', ended=?, detail='died without finishing' WHERE id=?",
                        (db.now(), r["id"]))
    return [r for r in rows if alive(r) and r["pid"] != os.getpid()]

def timed(name: str) -> None:
    con = db.connect()
    if any(r["section"] == "timed" for r in running(con)):
        return  # never two at once
    con.execute("DELETE FROM runs WHERE started < ?", ((dt.datetime.now() - dt.timedelta(days=90)).isoformat(),))
    run("timed", name, [], timed=True)

def steps(name: str) -> str:
    done = []
    for sec, action in TIMED[name]:
        if sec == "core" or section(sec) is not None:
            try:
                run(sec, action, [])
                done.append(f"{sec} {action}")
            except BaseException:
                done.append(f"{sec} {action} FAILED")  # its own row says why; the next step still runs
    return ", ".join(done) or "nothing built yet"

def stop() -> str:
    con = db.connect()
    gone = []
    for r in running(con):
        psutil.Process(r["pid"]).terminate()
        con.execute("UPDATE runs SET state='killed', ended=?, detail='stopped on request' WHERE id=?", (db.now(), r["id"]))
        gone.append(f"{r['section']} {r['action']} (pid {r['pid']})")
    return "stopped: " + ", ".join(gone) if gone else "nothing running"

def lines(path: str) -> int:
    with open(path, encoding="utf-8") as f:
        return sum(1 for _ in f)

def sizes() -> list:
    out = [(f, lines(os.path.join(db.ROOT, f)), LIMITS[f]) for f in ("CLAUDE.md", "HARD_LINES.md")]
    core = os.path.join(db.ROOT, "core")
    out.append(("core", sum(lines(os.path.join(core, f)) for f in os.listdir(core) if f.endswith(".py")), LIMITS["core"]))
    for name in sorted(os.listdir(SKILLS)) if os.path.isdir(SKILLS) else []:
        for f, lim in ((f"{name}.py", "section"), ("SKILL.md", "SKILL.md")):
            p = os.path.join(SKILLS, name, f)
            if os.path.exists(p):
                out.append((f"{name}/{f}", lines(p), LIMITS[lim]))
    return out

def status() -> str:
    con = db.connect()
    out = ["Running: " + (", ".join(f"{r['section']} {r['action']} since {r['started'][11:16]}"
                                    for r in running(con)) or "nothing")]
    bad = con.execute("SELECT * FROM runs WHERE state IN ('failed','killed') AND started > ? ORDER BY started",
                      ((dt.datetime.now() - dt.timedelta(days=1)).isoformat(),)).fetchall()
    out += [f"Failed {r['started'][5:16]}: {r['section']} {r['action']}: {r['detail']}" for r in bad]
    for n in con.execute("SELECT * FROM notes WHERE state='open' ORDER BY due_at IS NULL, due_at").fetchall():
        out.append(f"Waiting ({n['id']}): {n['text']}" + (f" (due {n['due_at'][:16]})" if n["due_at"] else ""))
    if (total := con.execute("SELECT count(*) FROM jobs").fetchone()[0]):
        applied = con.execute("SELECT count(*) FROM jobs WHERE applied_at IS NOT NULL").fetchone()[0]
        out.append(f"Jobs tracked: {total} | applications confirmed: {applied}")
    unsure = con.execute("SELECT count(*) FROM sends WHERE state='unsure'").fetchone()[0]
    out += [f"Unsure sends to check: {unsure}"] if unsure else []
    over = [f"{n} {c}/{lim}" for n, c, lim in sizes() if c > lim]
    out.append("Sizes: " + ("OVER: " + ", ".join(over) if over else "all within limits"))
    return "\n".join(out)

if __name__ == "__main__":
    a = sys.argv[1:] or ["status"]
    if a[0] in TIMED:
        timed(a[0])
    elif a[0] == "status":
        print(status())
    elif a[0] in ("stop", "backup"):
        print(run("core", a[0], []))
    elif len(a) < 2:
        raise SystemExit(__doc__)
    else:
        out = run(a[0], a[1], a[2:])
        if out is not None:
            print(out)
