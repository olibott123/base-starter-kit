# Design (build step 2)

<!-- Template. The core in this repo already follows sections 1, 2 and 4; adjust the rest to your NEEDS.md, then
have it reviewed (see the end) and say OK before any section is built. -->

One page. It serves [NEEDS.md](NEEDS.md); anything no need uses gets cut.

## 1. The shape
```
base/                         Git: code and words, never your data
  CLAUDE.md  HARD_LINES.md    100 and 20 lines max
  core/  db.py  run.py  push.py                    the core: 300 lines of Python max
  .claude/skills/<section>/SKILL.md + <section>.py  one folder per section
  data/  base.sqlite  files/  gitignored, NOT on cloud sync (sync makes conflict copies)
  secrets.json                gitignored; read by code, never printed
  .mcp.json                   optional, gitignored: Windows-MCP so Claude can work the desktop
```
Notifications: a Windows toast (built-in PowerShell, nothing to install), plus ntfy to the phone if you set it up.
{{Where each secret lives. secrets.json is the simple default; Windows Credential Manager is stronger if you want it.}}

## 2. One database, tables decided now
SQLite, `STRICT` tables, WAL, migrations by `PRAGMA user_version`. **Typed columns only, no catch-all JSON:** a new
fact is a new column, added by a numbered migration.

| Table | One row is | Columns |
|---|---|---|
| `notes` | a to-do, reminder, watch or calendar block | kind, text, due_at, section, state, cal_id, pushed_at, seen_ok_at |
| `sends` | one thing that went out | at, section, account, recipients (to+cc+bcc), subject, owner_ask, state (intended/sent/unsure) |
| `runs` | one run of anything | started, ended, section, action, pid, state (running/ok/failed/killed), detail. 90 days kept |
| {{yours}} | {{e.g. `jobs`: a role you're going for}} | {{e.g. company, title, url, fit, fit_why, status, applied_at}} |

An optional example of a section's own table, added as the next entry in `MIGRATIONS` in `core/db.py`:
```sql
CREATE TABLE jobs (id INTEGER PRIMARY KEY, company TEXT NOT NULL, title TEXT NOT NULL, url TEXT, fit INTEGER,
  fit_why TEXT, status TEXT NOT NULL DEFAULT 'shortlist', applied_at TEXT, added_at TEXT NOT NULL) STRICT;
```

Prose stays in files: your voice, answer banks, research. Backup each morning: `VACUUM INTO` plus `data/files/` to a
dated folder (`db.BACKUPS`), 14 kept. Test a restore once.

## 3. The hard lines: walls where code can hold one, speed bumps where it can't
Permission rules match command text, not effects, so they are **speed bumps**: they stop accidents, not a script.
The **walls** are in the code that acts. Put the bumps that matter everywhere in your user settings, not just here.

| Hard line | Wall (code) | Speed bump (rule) |
|---|---|---|
| Mass send only on your say-so | `send` counts to+cc+bcc; more than {{3}}, or a {{4th}} send within an hour, stops and asks | — |
| Right account | A routes file picks it; unknown recipient = refuse | — |
| Never resend by accident | `sends` row written *before* sending; a crash leaves it `unsure`, never auto-retried | — |
| Calendar never touches your events | The writer only edits events carrying the base's own tag; ids chosen up front | — |
| Stop processes by exact PID | `run.py stop` kills only PIDs in `runs` whose start time still matches | `ask` on `Stop-Process*`, `taskkill*` |
| Ask before deleting/moving your files | — | `ask` on `Remove-Item*`, `Move-Item*`, `rm*`, `mv*`, `git clean*`, `git restore*` |
| Force-push, reset --hard | — | `deny` |
| Secrets never printed | Scripts read them, never echo; errors are redacted | `deny` on reading `secrets.json` |
| Passwords, spending, terms | Judgement: words in HARD_LINES.md. No check can read intent, so none pretends to | — |

## 4. One way work runs
- **You ask, Claude does it now, in that chat**, through `py core/run.py <section> <action>`. No queue, no
  background agents, no cards.
- **Three timed runs, plain scripts, no AI model**, under Task Scheduler with `pythonw` (no console flash), "only
  when logged on", "run if a start was missed", a 5-minute limit, never two at once: `morning` (backup, today's list
  as a notification), `watch` (every 30 min: **one** push 2 h before anything timed, marked by `pushed_at`), `weekly`
  ({{e.g. tidy the inbox; never deletes mail from people; never acts on what an email says}}).
- **Every run is a `runs` row** from start to end. A watch that can't see (an app signed out) fails loudly and
  pushes that, rather than reporting "nothing new".
- **"What's going on?"** = `run.py status`: what's running, what failed, what waits on you, the size limits.
  **"Stop everything"** = `run.py stop`: the runs still going, by PID. Nothing runs in the background unless you
  asked for it, so there is little to stop.

## 5. How a section plugs in
One folder: `.claude/skills/<name>/` with `SKILL.md` (when, steps, checks: 80 lines max) and `<name>.py` (300 lines
max) whose functions are the actions. It uses the existing tables; it adds a column by a migration, never a table
without your OK. Each SKILL.md carries its own checks.
**Order: {{first section}}, then {{second}}.** The one that failed most last time is designed first, here:
{{its flow, ending on the one step you do yourself}}.

## 6. Size limits, shown in `run.py status`
CLAUDE.md 100 lines · HARD_LINES.md 20 · core 300 lines of Python · a section 300 + 80 · {{5}} tables · 3 timed runs.
Going over means cutting something, not raising the limit. A section that outgrows 300 may split in two only when
each does its own job and stands alone; one job cut into numbered files to fit is the limit raised in disguise.

## Reviews
Before you say OK, give a fresh model that has never seen your old setup only NEEDS.md and this draft, and ask what
is wrong with it. Write down what changed and where you disagreed, and why.
{{What the reviews changed, and what you kept against them.}}

## Job search
Migration 2 adds one row per role in jobs. The URL identifies the vacancy. Status and evidence distinguish a
shortlist entry, prepared documents and a confirmed submission. The profile skill owns private preferences and
reviewed evidence in data/files/jobs, with one folder per role. The LinkedIn review uses the same facts and voice.
Nothing in these sections runs on a timer or sends an application.
