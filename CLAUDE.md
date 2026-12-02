# FileTidy: CSE323 term project

FileTidy is a desktop app (Python + Qt) that watches the Downloads folder, waits until
each download is finished, and moves it into the right folder. It also finds duplicate,
old and big files, sends them to the Recycle Bin, keeps a log with Undo, and shows
statistics. It is the term project for **CSE323 Operating System Design** (North South
University). Student: **Ragib Yasar Tasin**.

The project is built step by step over 14 days, following the PDF guide
`FileTidy_Build_Guide.pdf`. The full plan is in `docs/PLAN.md`, and where we are now is
in `docs/PROGRESS.md` (imported below). **Always check PROGRESS.md first**, so you know
which day we are on and what is already done.

@docs/PROGRESS.md

## Other docs (read them when the task needs them)

| File | What is in it | Read it when |
|---|---|---|
| `docs/PLAN.md` | The 14-day routine, the 7-day fast track, each day's files, steps, checks and commit message | Starting or finishing a day, or asked "what next?" |
| `docs/ARCHITECTURE.md` | Threads, job queue, job and event types, database table, settings, every module and function | Writing or changing any code |
| `docs/TESTING.md` | Unit tests, the full manual checklist, the expected numbers | Testing, or after any change |
| `docs/ERRORS.md` | Known errors and their fixes | Something breaks |
| `docs/REPORT.md` | Course outcomes, experiments E1-E5, report outline, CO3 table, slides, demo script, viva | Days 12-14, report or viva questions |

## How to work with me

- I am a student, and I must **explain every line in my viva**. Keep the code simple and
  readable at a student level, with short comments in plain English. No clever tricks,
  no extra frameworks, no type-hint-heavy or enterprise style.
- Explain things in **simple, plain words**. Start with a one-sentence answer, then short
  bullet points.
- **Follow the plan.** Work only on the current day unless I ask for something else.
  Do not jump ahead, and do not add features that are not in the plan.
- **Feature freeze after Day 10:** from Day 11 on, only fix bugs, test, and help with the
  report, slides and demo.
- The code must stay the same as in the guide (the guide shows every file in full). If
  the reference copy exists at `C:\Projects\filetidy_code` (the unzipped
  `filetidy_code.zip`, one folder per day: day01 ... day10, day12), compare with it
  first when something breaks. Change the design only if I ask, and tell me when the
  code no longer matches the guide.
- After finishing a day's work: run that day's checks (`docs/PLAN.md`), update
  `docs/PROGRESS.md`, and suggest the git commit message from the plan. Only commit or
  push when I ask.

## Safety rules (never break these)

1. **Never touch my real Downloads folder** (or any folder outside this project) until
   Day 11, and only after I say I made a backup. Until then FileTidy works only on the
   test folder `test_downloads/` inside the project.
2. **Never delete files for good.** Deleting always goes through the Recycle Bin
   (`core/trash.py`, Send2Trash), and only on fixed drives.
3. **Only the worker thread (`core/worker.py`) moves or deletes files.** Tabs and other
   threads only send it jobs.
4. Never run `tools/make_test_files.py --clean` on anything but the test folder (the tool
   only ever deletes `test_downloads/`). Close FileTidy before running it.
5. Never commit `.venv/`, `data/` or `test_downloads/` (they are in `.gitignore`).

## Tech stack

- **Python 3.14.7** on my laptop (Windows, 64-bit), and the guide uses 3.14 too.
  Create the venv with `py -3.14 -m venv .venv`. Minimum is 3.11 (watchdog needs it).
  Anaconda is also installed: if the prompt shows `(base)`, run `conda deactivate`.
- Pinned in `requirements.txt` (do not change versions unless I ask):
  `PySide6-Essentials==6.12.0`, `watchdog==7.1.1`, `Send2Trash==2.2.0`,
  `psutil==7.2.2`, `pyqtgraph==0.14.0` (pyqtgraph installs numpy).
- Built-in: `sqlite3`, `os`, `shutil`, `hashlib`, `queue`, `ctypes`, `heapq`, `unittest`.
- Editor: VS Code. Version control: Git + GitHub (repo name `filetidy`).
- Optional, Day 14 only: PyInstaller 6.22.3.

## Commands (PowerShell, from the project folder `C:\Projects\filetidy`)

```powershell
.venv\Scripts\Activate.ps1              # activate the venv (prompt shows (.venv))
pip install -r requirements.txt         # install the libraries
python check_setup.py                   # test the installation (Day 1)
python tools/make_test_files.py         # make the TEST Downloads folder (23 files)
python tools/make_test_files.py --clean # empty it and make it again
python tools/fake_download.py           # fake a Chrome download (report.pdf)
python tools/fake_download.py photo.jpg --firefox --mb 1   # Firefox-style download
python explore_files.py [FOLDER]        # look at a folder the OS way (read only)
python watch_test.py                    # print the raw OS events (Day 3)
python sort_once.py [--go]              # sort the test folder once, dry run first (Day 4)
python main.py [--hidden]               # the app (Day 5 on)
python tests/test_core.py               # 10 tests (Day 4 on)
python tests/test_duplicates.py         # 3 tests (Day 8 on)
python tests/test_scanner.py            # 4 tests (Day 9 on)
python tools/benchmark.py duplicates|watch|rename|cache [...]   # experiments (Day 12)
python tools/autostart.py on|off        # start with Windows (optional, Day 10)
```

Always run commands **from the project folder**, never from inside `tools/` or `tests/`
(otherwise `import config` fails).

## Code style

- Max line length 88. Plain functions and small classes.
- **Comment style (important):** after each part of the code (a few lines that do one
  thing) there is a comment that starts with `# ^` and explains, in simple words,
  what the lines just above it do. Longer explanations continue on lines starting
  with `#   `. Every file in the guide is written like this: keep this style in all
  new or changed code, and never remove these comments.
- Simple English in all user-facing text (labels, messages, errors).
- Every file starts with a one-line docstring saying what it is.
- Paths: always `os.path.join`, never hard-coded `\` or `/`. Compare paths with
  `os.path.normcase(os.path.abspath(p))` (Windows ignores upper/lower case).
- UI code never blocks: slow work goes to a `TaskThread` (read-only scans) or to the
  worker (anything that changes files).
- Widgets are changed only in the UI thread; threads talk to the UI with Qt signals.

## The platform

- The guide and my laptop are **Windows 10/11**. Write code that works on Windows first;
  Linux must keep working too (the original testing was done on Linux).
- Windows-only pieces: `GetDriveTypeW` in `core/trash.py`, `explorer /select,` in
  `ui/activity_tab.py`, `tools/autostart.py`, and the "file in use" lock
  (PermissionError, WinError 32). These were not run on Windows before; Day 11 checks
  them.
