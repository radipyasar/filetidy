"""Day 1 test: are Python and all the libraries installed correctly?

Run:  python check_setup.py
"""
import platform
import sys
from importlib.metadata import version
# ^ platform tells us the OS, sys tells us the Python version, and version()
#   reads the version number of an installed library.

print("Python    :", sys.version.split()[0], "on", platform.system(),
      platform.release())
if sys.version_info < (3, 11):
    print("ERROR: you need Python 3.11 or newer (this guide uses 3.14)")
    sys.exit(1)
# ^ Print the Python version and the OS (e.g. "3.14.7 on Windows 11").
#   watchdog 7 needs Python 3.11 or newer, so we stop here if it is older.

for package in ["PySide6-Essentials", "watchdog", "Send2Trash", "psutil", "pyqtgraph"]:
    print(f"{package:<10}:", version(package))
# ^ Print the version of each library. If one is missing, version() raises an
#   error (PackageNotFoundError): then the venv is not active or pip failed.

import psutil                                   # noqa: E402  (after the version check)
from PySide6 import QtCore                      # noqa: E402
from send2trash import send2trash               # noqa: E402,F401
from watchdog.observers import Observer         # noqa: E402
# ^ Now really import each library. "noqa" only tells the style checker that
#   these imports come after the version check on purpose.

print("Qt        :", QtCore.qVersion())
# ^ The version of the Qt library inside PySide6.

# watchdog picks the best way to watch folders on this OS
HOW = {"WindowsApiObserver": "ReadDirectoryChangesW (Windows API)",
       "InotifyObserver": "inotify (Linux kernel)",
       "FSEventsObserver": "FSEvents (macOS)"}
print("Watching  :", HOW.get(Observer.__name__, Observer.__name__))
# ^ watchdog chooses a different "observer" class on each OS. We look at its
#   name and print which OS function it will use to watch folders.

disk = psutil.disk_usage(".")
GB = 1024 ** 3
print(f"This disk : {disk.free / GB:.0f} GB free of {disk.total / GB:.0f} GB")
# ^ Ask the OS how big the drive of the project folder is and how much is
#   free. 1 GB = 1024 x 1024 x 1024 bytes.

print()
print("Everything is installed correctly!")
# ^ If we got here, every import worked.
