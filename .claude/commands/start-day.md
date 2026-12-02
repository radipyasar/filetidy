---
description: Start a day of the FileTidy plan (e.g. /start-day 5)
argument-hint: [day number]
---

We are starting **Day $ARGUMENTS** of the FileTidy plan.

1. Read `docs/PROGRESS.md` and check that the days before Day $ARGUMENTS are done. If
   one is not, tell me and ask whether to finish it first.
2. Read the Day $ARGUMENTS section of `docs/PLAN.md` and the parts of
   `docs/ARCHITECTURE.md` that it touches.
3. Tell me in simple words, in a few bullet points: today's goal, the files we will
   make or change, and what "done" looks like.
4. Then build it step by step, in the order of the plan. If
   `C:\Projects\filetidy_reference\dayNN` exists (NN = the day with two digits), use it
   as the reference so the code matches the guide.
5. After each file, explain the important lines briefly (I must explain them in my
   viva).
6. Remember the safety rules in CLAUDE.md: test folder only, Recycle Bin only, only the
   worker changes files.
