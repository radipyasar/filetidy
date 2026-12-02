# Known errors and fixes

Method: read the last line of the error (what), find "File ..., line N" in one of our
files (where), compare that file with the same day's folder in
`C:\Projects\filetidy_reference` (the unzipped filetidy_code.zip), then fix.

| Error message (or symptom) | Fix | Day |
|---|---|---|
| 'python' opens the Microsoft Store / is not recognized | Use `py -3.14`; turn off App execution aliases for python | 1 |
| running scripts is disabled on this system | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` | 1 |
| ModuleNotFoundError: No module named 'watchdog' (or PySide6, send2trash) | Activate the venv; select the .venv interpreter; `pip install -r requirements.txt` | any |
| you need Python 3.11 or newer / No matching distribution found | The venv uses an old or 32-bit Python: delete .venv, make it with `py -3.14` (64-bit) | 1 |
| Could not load the Qt platform plugin "xcb" (Linux) | `sudo apt install libxcb-cursor0` | 1 |
| IndentationError / unexpected indent | Spaces broke while copying from the PDF: copy from the reference | any |
| No module named 'config' (or core, ui) | Run from the project folder; core and ui need `__init__.py` | 2+ |
| FileNotFoundError ... Downloads | Pass the real Downloads path (OneDrive may have moved it) | 2 |
| watch_test.py prints nothing | Both programs must use the test folder; delete data\settings.json if edited | 3 |
| A test FAILS (AssertionError) | Compare that function with the reference | 4, 8, 9 |
| PermissionError: [WinError 32] ... used by another process | A program has the file open; the worker retries by itself | 4-5 |
| SQLite objects created in a thread can only be used in that same thread | Open the worker's connection inside `run()`, not in `__init__` | 5 |
| QThread: Destroyed while thread is still running | closeEvent must stop the observer and the worker | 5 |
| A download is never moved | Still growing, or name.part exists; keep STABLE_SECONDS = 2 | 5 |
| "PROBLEM -: new failed: ..." | An exception inside a job; the text tells what | 5+ |
| database is locked | Close DB Browser for SQLite or open the DB read-only | 5+ |
| The restored file is sorted again at once | keep lines in worker.py (_remember, _undo) missing; worker.py is unchanged since Day 5 | 6 |
| New files are not noticed any more | make_test_files.py --clean ran while FileTidy was open; restart FileTidy | 6+ |
| 'MainWindow' object has no attribute 'log' | Old Day 5 lines in main.py; replace the whole file | 6 |
| Explorer opens Documents instead of the file | The comma in "/select," is missing | 6 |
| "Cannot watch the folder" | The folder was deleted or renamed; choose it again | 6 |
| My rule is not used | Press Save rules; try the name in the tester (spaces count) | 7 |
| [config] could not read the settings | data\settings.json is broken; delete it | 7 |
| The window freezes during a scan | Run the scan in a TaskThread | 8 |
| Rows stay after Send to Recycle Bin | Connect the tab's on_worker_event in main.py | 8-9 |
| not sent to the Recycle Bin: this drive has no Recycle Bin | Correct behaviour on USB sticks / network drives | 8-9 |
| unexpected keyword argument 'progress' | The function given to TaskThread must accept progress= and should_stop=; use the Day 9 scanner.py | 8-9 |
| A paint device can only be painted by one painter at a time | `painter.end()` in make_icon() | 10 |
| "FileTidy is already running" but it is not | Delete data\filetidy.lock | 10 |
| No pop-ups (Windows) | Focus assist / Do not disturb off; Show pop-ups ticked | 10 |
| No tray icon (Linux GNOME) | Needs the AppIndicator extension; without a tray X closes normally | 10 |
| The charts are empty | Nothing moved yet, or every move undone | 10 |
