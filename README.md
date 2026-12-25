# Smart File Organizer

A Python command-line tool that cleans up messy folders (like `Downloads`) by sorting files into subfolders based on file type.

## Features
- Sorts files into **Images, Documents, Spreadsheets, Presentations, Videos, Audio, Archives, Code, Other**
- `--dry-run` mode to preview changes safely
- `--undo` to revert the last run (moves are logged to `.organizer_log.json`)
- Never overwrites files — duplicates become `file (1).pdf`, `file (2).pdf`, ...
- Skips hidden files and existing folders
- Unit tests with `unittest`
- No external dependencies (standard library only)

## Usage
```bash
# Preview what will happen
python3 organizer.py ~/Downloads --dry-run

# Organize the folder
python3 organizer.py ~/Downloads

# Revert the last run
python3 organizer.py ~/Downloads --undo
```

### Example Output
```
Organized files:
  lecture_notes.pdf  ->  Documents/
  screenshot.png  ->  Images/
  project.zip  ->  Archives/

Summary:
  Documents      1
  Images         1
  Archives       1
  Total          3
```

## Run Tests
```bash
python3 -m unittest test_organizer.py -v
```

## Tech Stack
- Python 3 (`pathlib`, `shutil`, `argparse`, `json`, `unittest`)
