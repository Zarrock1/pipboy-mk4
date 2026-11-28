#!/usr/bin/env python3
"""Verify the copied STL files against the print manifest."""
import argparse
import hashlib
import json
from pathlib import Path


def fingerprint(path):
    digest = hashlib.sha1()
    size = path.stat().st_size
    digest.update(f"blob {size}\0".encode("ascii"))
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return size, digest.hexdigest()


def verify(root, entries):
    failures = []
    expected = {entry["file"] for entry in entries}
    present = {
        file.relative_to(root).as_posix()
        for file in (root / "stl").iterdir()
        if file.is_file() and file.suffix.lower() == ".stl"
    } if (root / "stl").is_dir() else set()
    for file in sorted(expected - present):
        failures.append(f"Missing: {file}")
    for entry in entries:
        file = entry["file"]
        if file not in present:
            continue
        try:
            if fingerprint(root / file) != (entry["size"], entry["git_blob"]):
                failures.append(f"Contents differ: {file}")
        except OSError as error:
            failures.append(f"Cannot read {file}: {error}")
    for file in sorted(present - expected):
        failures.append(f"Not in manifest: {file}")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-dir", type=Path, default=Path(__file__).resolve().parent,
                        help="folder containing manifest.json and stl/")
    args = parser.parse_args()
    try:
        entries = json.loads((args.print_dir / "manifest.json").read_text(encoding="utf-8"))
        failures = verify(args.print_dir, entries)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(1, f"Cannot verify the print kit: {error}\n")
    if failures:
        parser.exit(1, "\n".join(failures) + "\n")
    print(f"Verified {len(entries)} STL files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
