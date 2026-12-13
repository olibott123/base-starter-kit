"""Notes: to-dos and reminders, and the pushes for them. `today` runs in the morning, `watch` every 30 minutes.

  py core/run.py notes add todo "Renew passport"
  py core/run.py notes add remind "Dentist, bring the referral letter" 2027-01-15T09:30
  py core/run.py notes done <id>
"""
import datetime as dt

import db
from push import push

AHEAD = dt.timedelta(hours=2)


def _iso(t: dt.datetime) -> str:
    return t.isoformat(timespec="seconds")


def add(kind: str, text: str, due_at: str = "", section: str = "") -> str:
    if kind not in ("todo", "remind"):
        raise SystemExit("error: kind is 'todo' or 'remind'")
    if kind == "remind" and not due_at:
        raise SystemExit("error: a remind needs a time (YYYY-MM-DDTHH:MM)")
    due = _iso(dt.datetime.fromisoformat(due_at)) if due_at else None
    rid = db.connect().execute("INSERT INTO notes (kind, text, due_at, section, added_at) VALUES (?,?,?,?,?)",
                               (kind, text, due, section or None, db.now())).lastrowid
    return f"note {rid} added"


def done(rid: str) -> str:
    n = db.connect().execute("UPDATE notes SET state='done' WHERE id=?", (int(rid),)).rowcount
    return f"note {rid} done" if n else f"no note {rid}"


def today() -> str:
    """One push in the morning: anything open that is due today or overdue."""
    con = db.connect()
    end = _iso(dt.datetime.combine(dt.date.today(), dt.time(23, 59, 59)))
    rows = con.execute("SELECT * FROM notes WHERE state='open' AND due_at <= ? ORDER BY due_at", (end,)).fetchall()
    if rows:
        push("Today", "\n".join(f"{r['due_at'][11:16]} {r['text']}" for r in rows))
    return f"{len(rows)} due today"


def watch() -> str:
    """One push per reminder, two hours before it is due; pushed_at stops a second one."""
    con = db.connect()
    now = dt.datetime.now()
    rows = con.execute("SELECT * FROM notes WHERE state='open' AND kind='remind' AND pushed_at IS NULL "
                       "AND due_at > ? AND due_at <= ?", (_iso(now), _iso(now + AHEAD))).fetchall()
    for r in rows:
        push(f"At {r['due_at'][11:16]}", r["text"])
        con.execute("UPDATE notes SET pushed_at=? WHERE id=?", (db.now(), r["id"]))
    return f"{len(rows)} pushed"
