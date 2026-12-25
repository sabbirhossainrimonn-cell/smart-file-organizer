#!/usr/bin/env python3
"""
Smart File Organizer

Sorts files in a folder into subfolders by type (Images, Documents, Videos, ...).
Supports dry-run mode, undo, and a log of every move.
"""

import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".heic"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".md", ".pages"},
    "Spreadsheets": {".xls", ".xlsx", ".csv", ".numbers", ".ods"},
    "Presentations": {".ppt", ".pptx", ".key", ".odp"},
    "Videos": {".mp4", ".mov", ".avi", ".mkv", ".webm", ".flv"},
    "Audio": {".mp3", ".wav", ".aac", ".flac", ".m4a", ".ogg"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".dmg"},
    "Code": {".py", ".js", ".html", ".css", ".java", ".c", ".cpp", ".json", ".ts", ".sh"},
}

LOG_FILE_NAME = ".organizer_log.json"


def get_category(file_path: Path) -> str:
    ext = file_path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return "Other"


def unique_destination(dest: Path) -> Path:
    """Avoid overwriting: file.pdf -> file (1).pdf -> file (2).pdf ..."""
    if not dest.exists():
        return dest
    counter = 1
    while True:
        candidate = dest.with_name(f"{dest.stem} ({counter}){dest.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def organize(folder: Path, dry_run: bool = False) -> list:
    moves = []

    for item in sorted(folder.iterdir()):
        if item.is_dir() or item.name.startswith("."):
            continue
        if item.name == LOG_FILE_NAME:
            continue

        category = get_category(item)
        target_dir = folder / category
        destination = unique_destination(target_dir / item.name)

        moves.append({"from": str(item), "to": str(destination), "category": category})

        if not dry_run:
            target_dir.mkdir(exist_ok=True)
            shutil.move(str(item), str(destination))

    return moves


def save_log(folder: Path, moves: list) -> None:
    log_path = folder / LOG_FILE_NAME
    log = {"timestamp": datetime.now().isoformat(timespec="seconds"), "moves": moves}
    log_path.write_text(json.dumps(log, indent=2))


def undo(folder: Path) -> int:
    log_path = folder / LOG_FILE_NAME
    if not log_path.exists():
        print("Nothing to undo: no log file found.")
        return 0

    log = json.loads(log_path.read_text())
    restored = 0
    for move in reversed(log["moves"]):
        src, dst = Path(move["to"]), Path(move["from"])
        if src.exists():
            shutil.move(str(src), str(unique_destination(dst)))
            restored += 1

    # Remove empty category folders
    for category in list(CATEGORIES) + ["Other"]:
        cat_dir = folder / category
        if cat_dir.is_dir() and not any(cat_dir.iterdir()):
            cat_dir.rmdir()

    log_path.unlink()
    return restored


def print_summary(moves: list, dry_run: bool) -> None:
    if not moves:
        print("No files to organize.")
        return

    summary = {}
    for move in moves:
        summary[move["category"]] = summary.get(move["category"], 0) + 1

    header = "Planned moves (dry run):" if dry_run else "Organized files:"
    print(header)
    for move in moves:
        print(f"  {Path(move['from']).name}  ->  {move['category']}/")

    print("\nSummary:")
    for category, count in sorted(summary.items(), key=lambda x: -x[1]):
        print(f"  {category:<14} {count}")
    print(f"  {'Total':<14} {len(moves)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Organize files in a folder by type.")
    parser.add_argument("folder", help="Path to the folder to organize")
    parser.add_argument("--dry-run", action="store_true", help="Show what would happen without moving files")
    parser.add_argument("--undo", action="store_true", help="Undo the last organize operation")
    args = parser.parse_args()

    folder = Path(args.folder).expanduser().resolve()
    if not folder.is_dir():
        print(f"Error: '{folder}' is not a valid folder.")
        sys.exit(1)

    if args.undo:
        count = undo(folder)
        print(f"Restored {count} file(s).")
        return

    moves = organize(folder, dry_run=args.dry_run)
    print_summary(moves, args.dry_run)

    if moves and not args.dry_run:
        save_log(folder, moves)
        print("\nRun with --undo to revert these changes.")


if __name__ == "__main__":
    main()
