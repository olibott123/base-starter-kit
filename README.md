# Base · Personal organiser and job search for Claude Code

Start with a conversation. Choose an organiser, a job search, a LinkedIn review or any combination. Base starts empty and keeps your records in a local SQLite database. The job tools produce editable Word files. You decide what to send or publish.

## Start on Windows

1. Download **Code → Download ZIP** and extract it to a local folder outside OneDrive or Dropbox. If you use Git, clone this repository into a new folder.
2. Open the folder in Claude Code. Choose a starting request below. Claude Code needs its own account. It will ask before installing missing software.
3. Pick a real task. You can pause the interview and return later. Scheduling, phone notifications and browser access are optional.

| Start with | What to say | What you get |
| --- | --- | --- |
| Job search | “Set me up for a job search. Interview me first.” | A personal search plan, evidence for your CV and a guide to your writing style |
| Applications | “Compare my experience with this posting.” | A match review and editable CV and cover letter for a real vacancy |
| LinkedIn | “Check my LinkedIn against the jobs I want.” | A private review of your headline, About, experience, skills, projects, locations and outreach |
| Organiser | “Set me up for tasks and reminders.” | Local tasks and optional Windows notifications |

### How the job interview works

Bring a CV, paste specific sections or talk through your experience. Claude asks about target roles, location, pay, working arrangements and evidence for achievements. You can skip questions. Share short writing examples if you want Claude to learn your voice. Review the wording before it gets reused.

Choose a vacancy yourself or agree on a search. Base keeps a working copy for each role. A form verification code does not count as a submission. Inspect a matching receipt before recording an application. Keep sent messages, connection invitations, automatic replies and interviews separate.

A LinkedIn review can start with pasted text or a profile export. Access to your account is optional. The review produces suggestions and does not authorise any edits or outreach.

[Job interview](.claude/skills/profile/SKILL.md) · [Applications](.claude/skills/jobs/SKILL.md) · [Setup](.claude/skills/setup/SKILL.md)

## Manual setup and checks

Use Python 3.12 on Windows. These PowerShell commands use a separate environment and require no activation. If the Windows launcher is missing, use `python` instead of `py` on the first line.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe core/run.py status
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

The tests run in temporary folders without an account. They do not schedule anything or send messages. Use that same Python executable for the commands below.

| Command after `core/run.py` | Purpose |
| --- | --- |
| `profile start` / `profile status` | Start or resume the interview files and see unanswered sections |
| `profile linkedin` | Create a private review worksheet |
| `jobs list` / `jobs list applied` | See the shortlist or confirmed applications |
| `profile draft ID` / `profile documents ID` | Prepare role-specific working files or create Word documents after review |

## Privacy and upgrades

Keep your CV, samples, receipts and private notes under `data/files/`. The entire `data/` folder is ignored by Git. Do not paste personal information into tracked templates if you intend to share your copy. Claude Code processes what you share under your configured account. The scripts do not require a mail login, an API key or an external server.

Existing users should keep their data and personal instructions, back up their folder first, update the code and reinstall requirements. The first run upgrades the original database in place and saves a pre-upgrade database copy. Never copy another user's database. The reminders setup is optional and should only be scheduled from the installation you intend to keep.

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

## Personal instructions
You can leave the general templates untouched and start with Jobs or LinkedIn. If you want a broader organiser,
ask Claude to interview you one question at a time. Store private preferences in `CLAUDE.local.md` or under
`data/files/`. Review each change before using it.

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
| `.claude/skills/profile/` | Personal interview, writing preferences, LinkedIn review and document generation. |
| `.claude/skills/jobs/` | Real vacancies, application tracking and receipt checks. |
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
