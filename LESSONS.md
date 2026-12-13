# How not to get wrecked like I did

Before this kit there was a big system: hooks, judges, background agents, queues, work cards and a 40-table
database. It kept its own problem log. By the end that log held 195 problems, raised 838 times, and 2,767 attempts to
fix them. These are the lessons from that log, each with the numbers behind it.

1. **Write down what you need before you build anything.**
   125 of the 195 problems (74% of all the times a problem came up) were the system breaking itself, not the life it ran.
2. **Set hard size limits, and cut when you hit one.**
   The old database grew to 40 tables; this one starts with 3. Every table, hook and agent is something that can break.
3. **No release pipeline for a personal tool. Edit in place and let Git be the undo.**
   "Going live" through tests, file locks and copy jobs was the most common problem of all: 40 times.
4. **No queues or background agents unless a real need demands them.**
   Work stalled with nobody noticing 26 times, hidden holds left work idle 16 times, and agents overlapped 12 times.
5. **Nothing runs unless you asked for it, and anything that does run is stopped only by its recorded PID.**
   Processes still running when the owner wanted the PC back: 22 times. Stopping a run cancelled too much or lost work 5 times.
6. **Fix the pattern, not the example you were shown.**
   "Fixes only the named example, not the whole pattern" came up 29 times.
7. **A fix counts when it has held, not when it went in.**
   Of 2,767 fixes, 46% fully went in, 27% half did, 21% never started and 117 were reverted. Only 43 of the 195 problems ended up fixed.
8. **Chores with a known answer are plain scripts, not AI turns. Run them with `pythonw` so nothing flashes up.**
   An AI credits proxy failed 18 times, pre-send checkers slowed every message 5 times, console windows flashed up 13 times.
9. **"What's going on?" gets one short answer, not a dashboard.**
   "I can't see what's running" came up 17 times, and unclear or repeated "needs you" cards 21 times.
10. **A new rule replaces an old one, and a plan gets checked by a fresh reviewer before it's built.**
    Plans and rules went unchecked 20 times, a chat edited shared rules 13 times, a guard blocked harmless commands 4 times.
11. **Use a service's API, not a signed-in browser, wherever there is an API.**
    The browser lost its sign-ins 22 times.
12. **Keep the database off cloud sync and send only the backup to the cloud.**
    Sync made conflict copies 4 times and it kept coming back; data kept in huge text files instead of a database came up 6 times.
13. **Back every fact with two real sources.**
    Unsourced facts were the biggest problem outside the system itself: 30 times.
14. **Anything sent as you has to pass an AI check and a cringe check.**
    Writing that sounded machine-made came up 15 times. People notice.
15. **Never print a secret, and make errors leave it out too.**
    Tokens turned up in logs or chat 6 times. A secret that has been printed once has to be replaced.

The short version: the system meant to save time became the main thing that needed looking after. Keep it small
enough that you never have to look after it.
