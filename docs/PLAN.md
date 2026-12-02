# FileTidy build plan (14 days)

The app is built on Days 1-10, Day 11 is a buffer and the switch to the real Downloads,
Days 12-14 are experiments, report, slides and demo. Days have numbers, not dates.
Each day: goal -> files -> steps -> checks ("done when") -> commit.

**Green rule:** each day ends with working code and passing checks. Never start the
next day with a failing check.

## Overview

| Day | Goal | Time | New / changed files |
|---|---|---|---|
| 1 | Install the tools, test the setup, project on GitHub | 2 h | requirements.txt, .gitignore, README.md, check_setup.py |
| 2 | Look at files the way the OS does; settings; the test folder | 2 h | config.py, utils.py, explore_files.py, tools/make_test_files.py, core/__init__.py, ui/__init__.py |
| 3 | Watch the folder: the OS tells you about new files | 2-3 h | core/ready.py, core/watcher.py, watch_test.py, tools/fake_download.py |
| 4 | The sorting brain and the safe move, with 10 tests | 3 h | core/categories.py, core/mover.py, sort_once.py, tests/test_core.py |
| 5 | The worker thread: FileTidy sorts downloads by itself | 3 h | core/log_db.py, core/trash.py, core/worker.py, main.py |
| 6 | Activity tab: the log, Undo, Pause, Sort now, folders | 3 h | ui/activity_tab.py; main.py changed |
| 7 | Rules tab: your own rules and a tester | 2 h | ui/rules_tab.py; main.py changed |
| 8 | Duplicate finder and the Duplicates tab | 3 h | core/scanner.py, core/duplicates.py, ui/task_thread.py, ui/duplicates_tab.py, tests/test_duplicates.py; main.py changed |
| 9 | Clean up tab: old and big files | 2 h | ui/cleanup_tab.py, tests/test_scanner.py; core/scanner.py and main.py changed |
| 10 | Stats tab, tray icon, pop-ups, one copy only (app finished) | 3 h | ui/stats_tab.py, tools/autostart.py; main.py changed |
| 11 | Buffer: catch up, full test, switch to the real Downloads | 2-3 h | no new code (small polish only) |
| 12 | Experiments: data for the report | 2-3 h | tools/benchmark.py |
| 13 | Write the report | 4 h | (report document) |
| 14 | Slides, demo practice, backup video, submit | 3-4 h | (slides, video, zip) |

Milestones: end of Day 3 the OS reports new files; end of Day 5 FileTidy sorts finished
downloads by itself (test folder); end of Day 7 log, Undo and rules work; end of Day 10
the app is finished (**feature freeze**).

## 7-day fast track (if time is short)

Each fast day joins two normal days, in the same order.

| Fast day | Guide days | Time |
|---|---|---|
| F1 | Day 1 + Day 2 | 4 h |
| F2 | Day 3 + Day 4 | 5 h |
| F3 | Day 5 + Day 6 | 6 h |
| F4 | Day 7 + Day 8 | 5 h |
| F5 | Day 9 + Day 10 (app finished) | 5 h |
| F6 | Day 11 + Day 12, then start the report | 5-6 h |
| F7 | Finish the report + Day 14 | 6 h |

Note: the earlier project plan (SysMon) had a deadline of 6 December 2026. If that
deadline applies to FileTidy, there are fewer than 7 days: join F6 and F7, keep the
experiments to E1-E3 and the report short. Ask me which plan we are using if
PROGRESS.md does not say.

---

## Day 1: Install everything, test the setup

- Goal: Python, VS Code, Git, the 5 libraries, the project folder, GitHub.
- Python 3.14.7 is already installed: skip installing Python. Check that it is 64-bit:
  `py -3.14 -c "import struct; print(struct.calcsize('P')*8)"` prints 64.
- Steps:
  1. `mkdir C:\Projects\filetidy` (not Desktop, Documents or OneDrive; no spaces).
  2. `py -3.14 -m venv .venv`, then `.venv\Scripts\Activate.ps1`; in VS Code select the
     .venv interpreter. If scripts are blocked:
     `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
  3. Write `requirements.txt` (5 pinned lines), then
     `python -m pip install --upgrade pip` and `pip install -r requirements.txt`.
  4. Write `check_setup.py`: prints Python and package versions (importlib.metadata),
     the Qt version, which watchdog observer is used (WindowsApiObserver ->
     "ReadDirectoryChangesW (Windows API)", InotifyObserver -> "inotify (Linux
     kernel)"), and free disk space; requires Python >= 3.11.
  5. `.gitignore` (`__pycache__/`, `*.pyc`, `.venv/`, `data/`, `test_downloads/`,
     `build/`, `dist/`, `*.spec`) and `README.md`; `git init`, first commit, GitHub repo
     `filetidy`, push.
- Done when: check_setup.py ends with "Everything is installed correctly!" and the
  Watching line says ReadDirectoryChangesW; files are on GitHub without .venv.
- Commit: `Day 1: setup`

## Day 2: Look at files the way the OS does

- Goal: learn scandir/stat, the settings file, and the messy test folder.
- Steps:
  1. Folders `core`, `ui`, `tools`, `tests`; `core/__init__.py` and `ui/__init__.py`
     with a one-line docstring.
  2. `utils.py`: fmt_size (rounds so 1023.99 KB shows as "1.0 MB"), fmt_time
     ("%Y-%m-%d %H:%M"), fmt_age ("today", "1 day", "N days", "N months", "N years").
  3. `config.py`: HERE, DATA_DIR, SETTINGS_PATH (data/settings.json), TEST_FOLDER
     (test_downloads), DEFAULTS, load() (defaults + saved values), save() (write .new,
     fsync, os.replace = atomic).
  4. `tools/make_test_files.py`: 18 files + 4 exact copies + notes_old.txt (same size
     as notes.txt, other bytes) = 23 files, dates set into the past with os.utime,
     random.seed(323). `--clean` empties only the test folder.
  5. `explore_files.py [FOLDER]` (default ~/Downloads, read only): 6 parts: scandir
     timing, top 10 types, biggest 5, oldest 5, os.stat fields of the biggest file
     (st_ctime: Windows = created, Linux = info changed; st_birthtime if present), the
     drive (psutil: file system, options, usage).
  6. Run explore_files.py on the REAL Downloads (read only) and save the output: the
     "before" data for experiment E5.
- Done when: "Made 23 test files in ...\test_downloads"; explore_files.py on the test
  folder shows 23 files and 71.0 MB; the real Downloads output is saved.
- Commit: `Day 2: settings, helpers, test folder`

## Day 3: Watch the folder: let the OS tell you

- Goal: OS change notifications with watchdog; see how browsers save downloads.
- Steps:
  1. `core/ready.py`: TEMP_EXTENSIONS {.crdownload, .part, .partial, .download,
     .opdownload, .tmp, .temp}, IGNORE_NAMES {desktop.ini, thumbs.db, .ds_store},
     is_temporary(path) (also "~$..." and names starting with "."),
     firefox_still_writing(path) (path + ".part" exists).
  2. `core/watcher.py`: NewFileHandler (on_created -> src_path, on_moved -> dest_path,
     only direct children of the folder, skips temporary files) and
     start_watching(folder, on_new_file) -> started daemon Observer, recursive=False.
  3. `tools/fake_download.py [name] [--mb 2] [--seconds 5] [--firefox]`: writes 10
     chunks into a temp name, then os.replace to the final name; never overwrites
     ("name (1).ext"); writes into settings["watch_folder"].
  4. `watch_test.py`: prints created/modified/moved/deleted events and
     ">>> FileTidy would sort: name".
- Done when: Chrome style shows "would sort: report.pdf" once, after the moved line;
  Firefox style shows "would sort: photo.jpg" twice (early, for the empty placeholder,
  and at the end); Ctrl+C stops watch_test.py cleanly.
- Commit: `Day 3: watch the folder, fake downloads`

## Day 4: The sorting brain and the safe move

- Goal: decide where a file goes (pure logic), move it safely, prove it with tests.
- Steps:
  1. `core/categories.py`: CATEGORIES (Documents, Images, Videos, Music, Archives,
     Installers, Code), OTHER, EXT_TO_CATEGORY, extension(), category_of(),
     clean_folder() (refuses empty, leading "/", ":", "..", and `<>"|?*`),
     rule_matches(), describe(), destination(name, rules) -> (subfolder, reason).
     Rules first, top to bottom, first match wins; then the file type.
  2. `core/mover.py`: unique_path() ("x (2).ext"...), move_file(src, dest_dir,
     name=None): os.rename; on errno EXDEV -> copy_then_delete (copy2, delete the
     original; if that fails, remove the copy and raise). Other errors are raised.
  3. `tests/test_core.py`: 10 tests (Categories 4, Ready 2, Mover 4; EXDEV and
     PermissionError are simulated with mock.patch).
  4. `sort_once.py`: dry run by default, `--go` really moves; then
     `make_test_files.py --clean`.
- Done when: `python tests/test_core.py` -> Ran 10 tests OK; the dry run lists 23 files
  and moves nothing; after --go every file is in the right subfolder of Sorted.
- Commit: `Day 4: sorting brain, safe move, 10 tests`

## Day 5: The worker thread: it sorts by itself

- Goal: producer-consumer: watchdog -> job queue -> one worker thread; the log.
- Steps:
  1. `core/log_db.py`: data/filetidy.db, table `actions` (see ARCHITECTURE.md),
     connect() (row_factory = sqlite3.Row, WAL), add(), recent(), get(),
     mark_undone(). One connection per thread.
  2. `core/trash.py`: recycle_bin_works(path) (Windows: GetDriveTypeW(drive) == 3
     DRIVE_FIXED, via ctypes), to_recycle_bin(path) (raises OSError if no bin, else
     send2trash).
  3. `core/worker.py`: the Worker QThread (full design in ARCHITECTURE.md). This file
     does not change after Day 5 (keep/_undo used from Day 6, _trash from Day 8).
  4. `main.py`: a simple window with a QListWidget log, the worker plus
     start_watching(watch_folder, worker.add_file); closeEvent stops the observer, then
     the worker.
  5. Test with fake downloads (Chrome, Firefox, CSE323_notes.pdf, setup.exe); Windows
     locked-file test:
     `python -c "f = open('test_downloads/locked.txt', 'w'); input('Press Enter ')"`
     (it waits, then moves about 2 s after Enter; after 30 tries it is skipped).
- Done when: the 4 downloads show with the right folder and reason; the status bar shows
  "Waiting for 1 file(s) to finish" for about 2 s after each download; data\filetidy.db
  exists; closing gives no error. The 23 old test files are NOT moved (only new files).
- Commit: `Day 5: worker thread, action log, first window`

## Day 6: The Activity tab: see it, undo it

- Goal: the real Activity tab instead of the simple list.
- Steps:
  1. `ui/activity_tab.py`: Folders group (Watching / Sorted into + Change...; refuses a
     drive root and the home folder; the sorted folder must not be the watched folder),
     buttons Pause sorting (checkable), Sort existing files now, "Also sort them when
     FileTidy starts", Undo selected move, Show in folder (`explorer /select,`), a
     table Time/What/File/Details/Size coloured by action, refreshed 300 ms after the
     last event, reselects by action id. Own SQLite connection (UI thread).
  2. `main.py`: QTabWidget with the Activity tab, restart_watcher(), sort_on_start,
     status bar messages.
- Test: close FileTidy, `make_test_files.py --clean`, start; Sort existing -> 23 moved
  rows; Undo budget.xlsx -> restored, stays; Pause + fake download -> waits; Resume ->
  moved; Show in folder; Change... with C:\ is refused; restart keeps the table.
- Commit: `Day 6: activity tab with undo, pause and folders`

## Day 7: Your own rules

- Goal: Rules tab: table of rules, Add/Remove/Move up/Move down/Save, a tester, a
  read-only table of file types.
- Steps: `ui/rules_tab.py` (read_rules(strict) raises ValueError "Rule N: ..."; Save ->
  config.save + worker.send("settings", settings)); add the tab in main.py.
- Test: tester "CSE323_lab3.pdf" -> University\CSE323; add rule invoice | pdf |
  Money/Bills; "Invoice_May.pdf" -> Money\Bills, "invoice.docx" -> Documents; Save ->
  "2 rule(s) saved."; fake download Invoice_May.pdf --mb 0.2 lands in Money\Bills;
  folder "../outside" -> "Rule 3: the folder is empty or not allowed ..."; rules survive
  a restart.
- Commit: `Day 7: rules tab`

## Day 8: Find duplicate files

- Goal: 3-step duplicate finder and the Duplicates tab.
- Steps:
  1. `core/scanner.py`: list_files(folder, subfolders, should_stop) -> [(path, size,
     mtime)] (stack instead of recursion, follow_symlinks=False, skips errors and temp
     files).
  2. `core/duplicates.py`: HEAD 4 KB, CHUNK 1 MB, size -> first 4 KB -> full SHA-256;
     keep_first (no "(n)"/"- Copy"/"_copy", then oldest); find_duplicates(folder,
     subfolders, progress, should_stop) -> (groups, stats).
  3. `tests/test_duplicates.py`: 3 tests.
  4. `ui/task_thread.py`: TaskThread(function, *args) with signals progress/result/
     failed and a cancelled flag (passes progress= and should_stop=).
  5. `ui/duplicates_tab.py`: tree of groups, extra copies ticked, refuses when all
     copies are ticked, confirm -> worker.send("trash", paths); rows removed on
     "trashed" events.
  6. main.py: add the tab, connect its on_worker_event.
- Test (fresh test folder + Sort existing first): "23 files checked: 4 groups of
  duplicates, 18.6 MB wasted. Step 1 left 10 files, step 2 left 8. The 3 steps read
  37.1 MB instead of 71.0 MB (52.3 %)." Send -> 4 trashed rows; files are in the Recycle
  Bin.
- Commit: `Day 8: duplicate finder and tab`

## Day 9: Clean up old and big files

- Goal: the Clean up tab.
- Steps: core/scanner.py adds old_files(folder, days, ...) (oldest first),
  big_files(folder, top=20, ...) (heapq.nlargest) and by_type(); tests/test_scanner.py
  (4 tests); ui/cleanup_tab.py (radio buttons Old files N days (90) / Biggest top N
  (20), table with unticked boxes, Select all/none, Send to Recycle Bin); add the tab.
- Test: Old files 90 days -> 5 files (41.1 MB) after Day 8's test, or 7 with a fresh
  test folder; Biggest top 5 starts with lecture_recording.mp4 (24.4 MB); tick
  song.mp3 -> trashed.
- Commit: `Day 9: clean up tab`

## Day 10: Stats, tray icon, one copy only (app finished)

- Goal: Stats tab, system tray, grouped pop-ups, single instance.
- Steps:
  1. `ui/stats_tab.py`: cards (Files sorted, Space freed, Moves undone + problems, Not
     sorted yet), bar charts "Files sorted, per folder" (top 8) and "Files sorted per
     day (last 14 days)" (undone = 0 only), drives table from psutil.disk_partitions;
     refresh on showEvent.
  2. `main.py` (biggest change): make_icon() ("FT"), tray menu (Show FileTidy, Pause
     sorting synced with the button, Sort existing files now, Show pop-ups, Quit
     FileTidy), pop-up grouping (1.5 s timer), X hides to tray unless quitting,
     quit_app(), QLockFile(data/filetidy.lock) with setStaleLockTime(0) and tryLock(100)
     ("already running" otherwise), setQuitOnLastWindowClosed(False) when a tray
     exists, `--hidden`.
  3. `tools/autostart.py on|off` (optional): FileTidy.bat in the Startup folder using
     .venv pythonw.exe and `--hidden`.
- Done when: Stats matches Activity; X hides, pop-ups still come, Quit ends the program;
  a second copy is refused; all 17 tests pass.
- Commit: `Day 10: stats tab, tray icon, single instance - app finished`
- **FEATURE FREEZE from here on.**

## Day 11: Buffer day: test it all, then go real

- Catch up on any missing day. Run the full checklist in `docs/TESTING.md`.
- Switch to the real Downloads only after a backup: (1) save explore_files.py output if
  not done, (2) Activity > Change... > Downloads, answer Yes for Downloads\Sorted,
  (3) leave "Also sort them when FileTidy starts" off, (4) test a real download,
  (5) Sort existing files now when ready, Undo what is wrong, (6) Duplicates and Clean
  up with care.
- Polish only: name in the window title ("FileTidy - CSE323 - Ragib Yasar Tasin"),
  screenshots in README (docs/ folder), comments.
- Commit: `Day 11: full test and polish`

## Day 12: Experiments

- `tools/benchmark.py` with sub-commands; details and expected numbers in
  `docs/REPORT.md`: E1 duplicates, E2 watch, E3 rename, E4 cache, E5 before/after.
- Run each 2-3 times, keep the middle value, save tables in results.txt.
- Commit: `Day 12: experiments`

## Day 13: Write the report

- Outline and the CO3 comparison table in `docs/REPORT.md`.

## Day 14: Slides, demo, submit

- 13-14 slides, the 5-minute demo script, backup video, optional FileTidy.exe
  (`pip install pyinstaller==6.22.3`,
  `pyinstaller --noconfirm --windowed --name FileTidy main.py`), submission checklist,
  `git archive -o filetidy_submit.zip HEAD`. All in `docs/REPORT.md`.
