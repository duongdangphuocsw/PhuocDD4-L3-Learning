#!/usr/bin/env python3
"""Safely export validated QC test cases to JSON or CSV inside an allow-listed directory."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

# Ensure sibling runtime script imports work when invoked directly from any working directory.
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from validate_test_cases import load_json_file, validate_suite  # noqa: E402

SUPPORTED_FORMATS = frozenset({"json", "csv"})
DEFAULT_ALLOWED_ROOT = Path("ai-factory/exports")
CSV_COLUMNS = (
    "tc_id",
    "story_id",
    "ac_ref",
    "title",
    "type",
    "priority",
    "preconditions",
    "steps",
    "expected_result",
)
SLUG_SANITIZE_PATTERN = re.compile(r"[^a-zA-Z0-9_-]+")
CSV_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def sanitize_csv_cell(value: str) -> str:
    """Neutralize spreadsheet formula injection by prefixing dangerous leading characters."""
    if value and value[0] in CSV_FORMULA_PREFIXES:
        return f"'{value}"
    return value


class ExportError(Exception):
    """Raised when an export fails validation, format, path, or overwrite guardrails."""


def resolve_safe_output_dir(out_dir: Path, allowed_root: Path) -> Path:
    """Resolve out_dir and reject any path outside allowed_root (blocks traversal/symlink escape)."""
    resolved_root = allowed_root.resolve()
    resolved_out = out_dir.resolve()
    if not resolved_out.is_relative_to(resolved_root):
        raise ExportError(
            f"Output directory '{out_dir}' resolves to '{resolved_out}', "
            f"which is outside allowed export root '{resolved_root}'."
        )
    return resolved_out


def build_output_filename(project_name: str, output_format: str) -> str:
    """Build a safe export filename from the validated project name."""
    slug = SLUG_SANITIZE_PATTERN.sub("-", project_name.strip()).strip("-_").lower()
    if not slug:
        slug = "test-cases"
    return f"{slug}-test-cases.{output_format}"


def _write_json(target_path: Path, cases_data: dict[str, Any]) -> None:
    target_path.write_text(
        json.dumps(cases_data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def _write_csv(target_path: Path, test_cases: list[dict[str, Any]]) -> None:
    with target_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for case in test_cases:
            writer.writerow(
                {
                    "tc_id": sanitize_csv_cell(case["tc_id"]),
                    "story_id": sanitize_csv_cell(case["story_id"]),
                    "ac_ref": sanitize_csv_cell(case["ac_ref"]),
                    "title": sanitize_csv_cell(case.get("title", "")),
                    "type": sanitize_csv_cell(case["type"]),
                    "priority": sanitize_csv_cell(case["priority"]),
                    "preconditions": sanitize_csv_cell(" | ".join(case["preconditions"])),
                    "steps": sanitize_csv_cell(" | ".join(case["steps"])),
                    "expected_result": sanitize_csv_cell(case["expected_result"]),
                }
            )


def export_cases(
    cases_path: Path,
    output_format: str,
    out_dir: Path,
    *,
    stories_path: Path | None = None,
    allowed_root: Path = DEFAULT_ALLOWED_ROOT,
    overwrite: bool = False,
) -> Path:
    """Validate and export test cases to a safe path inside allowed_root."""
    fmt = output_format.strip().lower()
    if fmt not in SUPPORTED_FORMATS:
        raise ExportError(
            f"Unsupported format '{output_format}'. Allowed formats: {sorted(SUPPORTED_FORMATS)}."
        )

    safe_out_dir = resolve_safe_output_dir(out_dir, allowed_root)

    try:
        cases_data = load_json_file(cases_path)
        stories_data = load_json_file(stories_path) if stories_path is not None else None
    except ValueError as exc:
        raise ExportError(str(exc)) from exc

    validation = validate_suite(cases_data, stories_data)
    if not validation["valid"]:
        raise ExportError(
            f"Validation failed with {len(validation['errors'])} error(s): "
            f"{json.dumps(validation['errors'])}"
        )

    target_path = safe_out_dir / build_output_filename(cases_data["project"], fmt)
    if target_path.exists() and not overwrite:
        raise ExportError(
            f"Refusing to overwrite existing file '{target_path}'. Pass --overwrite to replace it."
        )

    safe_out_dir.mkdir(parents=True, exist_ok=True)
    if fmt == "json":
        _write_json(target_path, cases_data)
    else:
        _write_csv(target_path, cases_data["test_cases"])
    return target_path


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Validate and export QC test cases to JSON or CSV safely."
    )
    parser.add_argument(
        "--cases",
        type=Path,
        required=True,
        help="Path to generated test cases JSON file.",
    )
    parser.add_argument(
        "--stories",
        type=Path,
        default=None,
        help="Optional path to input User Stories JSON file for full AC coverage checks.",
    )
    parser.add_argument(
        "--format",
        dest="output_format",
        required=True,
        help="Export format: json or csv.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        required=True,
        help="Output directory (must reside inside allowed export root).",
    )
    parser.add_argument(
        "--allowed-root",
        type=Path,
        default=DEFAULT_ALLOWED_ROOT,
        help=f"Allowed base directory for exports (default: {DEFAULT_ALLOWED_ROOT}).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow overwriting an existing output file.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """CLI entry point. Exits 0 on success, 1 on any guardrail failure."""
    args = parse_args(argv)
    try:
        output_path = export_cases(
            cases_path=args.cases,
            output_format=args.output_format,
            out_dir=args.out_dir,
            stories_path=args.stories,
            allowed_root=args.allowed_root,
            overwrite=args.overwrite,
        )
    except ExportError as exc:
        print(json.dumps({"exported": False, "error": str(exc)}, indent=2))
        return 1

    print(json.dumps({"exported": True, "path": str(output_path)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
