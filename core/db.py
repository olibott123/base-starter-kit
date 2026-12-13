"""The one database: connect, migrate, back up, read secrets. The schema lives here and nowhere else (DESIGN.md s2)."""
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import sqlite3

NAME = "base"  # the project's name, in one place: the database file and the backup folder use it
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")  # gitignored; keep the whole folder off cloud sync (it makes conflict copies)
DB = os.path.join(DATA, f"{NAME}.sqlite")
SECRETS = os.path.join(ROOT, "secrets.json")  # gitignored; see secrets.example.json
BACKUPS = os.path.join(os.path.expanduser("~"), f"{NAME} backups")  # better: a cloud-synced folder
KEEP = 14

# Each entry is one migration, run once, in order; PRAGMA user_version counts how many have run. Never edit an
# entry after it has run: add a new one. Typed columns only: a new fact is a new column, never a JSON catch-all.
MIGRATIONS = [
    """
    CREATE TABLE notes (id INTEGER PRIMARY KEY, kind TEXT NOT NULL, text TEXT NOT NULL, due_at TEXT, section TEXT,
      state TEXT NOT NULL DEFAULT 'open', cal_id TEXT, pushed_at TEXT, seen_ok_at TEXT, added_at TEXT NOT NULL) STRICT;
    CREATE TABLE sends (id INTEGER PRIMARY KEY, at TEXT NOT NULL, section TEXT NOT NULL, account TEXT,
      recipients TEXT NOT NULL, subject TEXT, owner_ask TEXT, state TEXT NOT NULL DEFAULT 'intended') STRICT;
    CREATE TABLE runs (id INTEGER PRIMARY KEY, started TEXT NOT NULL, ended TEXT, section TEXT NOT NULL,
      action TEXT NOT NULL, pid INTEGER, pid_born REAL, state TEXT NOT NULL DEFAULT 'running', detail TEXT) STRICT;
    CREATE INDEX runs_state ON runs (state, started);
    CREATE INDEX notes_open ON notes (state, due_at);
    """,
    (Path(ROOT)/"core"/"migrations"/"2.sql").read_text(encoding="utf8"),
]

def now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")

def connect() -> sqlite3.Connection:
    os.makedirs(DATA, exist_ok=True)
    con = sqlite3.connect(DB, timeout=10, isolation_level=None)  # autocommit; transactions are explicit
    con.row_factory = sqlite3.Row
    for p in ("journal_mode=WAL", "synchronous=NORMAL", "foreign_keys=ON", "busy_timeout=10000"):
        con.execute(f"PRAGMA {p}")
    migrate(con)
    return con

def migrate(con: sqlite3.Connection) -> None:
    v = con.execute("PRAGMA user_version").fetchone()[0]
    if v > len(MIGRATIONS):
        raise RuntimeError("This database needs a newer kit")
    if 0 < v < len(MIGRATIONS):  # there is data to lose: copy it first
        con.execute("VACUUM INTO ?", (os.path.join(DATA, f"before-migration-{v + 1}.sqlite"),))
    for i in range(v, len(MIGRATIONS)):  # each migration and its version bump land together or not at all
        try:
            con.executescript(f"BEGIN; {MIGRATIONS[i]}; PRAGMA user_version = {i + 1}; COMMIT;")
        except Exception:
            if con.in_transaction:
                con.execute("ROLLBACK")
            raise

def backup() -> str:
    """A dated copy of the database and data/files in BACKUPS; the newest KEEP are kept."""
    day = dt.date.today().isoformat()
    dest = os.path.join(BACKUPS, day)
    os.makedirs(dest, exist_ok=True)
    target = os.path.join(dest, f"{NAME}.sqlite")
    if os.path.exists(target):
        os.remove(target)  # VACUUM INTO refuses an existing file; today's copy is replaced
    con = connect()
    con.execute("VACUUM INTO ?", (target,))
    con.close()
    files = os.path.join(DATA, "files")
    if os.path.isdir(files):
        shutil.copytree(files, os.path.join(dest, "files"), dirs_exist_ok=True)
    days = sorted(d for d in os.listdir(BACKUPS) if len(d) == 10 and d[4] == "-")
    for old in days[:-KEEP]:
        shutil.rmtree(os.path.join(BACKUPS, old))
    return dest

def secret(name: str, required: bool = True) -> str:
    """A value from secrets.json (gitignored), "" if unset. Never print, log or put in an error what this returns."""
    try:
        with open(SECRETS, encoding="utf-8") as f:
            value = json.load(f).get(name) or ""
    except FileNotFoundError:
        value = ""
    except (OSError, ValueError):
        raise SystemExit("error: secrets.json could not be read (is it valid JSON?)") from None
    if required and not value:
        raise SystemExit(f"error: secret '{name}' is not set (say 'set me up' in Claude Code to add it)")
    return value
