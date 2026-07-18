"""
organizer_core.py
------------------
Pure logic for the Smart File Organizer System (no GUI dependencies).
Kept separate from the Tkinter UI so it can be unit-tested or reused
in a CLI / web version later.
"""

import shutil
import json
from datetime import datetime
from pathlib import Path

CATEGORY_MAP = {
    "Images":     [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".tiff", ".heic"],
    "Documents":  [".pdf", ".doc", ".docx", ".txt", ".xls", ".xlsx", ".ppt", ".pptx",
                   ".csv", ".odt", ".rtf"],
    "Videos":     [".mp4", ".mkv", ".mov", ".avi", ".wmv", ".flv", ".webm"],
    "Audio":      [".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a"],
    "Archives":   [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Code":       [".py", ".java", ".c", ".cpp", ".js", ".html", ".css", ".json", ".ipynb"],
    "Installers": [".exe", ".msi", ".apk", ".dmg", ".deb"],
}

LOG_FILE_NAME = ".smart_organizer_log.json"


def get_category(file_ext: str) -> str:
    file_ext = file_ext.lower()
    for category, extensions in CATEGORY_MAP.items():
        if file_ext in extensions:
            return category
    return "Others"


def organize_folder(target_folder: str, progress_callback=None):
    target_path = Path(target_folder)
    if not target_path.is_dir():
        raise NotADirectoryError(f"{target_folder} is not a valid folder")

    files = [f for f in target_path.iterdir() if f.is_file() and f.name != LOG_FILE_NAME]
    total = len(files)
    summary = {cat: 0 for cat in list(CATEGORY_MAP.keys()) + ["Others"]}
    move_log = []

    for idx, file_path in enumerate(files, start=1):
        category = get_category(file_path.suffix)
        dest_folder = target_path / category
        dest_folder.mkdir(exist_ok=True)

        dest_file = dest_folder / file_path.name
        counter = 1
        while dest_file.exists():
            dest_file = dest_folder / f"{file_path.stem}_{counter}{file_path.suffix}"
            counter += 1

        shutil.move(str(file_path), str(dest_file))
        move_log.append({"from": str(file_path), "to": str(dest_file)})
        summary[category] += 1

        if progress_callback:
            progress_callback(idx, total, file_path.name)

    log_data = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "target_folder": str(target_path),
        "moves": move_log,
    }
    with open(target_path / LOG_FILE_NAME, "w", encoding="utf-8") as f:
        json.dump(log_data, f, indent=2)

    return summary, len(files)


def undo_last_organize(target_folder: str):
    log_path = Path(target_folder) / LOG_FILE_NAME
    if not log_path.exists():
        raise FileNotFoundError("No previous organize operation found for this folder.")

    with open(log_path, "r", encoding="utf-8") as f:
        log_data = json.load(f)

    restored = 0
    for move in log_data["moves"]:
        src = Path(move["to"])
        dest = Path(move["from"])
        if src.exists():
            shutil.move(str(src), str(dest))
            restored += 1

    for category in CATEGORY_MAP.keys():
        cat_folder = Path(target_folder) / category
        if cat_folder.is_dir() and not any(cat_folder.iterdir()):
            cat_folder.rmdir()
    others_folder = Path(target_folder) / "Others"
    if others_folder.is_dir() and not any(others_folder.iterdir()):
        others_folder.rmdir()

    log_path.unlink()
    return restored
