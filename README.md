# base

A small starter kit for having Claude Code run your life admin: to-dos and reminders that pop up on your screen
(and your phone, if you like), the messages you ask it to send, and whatever sections you add later. One chat, one
SQLite database, three timed runs, and a core of under 300 lines of Python.

You need nothing but Claude Code. Claude installs and sets up the rest, and asks before each install.

## Get started
1. **Install Claude Code**: [claude.com/claude-code](https://claude.com/claude-code). The desktop app or the
   terminal version both work.
2. **Download this kit**: the green **Code** button above, then **Download ZIP**. Unzip it into your user folder
   (for example `C:\Users\<you>\base`). Avoid OneDrive, Dropbox or iCloud folders, because sync breaks the database.
3. **Open the folder in Claude Code and say "set me up".**

Claude checks what's missing (Python, and Git if you want it), installs it with your OK, creates the database,
registers the three timed runs and sends you a test notification. Then it offers two extras: notifications on
your phone (the free ntfy app) and Windows-MCP, which lets it work the desktop for you (apps, forms, messages).
After that it interviews you to fill in the templates.

## Why it is small
This began as one person's setup. The first version grew into a hub of hooks, judges, background agents, queues
and work cards. Its own log counted 195 problems, raised 838 times, and 2,767 attempted fixes; 125 of those problems
(74% of all the times one came up) were the hub breaking itself rather than anything in its owner's life. So it
was thrown out and rebuilt from nothing in one evening: first a list of what actually needed doing, then a one-page
design for the smallest thing that does it, then a tiny core. This kit is that method and that core, with
everything personal taken out. **[LESSONS.md](LESSONS.md)** has the 15 lessons from that log.

## The principles
- **Keep it small.** Hard size limits (CLAUDE.md 100 lines, hard lines 20, core 300 lines of Python, a section 300).
  Going over means cutting something, not raising the limit. `py core/run.py status` shows them.
- **A new rule replaces one.** It never just adds. Rules pile up quietly; this is how you stop them.
- **Timed runs use no AI.** Morning, watch and weekly are plain scripts under Task Scheduler. The model only works
  when you are in the chat asking for something.
- **One SQLite database, off cloud sync.** Typed tables, numbered migrations, a dated backup each morning.
- **Hard lines always loaded.** A short file of things Claude never does without asking, imported into every
  session rather than left to a search.
- **Anything written as you passes two checks** against your own recent messages in that thread: an AI check (would
  they guess a model wrote it?) and a cringe check (would you wince reading it back?). Fail either and it is rewritten.
- **Fixed means fixed at the root**, never a patch on the symptom.

## Filling in the templates
Every `{{...}}` is a placeholder. Let Claude interview you: "Interview me for NEEDS.md, one question at a time, and
read my old notes in <folder>." Then DESIGN.md, then HARD_LINES.md and CLAUDE.md. Read each one and say OK before
the next one starts.

## What each file does
| File | What it does |
|---|---|
| `CLAUDE.md` | Template: who you are, how you like help, where things are, how work runs. Loaded every session. |
| `HARD_LINES.md` | Template: the things Claude never does without asking. Imported by CLAUDE.md. |
| `NEEDS.md` | Template, step 1: what you need done, and the smallest thing that does each. |
| `DESIGN.md` | Template, step 2: the one-page design the core follows. |
| `LESSONS.md` | What went wrong last time, with numbers. Worth reading before you add anything. |
| `core/run.py` | The one way work runs: `<section> <action>`, the timed runs, `status`, `stop`, `backup`. Every run is logged. |
| `core/db.py` | The database: schema as numbered migrations, connect, backup, reading `secrets.json`. `NAME` is set here. |
| `core/push.py` | Notifications: a Windows toast (built in, nothing to install), plus ntfy to your phone if set up. |
| `.claude/skills/setup/` | "Set me up": installs what's missing, registers the timed runs, tests, and offers the extras. |
| `.claude/skills/notes/` | To-dos and reminders: a morning summary and one notification 2 hours before each reminder. |
| `.claude/settings.json` | Example permissions: speed bumps on deletes, kills and risky Git; `secrets.json` can't be read. |
| `.mcp.example.json` | Windows-MCP config; setup turns it into your own `.mcp.json` (gitignored). |
| `secrets.example.json` | The shape of `secrets.json` (gitignored). Setup fills it; you never paste a secret into the chat. |

## Adding a section
Make `.claude/skills/<name>/SKILL.md` (when to use it, the steps, its checks) and `<name>.py` (one function per
action), then `py core/run.py <name> <action>`. A section that needs a new table or column adds a migration to the
end of `MIGRATIONS` in `core/db.py`; DESIGN.md section 2 has an example. Build one section at a time, only when a
need in NEEDS.md calls for it.

## Renaming it
The working name is "base". Change `NAME` in `core/db.py` (the database, the backup folder and the Task Scheduler
folder follow it), then the word in CLAUDE.md. Run "set me up" again to re-register the timed runs.

## Licence
MIT. See [LICENSE](LICENSE).
