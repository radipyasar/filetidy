"""FileTidy settings: which folder to watch, where sorted files go, and the rules.

They are saved in data/settings.json, so they are kept after a restart.
Until Day 11 we only use a TEST folder, so a bug can never touch your real files.
"""
import copy
import json
import os
# ^ copy makes real copies of the defaults, json reads and writes the settings
#   file, os works with paths and files.

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")
SETTINGS_PATH = os.path.join(DATA_DIR, "settings.json")
TEST_FOLDER = os.path.join(HERE, "test_downloads")
# ^ HERE is the project folder (the folder that holds this file). Every other
#   path is built from it, so the program works wherever you start it from.

DEFAULTS = {
    "watch_folder": TEST_FOLDER,                         # the folder FileTidy watches
    "dest_folder": os.path.join(TEST_FOLDER, "Sorted"),  # sorted files go in here
    "rules": [                                           # your own rules (Day 7)
        {"contains": "CSE323", "ext": "", "folder": "University/CSE323"},
    ],
    "sort_on_start": False,   # sort the files that are already there at start (Day 6)
    "popups": True,           # pop-up message near the clock after a move (Day 10)
}
# ^ The settings FileTidy uses when nothing is saved yet. By default it watches
#   the TEST folder, and the one rule sends CSE323 files to University/CSE323.


def load():
    """Read data/settings.json. A missing key gets its default value."""
    settings = copy.deepcopy(DEFAULTS)
    # ^ Start with a full copy of the defaults (deepcopy also copies the list of
    #   rules, so changing the settings never changes DEFAULTS).
    try:
        with open(SETTINGS_PATH, encoding="utf-8") as f:
            settings.update(json.load(f))
    except FileNotFoundError:
        pass                                   # first start: use the defaults
    except (OSError, ValueError) as e:         # broken file: use the defaults
        print("[config] could not read the settings:", e)
    # ^ Lay the saved values on top of the defaults. No file yet: keep the
    #   defaults. A broken file: say so and keep the defaults (never crash).
    return settings


def save(settings):
    """Write the settings safely: first into a new file, then swap it in.
    If the PC crashes in the middle, you have the old file or the new one,
    never half a file."""
    os.makedirs(DATA_DIR, exist_ok=True)
    # ^ Make the data folder if it does not exist yet.
    tmp = SETTINGS_PATH + ".new"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)
        f.flush()
        os.fsync(f.fileno())                   # push the bytes from RAM to the disk
    # ^ Write everything into settings.json.new. flush() empties Python's buffer,
    #   fsync() makes the OS write its copy from RAM onto the disk.
    os.replace(tmp, SETTINGS_PATH)             # one step: old file -> new file
    # ^ Swap the new file in with one atomic step (a rename). Anyone who reads
    #   the settings sees the old file or the new one, never half of one.
