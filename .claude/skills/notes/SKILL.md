---
name: notes
description: The owner's to-dos and timed reminders, with a notification before each. Use when they ask to be reminded of something, to note a to-do, or what's waiting on them.
---

# Notes

- Add: `py core/run.py notes add <todo|remind> "<text>" [YYYY-MM-DDTHH:MM] [section]`. A `remind` needs a time.
- Done: `py core/run.py notes done <id>`. What's open: `py core/run.py status` (ids in brackets).
- One notification each morning (desktop, plus phone if set up) lists what's due today or overdue, and one comes
  2 hours before each `remind`. Add a deliverable a day early as its own `remind` if 2 hours isn't enough to do it.
- Text is what they'd want to read in a notification: short, the place or link, no ids.
- Phone pushes are optional (the `setup` skill adds them). Never read `secrets.json` or ask for the topic.
