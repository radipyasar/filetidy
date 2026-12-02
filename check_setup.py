"""Day 1 test: are Python and all the libraries installed correctly?

Run:  python check_setup.py
"""
import platform
import sys
from importlib.metadata import version

print("Python    :", sys.version.split()[0], "on", platform.system(),
      platform.release())
if sys.version_info < (3, 11):
    print("ERROR: you need Python 3.11 or newer (3.13 is recommended)")
    sys.exit(1)

for package in ["PySide6-Essentials", "watchdog", "Send2Trash", "psutil", "pyqtgraph"]:
    print(f"{package:<10}:", version(package))

import psutil                                   # noqa: E402  (after the version check)
from PySide6 import QtCore                      # noqa: E402
from send2trash import send2trash               # noqa: E402,F401
from watchdog.observers import Observer         # noqa: E402

print("Qt        :", QtCore.qVersion())
# watchdog picks the best way to watch folders on this OS
HOW = {"WindowsApiObserver": "ReadDirectoryChangesW (Windows API)",
       "InotifyObserver": "inotify (Linux kernel)",
       "FSEventsObserver": "FSEvents (macOS)"}
print("Watching  :", HOW.get(Observer.__name__, Observer.__name__))
disk = psutil.disk_usage(".")
GB = 1024 ** 3
print(f"This disk : {disk.free / GB:.0f} GB free of {disk.total / GB:.0f} GB")
print()
print("Everything is installed correctly!")
