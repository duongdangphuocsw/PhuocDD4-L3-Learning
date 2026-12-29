#!/usr/bin/env python3
"""Deterministic link and path-portability checker for submission dossiers.

Scans Markdown files under a target directory for:
1. Machine-local absolute paths (e.g., file:///Users/..., /Users/..., /home/...).
2. Broken relative Markdown links whose target file does not exist on disk.
3. Dossier directories that lack a README.md (or output.md) deliverable file.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import unquote

MARKDOWN_LINK_PATTERN = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
INLINE_CODE_PATTERN = re.compile(r"`[^`]*`")
NON_PORTABLE_PATH_PATTERN = re.compile(
    r"(?:file://)?/(?:Users|home|private)/[^\s)\"`>]+"
)
EXTERNAL_URI_PREFIXES: tuple[str, ...] = (
    "http://",
    "https://",
    "mailto:",
    "conversation://",
)
DELIVERABLE_DOC_NAMES: tuple[str, ...] = ("README.md", "output.md")


@dataclass(frozen=True)
class AuditIssue:
    """Represents a single link or portability violation."""

    category: str
    file: str
    line: int
    detail: str


def is_external_or_anchor_target(raw_target: str) -> bool:
    """Return True if a link target is an external URI or same-file anchor."""
    if not raw_target or raw_target.startswith("#"):
        return True
    return raw_target.startswith(EXTERNAL_URI_PREFIXES)


def strip_fragment_and_title(raw_target: str) -> str:
    """Extract the clean filesystem path portion from a Markdown link target."""
    cleaned = raw_target.strip()
    if " " in cleaned and (cleaned.endswith('"') or cleaned.endswith("'")):
        cleaned = cleaned.split(" ", 1)[0]
    path_part = cleaned.split("#", 1)[0].split("?", 1)[0]
    return unquote(path_part)


def check_line_portability(rel_file: str, line_no: int, line_text: str) -> list[AuditIssue]:
    """Flag machine-local absolute paths on a single Markdown line (ignoring inline code examples)."""
    scrubbed_line = INLINE_CODE_PATTERN.sub("", line_text)
    return [
        AuditIssue(
            category="non_portable_path",
            file=rel_file,
            line=line_no,
            detail=f"Found machine-local path '{match.group(0)}'; use a repo-relative path instead.",
        )
        for match in NON_PORTABLE_PATH_PATTERN.finditer(scrubbed_line)
    ]


def check_line_links(
    md_file: Path,
    rel_file: str,
    line_no: int,
    line_text: str,
) -> list[AuditIssue]:
    """Verify all relative Markdown links on a single line exist on disk."""
    issues: list[AuditIssue] = []
    scrubbed_line = INLINE_CODE_PATTERN.sub("", line_text)
    for match in MARKDOWN_LINK_PATTERN.finditer(scrubbed_line):
        raw_target = match.group(1).strip()
        if is_external_or_anchor_target(raw_target) or raw_target.startswith("file://"):
            continue

        rel_target = strip_fragment_and_title(raw_target)
        if not rel_target:
            continue

        resolved = (md_file.parent / rel_target).resolve()
        if not resolved.exists():
            issues.append(
                AuditIssue(
                    category="broken_link",
                    file=rel_file,
                    line=line_no,
                    detail=f"Broken relative link '{raw_target}' (resolved target missing).",
                )
            )
    return issues


def scan_markdown_file(md_file: Path, base_dir: Path) -> list[AuditIssue]:
    """Scan a single Markdown file outside fenced code blocks for link issues."""
    rel_file = str(md_file.relative_to(base_dir))
    content = md_file.read_text(encoding="utf-8")
    issues: list[AuditIssue] = []
    in_code_fence = False

    for line_no, line_text in enumerate(content.splitlines(), start=1):
        stripped = line_text.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_code_fence = not in_code_fence
            continue
        if in_code_fence:
            continue

        issues.extend(check_line_portability(rel_file, line_no, line_text))
        issues.extend(check_line_links(md_file, rel_file, line_no, line_text))

    return issues


def collect_markdown_files(target_path: Path) -> list[Path]:
    """Return sorted Markdown files for a file or directory target."""
    if target_path.is_file():
        return [target_path] if target_path.suffix.lower() == ".md" else []
    return sorted(
        path
        for path in target_path.rglob("*.md")
        if ".git" not in path.parts
    )


def audit_target(target_path: Path, repo_root: Path) -> tuple[int, list[AuditIssue]]:
    """Run dossier completeness and Markdown link checks on target_path."""
    md_files = collect_markdown_files(target_path)
    issues: list[AuditIssue] = []

    if target_path.is_dir() and not md_files:
        rel_dir = str(target_path.relative_to(repo_root))
        issues.append(
            AuditIssue(
                category="empty_dossier",
                file=rel_dir,
                line=0,
                detail=(
                    f"No Markdown deliverable ({' or '.join(DELIVERABLE_DOC_NAMES)}) "
                    "found in target directory."
                ),
            )
        )
        return 0, issues

    for md_file in md_files:
        issues.extend(scan_markdown_file(md_file, repo_root))

    return len(md_files), issues


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Check Markdown links and path portability in a submission dossier."
    )
    parser.add_argument(
        "target",
        help="Path to a submission dossier directory or Markdown file to audit.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint returning 0 on clean audit or 1 when issues exist."""
    args = parse_args(argv if argv is not None else sys.argv[1:])
    repo_root = Path(__file__).resolve().parents[3]
    target_path = Path(args.target).resolve()

    if not target_path.exists():
        print(
            json.dumps(
                {"status": "error", "message": f"Target path does not exist: {args.target}"},
                indent=2,
            ),
            file=sys.stderr,
        )
        return 2

    base_root = repo_root if target_path.is_relative_to(repo_root) else target_path.parent
    scanned_count, issues = audit_target(target_path, base_root)

    report = {
        "status": "pass" if not issues else "fail",
        "scanned_markdown_files": scanned_count,
        "issue_count": len(issues),
        "issues": [asdict(issue) for issue in issues],
    }
    print(json.dumps(report, indent=2))
    return 0 if not issues else 1


if __name__ == "__main__":
    raise SystemExit(main())
