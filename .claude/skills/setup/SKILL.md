---
name: setup
description: Set up this folder on a new Windows PC for someone who may have nothing but Claude Code. Use when they say "set me up", "install", "get started", or when `py core/run.py status` fails because Python or psutil is missing.
---

# Setup

The person may never have used a terminal. Do every step yourself. Before each step, say in **one plain line**
what it does and why (no jargon: "Python runs the little programs that remind you of things"). **Ask before each
install** and wait for a yes; installs mean accepting the publisher's terms, which is their call. Never ask them to
type commands. Use the PowerShell tool if Bash isn't there.

First ask whether they want the organiser, Jobs, a LinkedIn review, or a combination.
Keep all personal answers out of tracked files. If a verified .venv exists, use its Python for every command.
If the Windows launcher fails, check python --version and use it when compatible.
For Jobs alone, skip Git and Windows extras. A working Python installation is enough.

## 1. What's here
- Run `winget --version`, `py --version` and `git --version`. Tell them in one line what is present and missing.
- No winget: ask them to install "App Installer" from the Microsoft Store (open it with
  `start ms-windows-store://pdp/?productid=9NBLGGH4NNS1`), then carry on.

## 2. Python (needed)
- Missing or older than 3.11: offer `winget install -e --id Python.Python.3.12 --accept-package-agreements
  --accept-source-agreements`.
- Then refresh the path in the same shell, so they don't need to restart:
  `$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')`
- If `py` still isn't found, use `$env:LOCALAPPDATA\Programs\Python\Python312\python.exe` for the rest of setup.
  Avoid the Microsoft Store's `python` stub: it has no `pythonw`, which the timed runs need.

## 3. Git (optional)
Offer it with the reason: "Git lets you pull updates to this kit later and lets me use a Bash shell." If yes:
`winget install -e --id Git.Git --accept-package-agreements --accept-source-agreements`. If they downloaded a zip
and say no, that's fine.

## 4. The kit itself
- Offer Python 3.12 and a local environment with `py -3.12 -m venv .venv`. Use
  `.venv\Scripts\python.exe` in place of py in all remaining commands, including instructions in other skills.
- After approval, run `py -m pip install -r requirements.txt` for process tracking, Word and receipt support.
- `py core/run.py status`: this creates the database in `data/`. It should end "Sizes: all within limits".
- Check the folder isn't inside OneDrive, Dropbox or iCloud (the path says so). If it is, explain that sync breaks
  the database and offer to have them move the folder to their user folder, then reopen Claude Code there.

## Choose the next step
Run `py -m unittest discover -s tests` in the same environment. Explain any failures.
For Jobs or LinkedIn follow .claude/skills/profile/SKILL.md. LinkedIn alone can start with the review.
For a job search, begin the interview and ask about the first real role. Only start the organiser if requested.
Skip steps 5–7 unless the user wants these extras. Never replace an existing schedule without checking it.

## 5. Timed runs
Explain: "Three small jobs run by themselves: a morning summary, a check every 30 minutes for reminders, and a
weekly tidy. No AI, and they only run while you're logged in." Ask if 07:00 and Sunday 10:00 suit them (if not,
change `MORNING` / `WEEKLY_*` in `.claude/skills/setup/setup.py`). Then `py core/run.py setup schedule`.

## 6. Test
`py core/run.py setup test`, then ask them: "Did a notification just pop up in the bottom-right corner?" If not,
check Windows Settings > System > Notifications is on and Do Not Disturb is off, then try again.

## 7. Optional extras: offer each, one line on what it gives them
- **Phone notifications** (free ntfy app, no account): ask them to install "ntfy" from their phone's app store
  first. Then `py core/run.py setup phone`: it makes a private topic, saves it in `secrets.json`, opens its page
  in their browser and sends a test. Talk them through subscribing in the app to the name shown in the browser.
  **Never read `secrets.json` or ask them to tell you the topic**: anyone who knows it can read their pushes.
- **Windows-MCP** (lets you operate the desktop for them: apps, forms, messages, by clicking and typing like a
  person): offer `winget install -e --id astral-sh.uv --accept-package-agreements --accept-source-agreements`,
  refresh the path as in step 2, then `py core/run.py setup mcp`. Tell them to close and reopen Claude Code in
  this folder and approve "windows-mcp". The first start downloads it and can be slow; `/mcp` shows its state.

## 8. Finish
- `py core/run.py setup check`: show them the result in plain words.
- Offer the selected interview. Use CLAUDE.local.md or data/files for private answers.
