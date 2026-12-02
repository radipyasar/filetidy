---
description: Run the FileTidy checks for the current state of the project
---

Check the project:

1. Read `docs/PROGRESS.md` to see which day we are on.
2. Run every unit test file that exists (`tests/test_core.py`,
   `tests/test_duplicates.py`, `tests/test_scanner.py`) from the project folder.
3. Compile every .py file (`python -m py_compile`) to catch syntax errors.
4. Go through the "Done when" checks of the current day in `docs/PLAN.md`. Run the ones
   you can run yourself (test folder only, never the real Downloads); list the ones I
   must do by hand (clicking in the window, Windows-only checks).
5. Report in simple words: what passed, what failed, and the fix for each failure
   (see `docs/ERRORS.md`). Do not change code without telling me what and why.
