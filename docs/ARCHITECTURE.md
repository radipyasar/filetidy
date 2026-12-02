# FileTidy architecture

## The big picture

```
OPERATING SYSTEM (Windows / Linux): file system, change notifications, Recycle Bin, drives
      |  ReadDirectoryChangesW / inotify                      ^ scandir, read
      v                                                       |
watchdog thread  --put("new", path)-->  JOB QUEUE  <--put(job)--  UI thread (window, 5 tabs)
                                            |                        ^           ^
                                          get()                  event signal   result
                                            v                        |           |
                          WORKER THREAD (the ONLY thread that changes files)   Scan threads
                          waits until a download is finished, moves it,       (TaskThread:
                          Undo, Recycle Bin, logs every action                 READ only)
                                |                    |
                     moves files, Recycle Bin     data/filetidy.db (SQLite log)
```

## Rules of the design (keep them)

1. **One worker thread changes files.** Moves, undo and trash all happen in
   `core/worker.py`. This serializes all file changes, so no other locks are needed.
2. **Everyone else only sends jobs** through `worker.send(kind, data)` or
   `worker.add_file(path)` (the watchdog thread). The queue (`queue.Queue`) has the lock
   inside (producer-consumer).
3. **The worker talks back only with the Qt signal** `event = Signal(dict)`. Qt delivers
   it in the UI thread, so the tabs may change widgets there.
4. **Read-only scans** (Duplicates, Clean up) run in `ui/task_thread.py`'s TaskThread.
   They never change files; deleting is a "trash" job for the worker.
5. **One SQLite connection per thread.** The worker opens its own inside `run()`; the
   Activity and Stats tabs have their own (UI thread). WAL lets them read while the
   worker writes.
6. **Settings are copied, not shared.** The worker keeps `dict(data)` from the
   "settings" job; tabs replace lists in the settings instead of changing them in place.
7. **Never overwrite, never delete for good.** `unique_path` picks "name (2).ext";
   deleting goes to the Recycle Bin, only on fixed drives.
8. **Watch only the folder itself** (recursive=False). Sorted lives inside Downloads;
   watching subfolders would make every move a new event.

## Is a download finished? (core/ready.py + worker._check_pending)

A file is moved only when all of these hold:
- its name is not temporary (.crdownload, .part, .partial, .download, .opdownload,
  .tmp, .temp, "~$...", names starting with ".", desktop.ini, thumbs.db, .ds_store);
- no `name.part` exists next to it (Firefox writes an empty placeholder first);
- its size and st_mtime stayed the same for `STABLE_SECONDS = 2`;
- the move does not raise PermissionError (Windows: the file is still open). Then it
  retries every 2 s, at most `MAX_TRIES = 30` times, then logs an error and skips it.

## Job types (worker.send(kind, data))

| kind | data | what the worker does |
|---|---|---|
| `"new"` | path | `_remember(path)`: add to `pending` (skip temporary files and kept files) |
| `"existing"` | None | scandir the watch folder, `_remember` every file (not folders) |
| `"undo"` | action id | `_undo(id)`: move the file back to its old folder, keep it, mark undone, log "restored" |
| `"pause"` | True/False | while paused, pending files are not checked or moved |
| `"settings"` | settings dict | `self.settings = dict(data)` |
| `"trash"` | list of paths | `_trash(path)` for each: Recycle Bin, log "trashed" |

`keep` = {key(path): mtime}: a restored file is not sorted again while its mtime stays
the same; a new download with the same name (new mtime) is sorted normally.
`key(path)` = `os.path.normcase(os.path.abspath(path))`.

A bad job never kills the thread: `_take_jobs` catches the exception and emits an
error event ("<kind> failed: ...").

## Events (worker.event.emit(dict))

| type | keys |
|---|---|
| `waiting` | count |
| `moved` | id, name, folder, size, reason, path, count |
| `restored` | name, path |
| `trashed` | name, path, size |
| `error` | name, message |

## The log table (core/log_db.py, data/filetidy.db)

```sql
CREATE TABLE IF NOT EXISTS actions (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    time   REAL NOT NULL,      -- seconds since 1970
    action TEXT NOT NULL,      -- 'moved', 'restored', 'trashed' or 'error'
    name   TEXT NOT NULL,      -- the file name
    src    TEXT,               -- where the file was
    dst    TEXT,               -- where it went
    folder TEXT,               -- the target folder, e.g. 'Images'
    size   INTEGER,            -- bytes
    note   TEXT,               -- why it was moved, or the error message
    undone INTEGER DEFAULT 0   -- 1 = this move was undone
);
CREATE INDEX IF NOT EXISTS idx_actions_time ON actions (time);
```

Functions: `connect(path=DB_PATH)` (row_factory=sqlite3.Row, WAL), `add(con, action,
name, src=None, dst=None, folder=None, size=None, note=None)` -> id,
`recent(con, limit=300)`, `get(con, id)`, `mark_undone(con, id)`.
Stats counts only `action = 'moved' AND undone = 0` for "files sorted".

## Settings (config.py, data/settings.json)

```python
DEFAULTS = {
    "watch_folder": TEST_FOLDER,                         # the folder FileTidy watches
    "dest_folder": os.path.join(TEST_FOLDER, "Sorted"),  # sorted files go in here
    "rules": [{"contains": "CSE323", "ext": "", "folder": "University/CSE323"}],
    "sort_on_start": False,
    "popups": True,
}
```
`load()` merges the saved file over the defaults (prints "[config] could not read the
settings" if broken). `save()` writes `settings.json.new`, fsyncs, then `os.replace`.
A rule: `{"contains": text, "ext": "pdf" or ".pdf" or "", "folder": "A/B"}`.

## Categories (core/categories.py)

Documents (.pdf .doc .docx .txt .rtf .odt .md .xls .xlsx .csv .ppt .pptx), Images (.jpg
.jpeg .png .gif .bmp .webp .svg .heic), Videos (.mp4 .mkv .avi .mov .wmv .webm), Music
(.mp3 .wav .m4a .flac .aac .ogg), Archives (.zip .rar .7z .tar .gz .bz2 .xz), Installers
(.exe .msi .msix .apk .dmg .deb), Code (.py .c .cpp .h .java .js .html .css .ipynb .json
.sql), otherwise Other. `destination(name, rules)` returns (subfolder, reason); reasons
look like "your rule: name has 'CSE323'" or "file type .pdf".

## Modules and their functions

| File | Contents |
|---|---|
| `config.py` | HERE, DATA_DIR, SETTINGS_PATH, TEST_FOLDER, DEFAULTS, load(), save() |
| `utils.py` | fmt_size(n), fmt_time(ts), fmt_age(ts) |
| `core/ready.py` | TEMP_EXTENSIONS, IGNORE_NAMES, is_temporary(path), firefox_still_writing(path) |
| `core/watcher.py` | NewFileHandler(folder, on_new_file), start_watching(folder, on_new_file) -> observer |
| `core/categories.py` | CATEGORIES, OTHER, EXT_TO_CATEGORY, extension, category_of, clean_folder, rule_matches, describe, destination |
| `core/mover.py` | unique_path(path), move_file(src, dest_dir, name=None) -> new path, copy_then_delete(src, dst) |
| `core/log_db.py` | DB_PATH, SCHEMA, connect, add, recent, get, mark_undone |
| `core/trash.py` | DRIVE_FIXED = 3, recycle_bin_works(path), to_recycle_bin(path) |
| `core/worker.py` | STABLE_SECONDS = 2, MAX_TRIES = 30, key(path), class Worker(QThread): add_file, send, stop, run, _take_jobs, _do, _remember, _check_pending, _sort, _undo, _trash, _error |
| `core/scanner.py` | list_files(folder, subfolders=True, should_stop=None), old_files(folder, days, ...), big_files(folder, top=20, ...), by_type(folder) |
| `core/duplicates.py` | HEAD = 4 KB, CHUNK = 1 MB, COPY_NAME, hash_file(path, limit=None), keep_first, split_by_hash, find_duplicates(folder, subfolders=True, progress=None, should_stop=None) -> (groups, stats) |
| `ui/task_thread.py` | TaskThread(function, *args): signals progress, result, failed; `cancelled` flag |
| `ui/activity_tab.py` | ActivityTab(worker, settings): folders_changed signal, on_worker_event, refresh, undo_selected, show_selected, pick_watch_folder, pick_dest_folder, apply_folders, set_paused, set_sort_on_start |
| `ui/rules_tab.py` | RulesTab(worker, settings): load, add_rule, remove_rule, move, read_rules(strict), test_name, save |
| `ui/duplicates_tab.py` | DuplicatesTab(worker, settings): scan, stop, show_result, select_extra, send_to_bin, on_worker_event |
| `ui/cleanup_tab.py` | CleanupTab(worker, settings): scan, show_result, rows, set_all, send_to_bin, on_worker_event |
| `ui/stats_tab.py` | Card, BarChart, StatsTab(settings): showEvent, refresh, show_drives |
| `main.py` | make_icon(), MainWindow (tabs, tray, pop-ups, restart_watcher, closeEvent, quit_app), main() (QLockFile, --hidden) |
| `tools/*.py` | make_test_files, fake_download, autostart, benchmark |

`stats` from find_duplicates has: files, bytes_total, bytes_read, after_step1,
after_step2, groups, wasted (size x (copies - 1)).

## Final folder structure

```
filetidy/
|-- CLAUDE.md, docs/                 notes for Claude Code (this folder)
|-- main.py  config.py  utils.py  requirements.txt  README.md  .gitignore
|-- check_setup.py  explore_files.py  watch_test.py  sort_once.py
|-- core/   ready.py watcher.py categories.py mover.py log_db.py trash.py worker.py
|           scanner.py duplicates.py
|-- ui/     activity_tab.py rules_tab.py task_thread.py duplicates_tab.py
|           cleanup_tab.py stats_tab.py
|-- tests/  test_core.py test_duplicates.py test_scanner.py
|-- tools/  make_test_files.py fake_download.py autostart.py benchmark.py
|-- data/            settings.json, filetidy.db, filetidy.lock (made by the app, not in git)
`-- test_downloads/  the TEST folder (made by the tools, not in git)
```
