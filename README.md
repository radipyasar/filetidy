# FileTidy - a smart Downloads cleaner

CSE323 (Operating System Design) term project, North South University.

FileTidy watches your Downloads folder. When a download finishes, it moves the
file into the right folder (Documents, Images, Videos, ...). It finds duplicate
files and old or big files, sends them to the Recycle Bin, keeps a log of every
action (with Undo), and shows statistics.

## How to run

    py -3.14 -m venv .venv          (Linux/macOS: python3 -m venv .venv)
    .venv\Scripts\Activate.ps1      (Linux/macOS: source .venv/bin/activate)
    pip install -r requirements.txt
    python main.py

## Tech stack

Python 3.14, PySide6 (Qt 6), watchdog, Send2Trash, psutil, pyqtgraph, SQLite
