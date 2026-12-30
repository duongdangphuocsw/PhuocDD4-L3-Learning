#!/usr/bin/env python3
"""Extract one roadmap item (title, deliverable, criteria, report folder) as JSON."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
HEADING = re.compile(r"^### (?P<id>[A-Z]\d{2}): (?P<title>.+)$")
DELIVERABLE = re.compile(r"^\*\*Cần nộp:\*\*\s*(?P<text>.+)$")
CRITERION = re.compile(r"^- \[[ xX]\] (?P<text>.+)$")


def parse_item(roadmap_text: str, item_id: str) -> dict | None:
    """Return the roadmap item dict, or None when the ID is not found."""
    item: dict | None = None
    for line in roadmap_text.splitlines():
        heading = HEADING.match(line)
        if heading:
            if item:
                break
            if heading["id"] == item_id:
                item = {"id": item_id, "title": heading["title"].strip(),
                        "deliverable": "", "criteria": []}
            continue
        if item is None:
            continue
        if line.startswith(("## ", "# ", "---")):
            break
        if match := DELIVERABLE.match(line):
            item["deliverable"] = match["text"].strip()
        elif match := CRITERION.match(line):
            item["criteria"].append(match["text"].strip())
    return item


def find_folder(repo_root: Path, item_id: str) -> str | None:
    """Return the existing '<module>/<ID> - <title>' folder relative to repo root."""
    matches = sorted(repo_root.glob(f"*/{item_id} - *"))
    dirs = [m for m in matches if m.is_dir()]
    return str(dirs[0].relative_to(repo_root)) if dirs else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("item_id", help="Roadmap ID, e.g. S07")
    parser.add_argument("--roadmap", type=Path, default=REPO_ROOT / "roadmap.md")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Z]\d{2}", args.item_id):
        print(f"error: invalid ID '{args.item_id}' (expected e.g. S07)", file=sys.stderr)
        return 1
    item = parse_item(args.roadmap.read_text(encoding="utf-8"), args.item_id)
    if item is None:
        print(f"error: {args.item_id} not found in {args.roadmap.name}", file=sys.stderr)
        return 1
    item["folder"] = find_folder(args.roadmap.parent, args.item_id)
    item["report_exists"] = bool(item["folder"]) and (args.roadmap.parent / item["folder"] / "report.md").is_file()
    print(json.dumps(item, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
