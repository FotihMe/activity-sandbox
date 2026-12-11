#!/usr/bin/env python3
"""Summarize file sizes by extension without modifying the scanned directory."""
import argparse
import json
import os
import sys
from collections import defaultdict
from pathlib import Path


def scan(root: Path):
    if not root.is_dir():
        raise ValueError('The specified directory does not exist')
    totals = defaultdict(lambda: {'files': 0, 'bytes': 0})
    errors = []
    def onerror(error):
        errors.append(str(error))
    for directory, dirs, files in os.walk(root, followlinks=False, onerror=onerror):
        dirs[:] = [d for d in dirs if not (Path(directory) / d).is_symlink()]
        for name in files:
            path = Path(directory) / name
            try:
                if path.is_symlink() or not path.is_file():
                    continue
                size = path.stat().st_size
                suffix = path.suffix.lower() or '(no extension)'
                totals[suffix]['files'] += 1
                totals[suffix]['bytes'] += size
            except OSError as error:
                errors.append(f'{path}: {error}')
    return dict(sorted(totals.items())), errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='Directory to scan')
    parser.add_argument('--json', action='store_true', help='Print JSON output')
    args = parser.parse_args(argv)
    try:
        totals, errors = scan(args.directory)
    except ValueError as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps({'extensions': totals, 'errors': errors}, ensure_ascii=False, indent=2))
    else:
        for suffix, stats in totals.items():
            print(f"{suffix}: {stats['files']} files, {stats['bytes']} bytes")
        for error in errors:
            print(f'Warning: {error}', file=sys.stderr)
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
