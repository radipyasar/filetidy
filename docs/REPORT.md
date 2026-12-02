# Report, experiments, slides, demo and viva

## Course outcomes (CSE323)

| CO | Weight | Where FileTidy shows it |
|---|---|---|
| CO1: judge which OS constructs to use in a resource-constrained system | 70 % | OS events instead of polling (E2). One worker thread + job queue (producer-consumer, no race conditions). 3-step duplicate finder reads about half the data (E1). 1 MB chunks keep memory small. Debounce timers. Lock file: only one FileTidy runs |
| CO2: a system that talks to hardware through the OS's system-level API, and analyzes the data | 20 % | watchdog uses ReadDirectoryChangesW (Windows) / inotify (Linux). File system calls: scandir, stat, rename, replace, fsync. Send2Trash calls the Windows shell (SHFileOperationW); ctypes calls GetDriveTypeW in kernel32.dll; psutil for drives. Every action is logged in SQLite and analyzed (Stats tab, experiments) |
| CO3: compare OS designs on current platforms | 10 % | Windows vs Linux: folder watching, rename semantics, file locking, case, trash, file times, paths (table below) |

Textbook: Silberschatz, Operating System Concepts, 10th edition: system calls (Ch. 2),
threads (Ch. 4), synchronization, producer-consumer, readers-writers (Ch. 6-7),
interrupts vs polling (Ch. 12), file systems (Ch. 13-15), Linux and Windows case
studies (Ch. 20-21).

## Experiments (Day 12, `tools/benchmark.py`)

E1 and E4 only read (safe on the real Downloads). E2 and E3 use their own subfolders of
test_downloads and delete them afterwards. Run each 2-3 times, use the middle value.
The numbers below were measured on the Linux test PC with the test folder.

| Exp. | Command | Test-PC result | What it shows |
|---|---|---|---|
| E1 | `python tools/benchmark.py duplicates [FOLDER]` (default ~/Downloads) | 3 steps: 0.04 s, 37.1 MB read; hash every file: 0.07 s, 71.0 MB; both 4 groups | Cheap checks first save disk reads; on a real Downloads the saving is usually much bigger |
| E2 | `python tools/benchmark.py watch` | Events: 10 of 10, avg 1 ms, max 1 ms, 0 folder reads. Polling every 5 s: avg 2,843 ms, max 4,756 ms, 6 reads | Notifications beat polling in speed and wasted work (interrupts vs polling) |
| E3 | `python tools/benchmark.py rename [--mb 200] [--other D:\temp]` | rename 0.06 ms, 0 B copied; copy + delete 67 ms, 200 MB; move to another drive (a RAM disk there) 76 ms | Rename changes metadata only; another drive needs every byte copied |
| E4 | `python tools/benchmark.py cache [FOLDER]` | Run 1 and run 2 both about 1,000 MB/s (files were already in RAM) | The page cache. Do it right after a restart; if both runs are equal, the files were cached or SHA-256 is the limit |
| E5 | `python explore_files.py` before (Day 2/11) and after, plus a Stats screenshot | (the user's own data) | What FileTidy did: files in Downloads, size, types, space freed |

## Report outline (Day 13)

| # | Section | What to write | Length |
|---|---|---|---|
| 1 | Title page | Course, section, name and ID, instructor, date | 1 page |
| 2 | Abstract | What FileTidy is, what it does, main results (events 1 ms vs polling 2.8 s; half the data read) | 5-6 lines |
| 3 | Introduction and objectives | The problem (messy Downloads, E5 numbers), objectives | 1/2 page |
| 4 | OS concepts used | System calls, threads, producer-consumer, mutual exclusion, interrupts vs polling, file-system metadata, rename, page cache (with chapters) | 1-2 pages |
| 5 | System design | Stack table, architecture diagram, threads and job types, the log table, folder structure | 1-2 pages |
| 6 | Implementation | One part per feature: waiting for downloads, safe move, Undo, rules, duplicates, clean up, stats and tray; key idea + screenshot each | 3-4 pages |
| 7 | Results and analysis | E1-E5 tables, a chart or two, what each shows | 2-3 pages |
| 8 | Windows vs Linux (CO3) | The table below + own observations (locked.txt test, st_ctime) | 1 page |
| 9 | Testing | 17 unit tests, Day 11 checklist | 1/2 page |
| 10 | Limitations and future work | One folder only; rules only by name and type; Undo one move at a time; autostart and Show in folder are for Windows. Ideas: several folders, rules by size or age, a saved hash cache, a real Windows service | 1/2 page |
| 11 | Conclusion | What was built and learned | 1 paragraph |
| 12 | References | Textbook; docs of Python os, watchdog, Send2Trash, Qt for Python, SQLite; Microsoft docs ReadDirectoryChangesW, MoveFileExW, GetDriveTypeW; man pages inotify(7), rename(2) | - |

Tips: number and caption every figure; never show a number without saying what it
means; include the CO table; the student writes in their own words (help them explain,
do not write the whole report for them unless asked).

## CO3 comparison table

| | Windows 10/11 (NTFS) | Linux (ext4) | Where FileTidy deals with it |
|---|---|---|---|
| Watching a folder | ReadDirectoryChangesW on a folder handle; changes arrive in a buffer the program gives | inotify: inotify_add_watch per folder; events read from a file descriptor | watcher.py; check_setup.py Watching line; E2 |
| Rename onto an existing name | os.rename fails (FileExistsError); os.replace replaces | rename() silently replaces | mover.py unique_path |
| Move to another drive | fails with ERROR_NOT_SAME_DEVICE (Python: EXDEV) | fails with EXDEV | mover.py copy_then_delete; E3 |
| A file that is open | usually locked against rename/delete (sharing modes: mandatory) | locks are advisory: an open file can be renamed/deleted | worker.py retries PermissionError; locked.txt test |
| Upper/lower case | case-insensitive (case kept) | case-sensitive | key() and normcase in worker.py / watcher.py |
| Deleted files | Recycle Bin on each fixed drive; none on USB sticks / network drives | freedesktop Trash (~/.local/share/Trash) | trash.py GetDriveTypeW; Send2Trash |
| File times | st_ctime = created (3.12+ also st_birthtime) | st_ctime = last change of the file's information | explore_files.py part 5; Clean up uses st_mtime |
| Paths and names | drive letters, backslashes; `< > : " / \ \| ? *` and names like CON, NUL not allowed; 260 characters unless long paths are on | one tree from /; only / and the zero byte not allowed; 4096 bytes | categories.py clean_folder |

## Slides (Day 14, 13-14 slides)

1 Title; 2 Problem and objectives (E5 "before"); 3 Tech stack; 4 Architecture diagram;
5 Is the download finished?; 6 The safe move (E3, never overwrite, Undo);
7 Producer-consumer; 8 Rules; 9 Duplicates (3 steps + E1); 10 Clean up and Stats;
11 Results (E2, E4, E5); 12 Windows vs Linux; 13 Limitations and future work;
14 Thank you / questions.

## Demo script (about 5 minutes)

Before: FileTidy watches the TEST folder, "Also sort them when FileTidy starts" is off,
`python tools/make_test_files.py --clean`, start FileTidy, a second terminal with the
venv active.
1. Activity (30 s): the OS tells FileTidy about new files; no polling.
2. Sort existing (30 s): 23 files sorted, each with its reason.
3. Live download (1 min): `python tools/fake_download.py lecture05.pdf --mb 20
   --seconds 10`; nothing happens during it; moved 2 s after the end.
4. Firefox style (30 s): `--firefox`; the placeholder is not moved early.
5. Undo (30 s): the file is back and stays.
6. Rules (45 s): the tester, then `fake_download.py Invoice_Dec.pdf --mb 0.2` ->
   Money\Bills (rule from Day 7).
7. Duplicates (1 min): find, the 3-step numbers, send copies to the Recycle Bin, open
   the bin.
8. Stats and tray (30 s): Stats; X (still running); second copy refused; Quit.

Backup plan: screen video of the full demo, screenshots in the slides, a copy on a USB
stick and GitHub, laptop charged.

## Submission checklist

- Latest code pushed (git status clean); README with screenshots; requirements.txt
  complete (fresh-install test passed)
- Report PDF (e.g. CSE323_Section_Name_ID_Report.pdf); slides; backup video
- Project zip without .venv, data, test_downloads: `git archive -o filetidy_submit.zip HEAD`
- Optional FileTidy.exe: `pip install pyinstaller==6.22.3`,
  `pyinstaller --noconfirm --windowed --name FileTidy main.py`; output in
  dist\FileTidy (data and the test folder end up in dist\FileTidy\_internal)

## Viva questions (practice; short answers)

1. What is FileTidy? (watches Downloads, waits until finished, moves; duplicates, old
   and big files to the Recycle Bin; log with Undo; stats)
2. How does it know a new file arrived? (ReadDirectoryChangesW / inotify via watchdog)
3. Why not poll? (late and wasteful; E2: 2.8 s avg and 6 reads vs 1 ms and 0 reads)
4. How do you know a download is finished? (temp names, Firefox .part, size + mtime
   stable 2 s, retry when locked)
5. Where is producer-consumer? (watchdog + UI produce jobs, worker consumes;
   queue.Queue has a mutex and condition variables)
6. Why one worker? (serializes file changes; no other locks; one disk anyway)
7. Where is mutual exclusion? (queue lock, lock file between processes, SQLite writer)
8. Can the worker change the window? (no; signal -> UI thread)
9. Why is a same-drive move instant? (only folder entries change; E3)
10. Another drive? (EXDEV -> copy then delete; remove the copy if the delete fails)
11. Same name already there? (unique_path; TOCTOU race, tiny risk)
12. How does Undo work? (log row src/dst; move back; keep mtime; mark undone)
13. Why the Recycle Bin? (recoverable; no bin on USB/network -> GetDriveTypeW check)
14. Why 3 steps for duplicates? (size free, first 4 KB, then SHA-256; E1)
15. Same SHA-256 for different files? (possible in theory, never found; 2^256 values)
16. Why 1 MB pieces? (memory stays small for any size)
17. What is the page cache? (RAM for recently read file data; E4)
18. Atomic operation? (settings: new file + fsync + os.replace; browser rename)
19. Windows vs Linux in the project? (locking, rename, case, st_ctime)
20. What would you improve? (several folders, size/age rules, hash cache, a service)
