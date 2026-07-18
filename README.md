# Smart File Organizer System

**Category:** Business & Office Automation
**Problem Statement #102** — Brainovison Solutions India Pvt Ltd project list

## Aim
To automatically organize files into folders based on type and content, removing
the manual effort of sorting cluttered folders like Downloads or Desktop.

## Problem it solves
Most people's Downloads/Desktop folders accumulate hundreds of unsorted files —
images, PDFs, videos, installers — making it hard to find anything. This tool
scans a chosen folder and sorts every file into a clearly labeled category
folder automatically, with one click.

## Key Features
- **One-click organizing** — pick any folder and sort it instantly.
- **7 smart categories** — Images, Documents, Videos, Audio, Archives, Code,
  Installers, plus an "Others" catch-all.
- **Safe by design** — never overwrites a file; auto-renames duplicates
  (`file_1.txt`, `file_2.txt`, ...).
- **Undo button** — every run writes a JSON log so the entire operation can be
  reversed in one click.
- **Live progress bar** — shows which file is being processed in real time.
- **Runs in the background thread** — the UI never freezes, even on folders
  with thousands of files.

## Tech Stack
| Layer          | Technology                          |
|----------------|--------------------------------------|
| Language       | Python 3                             |
| GUI            | Tkinter (built into Python, no install needed) |
| File operations| `os`, `shutil`, `pathlib`            |
| Undo log       | JSON                                 |
| Concurrency    | `threading` (keeps UI responsive)    |

## How It Works (Algorithm)
1. User selects a folder via a file-browser dialog.
2. The app lists every file directly inside that folder.
3. Each file's extension is looked up in a category map
   (e.g. `.jpg` → Images, `.pdf` → Documents).
4. A sub-folder for that category is created (if it doesn't already exist)
   and the file is moved into it.
5. Every move is appended to a log list.
6. Once done, the log is saved as `.smart_organizer_log.json` inside the
   organized folder — this powers the Undo feature.
7. If the user clicks **Undo**, the app reads the log and moves every file
   back to its original path, then deletes any now-empty category folders.

## Files in this project
- `organizer_core.py` — all file-sorting and undo logic (no GUI code, so it
  can be tested independently or reused in a CLI/web version).
- `smart_file_organizer.py` — the Tkinter desktop app; run this file.

## How to Run
```bash
python3 smart_file_organizer.py
```
Requires Python 3.7+. Tkinter ships with most standard Python installations
(on Linux you may need `sudo apt install python3-tk` if it's missing).

## Possible Future Enhancements (great for a viva / demo pitch)
- Content-based sorting (e.g. group PDFs by keywords using text extraction).
- Watch a folder continuously and auto-organize new downloads in real time.
- Add a "Rules" tab so users can define custom categories/extensions.
- Package as a `.exe`/`.app` with PyInstaller for one-click install.
- Cloud version that organizes a linked Google Drive / OneDrive folder.

## Why this fits an SIH/SDG submission
- Directly demonstrates automation reducing manual, repetitive digital work.
- Zero external dependencies or paid APIs — fully offline and free to run.
- Small, understandable codebase that's easy to explain and extend live during
  a demo or viva.
