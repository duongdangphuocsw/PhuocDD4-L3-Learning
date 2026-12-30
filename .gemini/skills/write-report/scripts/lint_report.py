#!/usr/bin/env python3
"""Lint a roadmap report.md. Exit 0 = pass, 1 = errors (printed one per line)."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MAX_LINES = 60
LINK = re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")
ABSOLUTE = ("/Users/", "file://")
PLACEHOLDER = re.compile(r"\b(TODO|TBD)\b")


def section(lines: list[str], name: str) -> list[str]:
    """Return body lines of '## <name>' (until next '## ')."""
    body: list[str] = []
    active = False
    for line in lines:
        if line.startswith("## "):
            active = line[3:].strip().lower() == name
            continue
        if active:
            body.append(line)
    return body


def lint(report: Path) -> list[str]:
    errors: list[str] = []
    lines = report.read_text(encoding="utf-8").splitlines()
    folder_id = report.resolve().parent.name.split(" - ")[0]
    if not lines or not lines[0].startswith(f"# {folder_id}:"):
        errors.append(f"title: first line must start with '# {folder_id}:'")
    if len(lines) > MAX_LINES:
        errors.append(f"length: {len(lines)} lines > {MAX_LINES}")
    text = "\n".join(lines)
    if any(token in text for token in ABSOLUTE):
        errors.append("portability: absolute path or file:// link found")
    if PLACEHOLDER.search(text):
        errors.append("placeholder: TODO/TBD found")
    submission = "\n".join(section(lines, "submission"))
    if not LINK.search(submission):
        errors.append("submission: needs at least one link")
    for required in ("steps", "result", "evidence"):
        if not "".join(section(lines, required)).strip():
            errors.append(f"{required}: section missing or empty")
    for target in LINK.findall(text):
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        if not (report.parent / target.split("#")[0]).exists():
            errors.append(f"link: broken relative link '{target}'")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    if not args.report.is_file():
        print(f"error: {args.report} not found", file=sys.stderr)
        return 1
    errors = lint(args.report)
    for error in errors:
        print(error)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
