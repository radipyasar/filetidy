"""Day 2: look at a folder the way the OS sees it. This script only READS files.

Run:  python explore_files.py                 -> your real Downloads folder
      python explore_files.py "C:\\Users\\you\\Desktop"
"""
import collections
import os
import sys
import time

import psutil

from utils import fmt_age, fmt_size, fmt_time
# ^ Built-in modules first, then psutil (installed with pip), then our own
#   helpers from utils.py.

if len(sys.argv) > 1:
    folder = sys.argv[1]
else:
    folder = os.path.join(os.path.expanduser("~"), "Downloads")
folder = os.path.abspath(folder)
print("Folder:", folder)
# ^ sys.argv holds the words after "python explore_files.py". If you gave a
#   folder, use it; if not, use your Downloads folder (~ = your user folder).

# 1. One os.scandir() call gives the names (and on Windows also sizes and dates)
files, folders = [], 0
start = time.perf_counter()
with os.scandir(folder) as entries:
    for entry in entries:
        if entry.is_dir(follow_symlinks=False):
            folders += 1
        elif entry.is_file(follow_symlinks=False):
            st = entry.stat()
            files.append((entry.name, st.st_size, st.st_mtime))
ms = (time.perf_counter() - start) * 1000
total = sum(size for _, size, _ in files)
print(f"\n=== 1. Contents (read in {ms:.1f} ms) ===")
print(f"{len(files)} files and {folders} folders, {fmt_size(total)} in total")
# ^ scandir() asks the OS for the list of the folder. We count the folders and
#   keep (name, size, last change) for each file. perf_counter() measures how
#   long it took, in milliseconds.

# 2. Which file types use the most space?
print("\n=== 2. File types (top 10 by space) ===")
by_type = collections.defaultdict(lambda: [0, 0])          # ext -> [count, bytes]
for name, size, _ in files:
    ext = os.path.splitext(name)[1].lower() or "(none)"
    by_type[ext][0] += 1
    by_type[ext][1] += size
# ^ For every file take its extension (".pdf"), and add 1 to its count and its
#   size to its bytes. defaultdict starts every new extension at [0, 0].
for ext, (count, size) in sorted(by_type.items(), key=lambda x: -x[1][1])[:10]:
    print(f"  {ext:<10} {count:>5} files   {fmt_size(size):>10}")
# ^ Sort the types by bytes, biggest first (the minus sign), and print the top 10.

# 3. The biggest and the oldest files
print("\n=== 3. Biggest 5 files ===")
for name, size, mtime in sorted(files, key=lambda f: -f[1])[:5]:
    print(f"  {fmt_size(size):>10}   {name}")
# ^ Sort all files by size, biggest first, and print the first 5.
print("\n=== 4. Oldest 5 files (time since the last change) ===")
for name, size, mtime in sorted(files, key=lambda f: f[2])[:5]:
    print(f"  {fmt_age(mtime):>10}   {name}")
# ^ Sort by the last-change time, oldest first, and print the first 5.

# 5. One file in detail: the stat() system call
if files:
    name = max(files, key=lambda f: f[1])[0]
    st = os.stat(os.path.join(folder, name))
    print(f"\n=== 5. os.stat() of the biggest file: {name} ===")
    print("  st_size      (bytes)         :", f"{st.st_size:,}")
    print("  st_mtime     (last changed)  :", fmt_time(st.st_mtime))
    print("  st_atime     (last opened)   :", fmt_time(st.st_atime),
          "  <- not always updated")
    print("  st_ctime                     :", fmt_time(st.st_ctime),
          "  <- Windows: created, Linux: info changed")
    if hasattr(st, "st_birthtime"):
        print("  st_birthtime (created)       :", fmt_time(st.st_birthtime))
# ^ os.stat() asks the OS for the facts it keeps about a file (its metadata):
#   size and three or four times. st_birthtime only exists on some systems
#   (Windows with Python 3.12+), so we check with hasattr() first.

# 6. The drive the folder is on
print("\n=== 6. The drive ===")
best = None
for part in psutil.disk_partitions():
    mount = os.path.normcase(part.mountpoint)
    if os.path.normcase(folder).startswith(mount):
        if best is None or len(mount) > len(os.path.normcase(best.mountpoint)):
            best = part                          # the longest match is the right drive
# ^ psutil lists all drives. The folder's drive is the one whose path the
#   folder starts with (C:\ on Windows). On Linux "/" matches everything, so
#   we keep the longest match. normcase() ignores upper/lower case on Windows.
usage = psutil.disk_usage(folder)
if best:
    print(f"  Drive {best.mountpoint}   file system: {best.fstype}   "
          f"options: {best.opts[:30]}")
print(f"  {fmt_size(usage.free)} free of {fmt_size(usage.total)} "
      f"({usage.percent}% used)")
# ^ Print the drive, its file system (NTFS on Windows), its options (rw =
#   read and write, fixed = a normal disk) and how much space is free.
