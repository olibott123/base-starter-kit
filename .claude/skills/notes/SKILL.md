---
name: notes
description: The owner's to-dos and timed reminders, pushed to their phone. Use when they ask to be reminded of something, to note a to-do, or what's waiting on them.
---

# Notes

- Add: `py core/run.py notes add <todo|remind> "<text>" [YYYY-MM-DDTHH:MM] [section]`. A `remind` needs a time.
- Done: `py core/run.py notes done <id>`. What's open: `py core/run.py status` (ids in brackets).
- They get one push each morning (the `morning` run) listing what's due today or overdue, and one push 2 hours
  before each `remind`. Add a deliverable a day early as its own `remind` if 2 hours isn't enough to do it.
- Text is what they'd want to read on their phone: short, the place or link, no ids.
- If a push fails because `secrets.json` is missing, say so and point them to the README; never ask them to paste
  the topic into the chat.
