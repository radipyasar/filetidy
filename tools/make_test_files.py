"""Make a messy fake Downloads folder for testing: test_downloads/

Run:  python tools/make_test_files.py           -> adds the test files
      python tools/make_test_files.py --clean   -> empties the test folder first
It only ever writes inside the test folder, never in your real folders.
"""
import os
import random
import shutil
import sys
import time

# Let Python find config.py, which is one folder up
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa: E402
# ^ This file is in tools/, but config.py is in the project folder. We add the
#   project folder to Python's search list (sys.path), then import config.

DAY = 86400
# (file name, size in KB, how many days ago it was last changed)
FILES = [
    ("lecture01.pdf", 900, 3), ("lecture02.pdf", 1200, 2),
    ("CSE323_assignment.pdf", 300, 1), ("CSE323_lab_report.docx", 120, 5),
    ("notes.txt", 4, 10), ("budget.xlsx", 45, 40), ("slides_final.pptx", 2500, 20),
    ("photo_beach.jpg", 3100, 200), ("screenshot.png", 450, 1), ("meme.gif", 800, 120),
    ("lecture_recording.mp4", 25000, 95), ("song.mp3", 4200, 400),
    ("project.zip", 6000, 15), ("setup_vscode.exe", 9000, 150),
    ("homework.py", 3, 2), ("data.json", 12, 7), ("mystery.xyz", 50, 60),
    ("README", 2, 30),
]
# ^ 18 files of many types, sizes and ages, like a real Downloads folder.
# exact copies (the same bytes): the duplicate finder must find these
COPIES = [("lecture01.pdf", "lecture01 (1).pdf"),
          ("photo_beach.jpg", "photo_beach (1).jpg"),
          ("setup_vscode.exe", "setup_vscode (1).exe"),
          ("project.zip", "project - Copy.zip")]
# ^ 4 copies with the names Windows and browsers give to copies.


def main():
    folder = config.TEST_FOLDER
    if "--clean" in sys.argv and os.path.isdir(folder):
        shutil.rmtree(folder)                     # only the TEST folder
    os.makedirs(folder, exist_ok=True)
    # ^ With --clean, delete the whole test folder first. Then make sure it exists.
    random.seed(323)                              # the same files every time
    now = time.time()
    for name, kb, age in FILES:
        path = os.path.join(folder, name)
        with open(path, "wb") as f:
            f.write(random.randbytes(kb * 1024))
        t = now - age * DAY
        os.utime(path, (t, t))                    # set "last opened" and "last changed"
    # ^ Write each file with random bytes of the right size. seed(323) makes the
    #   "random" bytes the same on every run. os.utime() moves the file's dates
    #   into the past, so some files look months old.
    for original, copy_name in COPIES:
        shutil.copy2(os.path.join(folder, original), os.path.join(folder, copy_name))
    # ^ copy2 copies the bytes AND the dates, so each copy is an exact twin.
    # same SIZE as notes.txt but different bytes: the duplicate finder's step 1
    # thinks it may be a copy, and step 2 shows that it is not
    with open(os.path.join(folder, "notes_old.txt"), "wb") as f:
        f.write(random.randbytes(4 * 1024))
    print(f"Made {len(FILES) + len(COPIES) + 1} test files in {folder}")
    # ^ 18 + 4 + 1 = 23 files.


if __name__ == "__main__":
    main()
# ^ Run main() only when you start this file yourself (not when it is imported).
