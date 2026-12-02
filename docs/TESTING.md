# FileTidy testing

## Unit tests (17 in total)

```powershell
python tests/test_core.py        # Day 4+: 10 tests (categories, rules, unsafe folders,
                                 # temp files, Firefox, unique names, never overwrite,
                                 # other drive via mocked EXDEV, file in use via mocked
                                 # PermissionError)
python tests/test_duplicates.py  # Day 8+: 3 tests (same size other bytes, same first
                                 # 4 KB other end, empty files ignored)
python tests/test_scanner.py     # Day 9+: 4 tests (old files, big files, by type,
                                 # x.crdownload never listed)
```
Each test makes its own files in a `tempfile.TemporaryDirectory`. All must print OK.
Run all three after any code change.

## The test folder (expected numbers)

`python tools/make_test_files.py --clean` makes 23 files, 71.0 MB, in test_downloads
(random.seed(323), so always the same):
- 18 files: lecture01.pdf, lecture02.pdf, CSE323_assignment.pdf,
  CSE323_lab_report.docx, notes.txt, budget.xlsx, slides_final.pptx, photo_beach.jpg,
  screenshot.png, meme.gif, lecture_recording.mp4 (24.4 MB), song.mp3 (13 months old),
  project.zip, setup_vscode.exe, homework.py, data.json, mystery.xyz, README
- 4 exact copies: lecture01 (1).pdf, photo_beach (1).jpg, setup_vscode (1).exe,
  project - Copy.zip
- notes_old.txt: same size as notes.txt, other bytes

Expected results:
- sort_once.py dry run: 23 files would be moved (CSE323 files -> University\CSE323 by
  the default rule; README and mystery.xyz -> Other).
- Duplicates (fresh folder, after Sort existing): "23 files checked: 4 groups of
  duplicates, 18.6 MB wasted. Step 1 left 10 files, step 2 left 8. The 3 steps read
  37.1 MB instead of 71.0 MB (52.3 %)."
- Clean up, Old files 90 days: 7 files on a fresh folder, 5 (41.1 MB) after the 4
  copies were trashed. Biggest: lecture_recording.mp4 (24.4 MB) first.

Always **close FileTidy before** `make_test_files.py --clean` (it deletes the watched
folder; the watcher would lose it).

## Running the app headless (for Claude Code checks)

The app can be started without a screen to check that it starts and closes cleanly:
```bash
QT_QPA_PLATFORM=offscreen python main.py      # Linux / Git Bash
```
```powershell
$env:QT_QPA_PLATFORM="offscreen"; python main.py   # PowerShell; then Remove-Item Env:QT_QPA_PLATFORM
```
It runs until stopped, so prefer a short script that creates `MainWindow`, processes
events for a few seconds, sets `w.quitting = True`, calls `w.quit_app()`, and checks
the exit code. Never point it at the real Downloads.

## Full manual checklist (Day 11, still with the test folder)

| # | Feature | How to test it |
|---|---|---|
| 1 | Start | python main.py opens in a few seconds, no red text |
| 2 | Unit tests | 10 + 3 + 4 = 17 tests OK |
| 3 | Chrome-style download | fake_download.py: moved only after it ends, right folder and reason |
| 4 | Firefox-style download | --firefox: the empty file is not moved early |
| 5 | Big download | --mb 300 --seconds 20: nothing moves until it ends |
| 6 | Open file (Windows) | the locked.txt test: waits, moves after Enter |
| 7 | Sort existing files | moves every file in the folder; folders untouched |
| 8 | Undo | the file is back and stays there |
| 9 | Pause / Resume | nothing moves while paused; then the waiting file moves |
| 10 | Show in folder (Windows) | Explorer opens with the file selected |
| 11 | Rules | tester; Save; a bad rule is refused; still there after restart |
| 12 | Duplicates | fresh folder + Sort now: 4 groups, 18.6 MB; "Keep one copy" warning |
| 13 | Recycle Bin | files are really in the Recycle Bin and can be restored |
| 14 | USB stick (Windows) | two equal files on a stick, send one: refused (no Recycle Bin) |
| 15 | Clean up | old files (90 days) and biggest; nothing ticked at first |
| 16 | Stats | numbers match Activity; drives table shows C:\ NTFS fixed |
| 17 | Tray | X hides; pop-up comes; Pause from the menu; Quit ends the program |
| 18 | One copy only | a second python main.py is refused |
| 19 | Fresh install | clone the repo into a new folder, new venv, pip install, tests, main.py |

Items 6, 10, 14, 16 (Windows part) and autostart were never run on Windows before
(original testing was on Linux): watch them closely.
