"""Setup: the checks and steps the setup skill runs. Claude explains each one and asks before anything is installed.

  py core/run.py setup check        what is installed and set up, one line each
  py core/run.py setup schedule     register the three timed runs in Task Scheduler (replaces earlier ones)
  py core/run.py setup unschedule   remove them
  py core/run.py setup phone        optional: make a private ntfy topic, save it, open its page, send a test
  py core/run.py setup mcp          optional: turn on Windows-MCP for this folder (.mcp.json)
  py core/run.py setup test         a test note and notification, then tidied away
"""
import importlib.util
import json
import os
import secrets as rand
import shutil
import sys
import webbrowser

import db
from push import SERVER, powershell, push

TASKS = f"\\{db.NAME}\\"  # the Task Scheduler folder
MORNING, WEEKLY_DAY, WEEKLY_AT = "07:00", "Sunday", "10:00"
REGISTER = r"""$ErrorActionPreference = 'Stop'
$p = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive
$s = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -AllowStartIfOnBatteries `
  -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 10)
$t = @{ morning = (New-ScheduledTaskTrigger -Daily -At $env:B_MORNING)
        watch = (New-ScheduledTaskTrigger -Once -At (Get-Date).Date -RepetitionInterval (New-TimeSpan -Minutes 30))
        weekly = (New-ScheduledTaskTrigger -Weekly -DaysOfWeek $env:B_DAY -At $env:B_WEEKLY) }
foreach ($n in $t.Keys) {
  $a = New-ScheduledTaskAction -Execute $env:B_EXE -Argument "`"$env:B_RUN`" $n" -WorkingDirectory $env:B_ROOT
  Register-ScheduledTask -TaskPath $env:B_PATH -TaskName $n -Action $a -Trigger $t[$n] -Principal $p -Settings $s `
    -Force | Out-Null }"""
LIST = "Get-ScheduledTask -TaskPath $env:B_PATH -ErrorAction SilentlyContinue | ForEach-Object { $_.TaskName }; exit 0"  # none is fine
UNREGISTER = LIST.replace("ForEach-Object { $_.TaskName }", "Unregister-ScheduledTask -Confirm:$false")


def _tasks() -> list:
    return sorted(powershell(LIST, B_PATH=TASKS).split())


def check() -> str:
    v = sys.version_info
    rows = [f"Python {v.major}.{v.minor}: " + ("ok" if v >= (3, 11) else "too old, 3.11 or newer needed"),
            "psutil: " + ("ok" if importlib.util.find_spec("psutil") else "missing (pip install -r requirements.txt)"),
            "database: ok (" + str(db.connect().execute("PRAGMA user_version").fetchone()[0]) + " migrations)"]
    for package, module in (("python-docx", "docx"), ("PyMuPDF", "pymupdf")):
        rows.append(package + (": ok" if importlib.util.find_spec(module) else ": missing (install requirements.txt)"))
    for tool, why in (("winget", "installs the rest"), ("git", "optional: updates and history"),
                      ("uv", "optional: needed for Windows-MCP")):
        rows.append(f"{tool}: " + ("ok" if shutil.which(tool) else f"not found ({why})"))
    tasks = _tasks()
    rows.append("timed runs: " + (", ".join(tasks) if tasks else "not registered") + f" (folder {TASKS})")
    rows.append("phone pushes: " + ("set up" if db.secret("ntfy-topic", required=False) else "not set up (optional)"))
    rows.append("Windows-MCP: " + ("on" if os.path.exists(os.path.join(db.ROOT, ".mcp.json")) else "off (optional)"))
    return "\n".join(rows)


def schedule() -> str:
    exe = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")  # pythonw: no console window flashing up
    if not os.path.exists(exe):
        raise SystemExit(f"error: {exe} not found; install Python from python.org or winget, not the Store")
    powershell(REGISTER, B_PATH=TASKS, B_EXE=exe, B_RUN=os.path.join(db.ROOT, "core", "run.py"), B_ROOT=db.ROOT,
               B_MORNING=MORNING, B_DAY=WEEKLY_DAY, B_WEEKLY=WEEKLY_AT)
    return f"registered in {TASKS}: " + ", ".join(_tasks()) + \
        f" (morning {MORNING}, watch every 30 min, weekly {WEEKLY_DAY} {WEEKLY_AT}; only while you are logged on)"


def unschedule() -> str:
    powershell(UNREGISTER, B_PATH=TASKS)
    return f"timed runs removed from {TASKS}"


def _save_secret(name: str, value: str) -> None:
    data = {}
    if os.path.exists(db.SECRETS):
        with open(db.SECRETS, encoding="utf-8") as f:
            data = json.load(f)
    data[name] = value
    with open(db.SECRETS, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def phone() -> str:
    """Keeps an existing topic. The topic is shown only in the owner's browser, never in the chat."""
    topic = db.secret("ntfy-topic", required=False)
    if not topic:
        topic = f"{db.NAME}-{rand.token_urlsafe(12)}".replace("_", "x")  # long and random: it is the only lock
        _save_secret("ntfy-topic", topic)
    webbrowser.open(f"{SERVER}/{topic}")
    push("It works", f"Phone pushes from {db.NAME} are set up.")
    return ("saved in secrets.json. Your browser now shows the topic's page: in the ntfy phone app tap +, "
            "type the name from the browser's address bar after ntfy.sh/, and subscribe. A test push was sent.")


def mcp() -> str:
    if not shutil.which("uvx"):
        raise SystemExit("error: uv is not installed yet (winget install --id astral-sh.uv -e), then reopen Claude Code")
    with open(os.path.join(db.ROOT, ".mcp.example.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    cfg["mcpServers"]["windows-mcp"]["command"] = shutil.which("uvx")  # the full path avoids "Connection closed"
    with open(os.path.join(db.ROOT, ".mcp.json"), "w", encoding="utf-8") as f:  # gitignored: it holds your path
        json.dump(cfg, f, indent=2)
    return ".mcp.json written. Restart Claude Code in this folder and approve 'windows-mcp' when it asks."


def test() -> str:
    con = db.connect()
    rid = con.execute("INSERT INTO notes (kind, text, added_at) VALUES ('todo', 'setup test', ?)", (db.now(),)).lastrowid
    shown = push("Set up", f"{db.NAME} can reach you.")
    con.execute("DELETE FROM notes WHERE id=?", (rid,))
    return f"database: write and delete ok; notification: {shown}"

