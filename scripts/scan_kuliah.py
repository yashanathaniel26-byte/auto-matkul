#!/usr/bin/env python3
"""Scan ~/Documents/Kuliah to list active courses, subfolders, and context files."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

DEFAULT_ROOT = Path.home() / "Documents" / "Kuliah"
SKIP_DIRS = {
    ".git",
    "__pycache__",
    "node_modules",
    ".venv",
    "venv",
    "target",
    "build",
    "dist",
    ".ipynb_checkpoints",
}
SKIP_PREFIXES = (".", "~$")


def should_skip(name: str) -> bool:
    return name in SKIP_DIRS or name.startswith(SKIP_PREFIXES)


def collect_files(folder: Path, max_depth: int = 3, max_files: int = 60) -> list[str]:
    results: list[str] = []
    if not folder.exists():
        return results

    base_parts = len(folder.parts)
    for root, dirs, files in os.walk(folder):
        root_path = Path(root)
        rel_depth = len(root_path.parts) - base_parts
        dirs[:] = sorted(d for d in dirs if not should_skip(d))
        if rel_depth >= max_depth:
            dirs[:] = []

        for fname in sorted(files):
            if should_skip(fname):
                continue
            rel = (root_path / fname).relative_to(folder)
            results.append(str(rel))
            if len(results) >= max_files:
                results.append("... (truncated)")
                return results
    return results


def scan_courses(kuliah_root: Path, include_archive: bool = False) -> dict:
    active_dir = kuliah_root / "01-Active"
    archive_dir = kuliah_root / "02-Archive"

    data: dict = {
        "kuliah_root": str(kuliah_root),
        "active_dir": str(active_dir),
        "courses": [],
        "extra_dirs": [],
    }

    scan_targets = [("01-Active", active_dir)]
    if include_archive and archive_dir.exists():
        scan_targets.append(("02-Archive", archive_dir))

    for group_name, target_dir in scan_targets:
        if not target_dir.exists():
            continue
        for entry in sorted(target_dir.iterdir()):
            if not entry.is_dir() or should_skip(entry.name):
                continue
            subfolders = {}
            for sub in sorted(entry.iterdir()):
                if sub.is_dir() and not should_skip(sub.name):
                    subfolders[sub.name] = collect_files(sub)
                elif sub.is_file() and not should_skip(sub.name):
                    subfolders.setdefault("_root_files", []).append(sub.name)

            data["courses"].append(
                {
                    "group": group_name,
                    "name": entry.name,
                    "path": str(entry),
                    "subfolders": subfolders,
                }
            )

    if kuliah_root.exists():
        for entry in sorted(kuliah_root.iterdir()):
            if entry.is_dir() and not should_skip(entry.name) and entry.name not in {"01-Active", "02-Archive"}:
                data["extra_dirs"].append(str(entry))

    return data


def matches_query(course: dict, query_terms: list[str]) -> bool:
    if not query_terms:
        return True
    haystack_parts = [course["name"].lower()]
    for sub_name, files in course["subfolders"].items():
        haystack_parts.append(sub_name.lower())
        haystack_parts.extend(f.lower() for f in files)
    haystack = " ".join(haystack_parts)
    return any(term in haystack for term in query_terms)


def print_text(data: dict, query_terms: list[str]) -> None:
    print(f"Kuliah Root: {data['kuliah_root']}")
    print(f"Active Dir : {data['active_dir']}")
    if data["extra_dirs"]:
        print(f"Other Dirs : {', '.join(Path(p).name for p in data['extra_dirs'])}")
    print()

    matched = [c for c in data["courses"] if matches_query(c, query_terms)]
    if not matched:
        print("No courses matched the query. Showing all courses instead:\n")
        matched = data["courses"]

    for course in matched:
        print(f"[{course['group']}] {course['name']}")
        print(f"  Path: {course['path']}")
        for sub_name, files in course["subfolders"].items():
            print(f"  - {sub_name}/ ({len(files)} items)")
            for f in files[:20]:
                print(f"      {f}")
            if len(files) > 20:
                print(f"      ... (+{len(files) - 20} more)")
        print()


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan university course folders under ~/Documents/Kuliah.")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="Path to Kuliah root directory")
    parser.add_argument("--query", "-q", type=str, default="", help="Space-separated keywords to filter courses/files")
    parser.add_argument("--include-archive", action="store_true", help="Also scan 02-Archive")
    parser.add_argument("--json", action="store_true", help="Output JSON instead of text")
    args = parser.parse_args()

    if not args.root.exists():
        print(f"Error: Kuliah root does not exist: {args.root}", file=sys.stderr)
        return 1

    data = scan_courses(args.root, include_archive=args.include_archive)
    query_terms = [t.strip().lower() for t in args.query.split() if t.strip()]

    if args.json:
        if query_terms:
            data["courses"] = [c for c in data["courses"] if matches_query(c, query_terms)]
        print(json.dumps(data, indent=2))
    else:
        print_text(data, query_terms)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
