# Progress

Claude Code: update this file at the end of every work session (tick what is done,
set "Current day", add short notes). Keep it short.

- **Plan in use:** 14-day plan (switch to the 7-day fast track in docs/PLAN.md if time
  is short; write it here)
- **Deadline:** 16 December 2026 (Day 1 was 2 December, so 14 days fit; no slack days)
- **Current day:** Day 3
- **Python:** 3.14.7 (64-bit), venv made with `py -3.14 -m venv .venv`
- **Real Downloads in use?** No (test folder only until Day 11, after a backup)
- **Reference code:** `C:\Projects\filetidy_code\dayNN` (unzipped filetidy_code.zip), if
  present

## Days

- [x] Day 1: setup, check_setup.py, GitHub
- [x] Day 2: config, utils, explore_files.py, test folder (real Downloads output saved)
- [ ] Day 3: ready.py, watcher.py, watch_test.py, fake_download.py
- [ ] Day 4: categories.py, mover.py, sort_once.py, 10 tests OK
- [ ] Day 5: log_db.py, trash.py, worker.py, first main.py
- [ ] Day 6: Activity tab
- [ ] Day 7: Rules tab
- [ ] Day 8: Duplicates (3 tests OK)
- [ ] Day 9: Clean up (4 tests OK)
- [ ] Day 10: Stats, tray, single instance (app finished, feature freeze)
- [ ] Day 11: full checklist passed, switched to the real Downloads (after backup)
- [ ] Day 12: experiments E1-E5 saved in results.txt
- [ ] Day 13: report written
- [ ] Day 14: slides, demo practiced, backup video, submitted

## Notes

(problems found, decisions, things that differ from the guide)

- Day 1 (2 Dec): check_setup.py OK, Watching = ReadDirectoryChangesW. Repo on GitHub
  (radipyasar/filetidy), commit f15cdf4.
- 2 Dec: the reference moved to `C:\Projects\filetidy_code` and is a newer version
  (Python 3.14, `# ^` comments). requirements.txt, .gitignore, check_setup.py and the
  two `__init__.py` files were copied from it again, so they match it exactly.
- Day 2 (2 Dec): all files match the reference. Test folder: 23 files, 71.0 MB. Real
  Downloads "before" output (E5) saved OUTSIDE the project in
  `C:\Projects\downloads_before.txt` (made with `$env:PYTHONUTF8 = "1"` and
  `Out-File -Encoding utf8`), so it is never committed.
