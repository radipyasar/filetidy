---
description: Finish the current day of the FileTidy plan (checks, progress, commit)
---

Finish the current day:

1. Run `/check`-style checks: all existing unit tests, py_compile, and the day's
   "Done when" list from `docs/PLAN.md`.
2. If everything passes, tick the day in `docs/PROGRESS.md`, move "Current day" to the
   next day, and add a short note about anything that differs from the guide.
3. Show me `git status` and propose the commit with the message from `docs/PLAN.md`
   (e.g. `Day 5: worker thread, action log, first window`). Commit and push only after
   I say yes.
4. Give me 3-4 short bullet points on what I should be able to explain from today
   (the "Understand it" ideas), in simple words.
5. Say in one line what the next day is about.
