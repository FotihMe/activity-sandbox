# File Inventory

A small Python CLI that summarizes how many files and bytes each extension uses in a directory. It scans recursively, skips symbolic links, and does not modify files.

```bash
python inventory.py /path/to/folder
python inventory.py /path/to/folder --json
python -m unittest discover -s tests -v
```

Requires Python 3.9 or later; no third-party packages. Read errors are reported and result in a nonzero exit code.

## Repository history

This repository originally served as an activity sandbox. Its initial 2,001 synthetic commits were generated without code changes and do not represent 2,001 separate development contributions. The File Inventory project was added later.
