# base

A small starter kit for having Claude Code run your life admin: to-dos and reminders pushed to your phone, the
messages you ask it to send, and whatever sections you add later. One chat, one SQLite database, three timed runs,
and a core of under 300 lines of Python.

## Why it is small
This began as one person's setup. The first version grew into a hub of hooks, judges, background agents, queues
and work cards. Its own records counted 213 problems and 2,752 fixes, and 140 of those problems were the hub
breaking itself rather than anything in its owner's life. So it was thrown out and rebuilt from nothing in one
evening: first a list of what actually needed doing, then a one-page design for the smallest thing that does it,
then a tiny core. This kit is that method and that core, with everything personal taken out.

## The principles
- **Keep it small.** Hard size limits (CLAUDE.md 100 lines, hard lines 20, core 300 lines of Python, a section 300).
  Going over means cutting something, not raising the limit. `py core/run.py status` shows them.
- **A new rule replaces one.** It never just adds. Rules pile up quietly; this is how you stop them.
- **Timed runs use no AI.** Morning, watch and weekly are plain scripts under Task Scheduler. The model only works
  when you are in the chat asking for something.
- **One SQLite database, off cloud sync.** Typed tables, numbered migrations, a dated backup each morning. Sync
  services make conflict copies of live databases, so the database stays local and only the backup goes to the cloud.
- **Hard lines always loaded.** A short file of things Claude never does without asking, imported into every
  session rather than left to a search.
- **Anything written as you passes two checks** against your own recent messages in that thread: an AI check (would
  they guess a model wrote it?) and a cringe check (would you wince reading it back?). Fail either and it is rewritten.
- **Fixed means fixed at the root**, never a patch on the symptom.

## Set-up on Windows
1. **Install** Python 3.11 or newer (from python.org, with the `py` launcher) and
   [Claude Code](https://docs.claude.com/en/docs/claude-code).
2. **Clone** somewhere that is *not* cloud synced, then check it runs:
   ```
   git clone <this repo> %USERPROFILE%\base
   cd %USERPROFILE%\base
   py -m pip install -r requirements.txt
   py core/run.py status
   ```
3. **Fill in the templates by letting Claude interview you.** Open Claude Code in the folder and say: "Interview me
   for NEEDS.md, one question at a time, and read my old notes in <folder>." Then DESIGN.md, then HARD_LINES.md and
   CLAUDE.md. Read each one and say OK before the next. Every `{{...}}` is a placeholder.
4. **Phone pushes.** Install the ntfy app, subscribe to a long random topic name (anyone who knows it can read and
   send to it), copy `secrets.example.json` to `secrets.json` and put the topic in it yourself; do not paste it into
   the chat. Test with `py core/push.py "Test" "hello"`. Set `BACKUPS` in `core/db.py` to a cloud-synced folder.
5. **Register the timed runs** (PowerShell; use the full path to your clone, without spaces):
   ```
   schtasks /Create /TN "\base\morning" /SC DAILY /ST 07:00 /IT /TR "pyw C:\Users\<you>\base\core\run.py morning"
   schtasks /Create /TN "\base\watch" /SC MINUTE /MO 30 /IT /TR "pyw C:\Users\<you>\base\core\run.py watch"
   schtasks /Create /TN "\base\weekly" /SC WEEKLY /D SUN /ST 10:00 /IT /TR "pyw C:\Users\<you>\base\core\run.py weekly"
   $s = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew
   foreach ($t in "morning","watch","weekly") { Set-ScheduledTask -TaskPath "\base\" -TaskName $t -Settings $s }
   ```
   `/IT` runs them only while you are logged on; the last two lines add "run if a start was missed" and "never two
   at once". The 5-minute limit is enforced by `run.py` itself. Check with `py core/run.py status` the next day.

## What each file does
| File | What it does |
|---|---|
| `CLAUDE.md` | Template: who you are, how you like help, where things are, how work runs. Loaded every session. |
| `HARD_LINES.md` | Template: the things Claude never does without asking. Imported by CLAUDE.md. |
| `NEEDS.md` | Template, step 1: what you need done, and the smallest thing that does each. |
| `DESIGN.md` | Template, step 2: the one-page design the core follows. |
| `core/run.py` | The one way work runs: `<section> <action>`, the timed runs, `status`, `stop`, `backup`. Every run is logged. |
| `core/db.py` | The database: schema as numbered migrations, connect, backup, reading `secrets.json`. `NAME` is set here. |
| `core/push.py` | One push to your phone through ntfy. The topic is never printed. |
| `.claude/skills/notes/` | The first section: to-dos and reminders, a morning push and one push 2 hours before each reminder. |
| `.claude/settings.json` | Example permissions: speed bumps on deletes, kills and risky Git. Copy the ones that matter everywhere into your user settings. |
| `secrets.example.json` | The shape of `secrets.json` (gitignored). |

## Adding a section
Make `.claude/skills/<name>/SKILL.md` (when to use it, the steps, its checks) and `<name>.py` (one function per
action), then `py core/run.py <name> <action>`. A section that needs a new table or column adds a migration to the
end of `MIGRATIONS` in `core/db.py`; DESIGN.md section 2 has an example. Build one section at a time, only when a
need in NEEDS.md calls for it.

## Renaming it
The working name is "base". Change `NAME` in `core/db.py` (the database and backup folder follow it), then the word
in CLAUDE.md and the Task Scheduler folder if you like.

## Licence
MIT. See [LICENSE](LICENSE).
