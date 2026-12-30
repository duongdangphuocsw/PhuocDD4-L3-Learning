#!/usr/bin/env python3
"""Validate generated QA test cases against schema and story AC traceability."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

TOP_LEVEL_REQUIRED_FIELDS = frozenset({"project", "source_stories", "test_cases"})
TOP_LEVEL_ALLOWED_FIELDS = TOP_LEVEL_REQUIRED_FIELDS | frozenset(
    {"blocked_stories", "unresolved_errors"}
)
TC_REQUIRED_FIELDS = frozenset(
    {
        "tc_id",
        "story_id",
        "ac_ref",
        "type",
        "preconditions",
        "steps",
        "expected_result",
        "priority",
    }
)
TC_ALLOWED_FIELDS = TC_REQUIRED_FIELDS | frozenset({"title"})
BLOCKED_REQUIRED_FIELDS = frozenset({"story_id", "reason"})
VALID_TYPES = frozenset({"positive", "negative", "boundary"})
VALID_PRIORITIES = frozenset({"P0", "P1", "P2"})

TC_ID_PATTERN = re.compile(r"^TC-[0-9]{3,}$")
STORY_ID_PATTERN = re.compile(r"^US-[0-9]{3,}$")
AC_ID_PATTERN = re.compile(r"^AC-[0-9]{3,}-[0-9]+$")


def make_error(
    check: str,
    message: str,
    *,
    field: str | None = None,
    tc_id: str | None = None,
    story_id: str | None = None,
    ac_id: str | None = None,
) -> dict[str, str]:
    """Build a structured, actionable validation error entry."""
    error: dict[str, str] = {"check": check, "message": message}
    if field is not None:
        error["field"] = field
    if tc_id is not None:
        error["tc_id"] = tc_id
    if story_id is not None:
        error["story_id"] = story_id
    if ac_id is not None:
        error["ac_id"] = ac_id
    return error


def load_json_file(path: Path) -> Any:
    """Read and parse a UTF-8 JSON file, raising ValueError on failure."""
    if not path.exists():
        raise ValueError(f"File not found: {path}")
    if not path.is_file():
        raise ValueError(f"Path is not a file: {path}")
    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"Cannot read UTF-8 file {path}: {exc}") from exc
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON in {path} at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc


def _is_non_empty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_non_empty_str_list(value: Any) -> bool:
    return (
        isinstance(value, list)
        and len(value) > 0
        and all(_is_non_empty_str(item) for item in value)
    )


def _validate_test_case(item: Any, index: int) -> list[dict[str, str]]:
    errors: list[dict[str, str]] = []
    location = f"test_cases[{index}]"
    if not isinstance(item, dict):
        return [make_error("schema", f"{location} must be a JSON object.", field=location)]

    tc_id_raw = item.get("tc_id")
    tc_id = tc_id_raw if isinstance(tc_id_raw, str) else None

    for missing in sorted(TC_REQUIRED_FIELDS - item.keys()):
        errors.append(
            make_error(
                "schema",
                f"Missing required field '{missing}' in {location}.",
                field=f"{location}.{missing}",
                tc_id=tc_id,
            )
        )
    for extra in sorted(item.keys() - TC_ALLOWED_FIELDS):
        errors.append(
            make_error(
                "schema",
                f"Unexpected field '{extra}' in {location}.",
                field=f"{location}.{extra}",
                tc_id=tc_id,
            )
        )

    pattern_checks = (
        ("tc_id", TC_ID_PATTERN, "TC-001"),
        ("story_id", STORY_ID_PATTERN, "US-001"),
        ("ac_ref", AC_ID_PATTERN, "AC-001-1"),
    )
    for field_name, pattern, example in pattern_checks:
        value = item.get(field_name)
        if field_name in item and (not isinstance(value, str) or not pattern.match(value)):
            errors.append(
                make_error(
                    "schema",
                    f"Field '{field_name}' must match pattern '{pattern.pattern}' (e.g., {example}).",
                    field=f"{location}.{field_name}",
                    tc_id=tc_id,
                )
            )

    if "title" in item and not _is_non_empty_str(item["title"]):
        errors.append(
            make_error(
                "schema",
                "Optional field 'title' must be a non-empty string.",
                field=f"{location}.title",
                tc_id=tc_id,
            )
        )
    if "type" in item and item["type"] not in VALID_TYPES:
        errors.append(
            make_error(
                "schema",
                f"Field 'type' must be one of {sorted(VALID_TYPES)}.",
                field=f"{location}.type",
                tc_id=tc_id,
            )
        )
    if "priority" in item and item["priority"] not in VALID_PRIORITIES:
        errors.append(
            make_error(
                "schema",
                f"Field 'priority' must be one of {sorted(VALID_PRIORITIES)}.",
                field=f"{location}.priority",
                tc_id=tc_id,
            )
        )
    for list_field in ("preconditions", "steps"):
        if list_field in item and not _is_non_empty_str_list(item[list_field]):
            errors.append(
                make_error(
                    "schema",
                    f"Field '{list_field}' must be a non-empty array of non-empty strings.",
                    field=f"{location}.{list_field}",
                    tc_id=tc_id,
                )
            )
    if "expected_result" in item and not _is_non_empty_str(item["expected_result"]):
        errors.append(
            make_error(
                "schema",
                "Field 'expected_result' must be a non-empty string.",
                field=f"{location}.expected_result",
                tc_id=tc_id,
            )
        )

    return errors


def _validate_optional_sections(cases_data: dict[str, Any]) -> list[dict[str, str]]:
    errors: list[dict[str, str]] = []
    if "blocked_stories" in cases_data:
        blocked = cases_data["blocked_stories"]
        if not isinstance(blocked, list):
            errors.append(
                make_error(
                    "schema",
                    "Field 'blocked_stories' must be an array.",
                    field="blocked_stories",
                )
            )
        else:
            for idx, entry in enumerate(blocked):
                if not isinstance(entry, dict):
                    errors.append(
                        make_error(
                            "schema",
                            f"blocked_stories[{idx}] must be an object.",
                            field=f"blocked_stories[{idx}]",
                        )
                    )
                    continue
                for missing in sorted(BLOCKED_REQUIRED_FIELDS - entry.keys()):
                    errors.append(
                        make_error(
                            "schema",
                            f"Missing required field '{missing}' in blocked_stories[{idx}].",
                            field=f"blocked_stories[{idx}].{missing}",
                        )
                    )
                for extra in sorted(entry.keys() - BLOCKED_REQUIRED_FIELDS):
                    errors.append(
                        make_error(
                            "schema",
                            f"Unexpected field '{extra}' in blocked_stories[{idx}].",
                            field=f"blocked_stories[{idx}].{extra}",
                        )
                    )
                for key in BLOCKED_REQUIRED_FIELDS:
                    if key in entry and not _is_non_empty_str(entry[key]):
                        errors.append(
                            make_error(
                                "schema",
                                f"Field '{key}' in blocked_stories[{idx}] must be a non-empty string.",
                                field=f"blocked_stories[{idx}].{key}",
                            )
                        )

    if "unresolved_errors" in cases_data:
        unresolved = cases_data["unresolved_errors"]
        if not isinstance(unresolved, list) or not all(
            _is_non_empty_str(entry) for entry in unresolved
        ):
            errors.append(
                make_error(
                    "schema",
                    "Field 'unresolved_errors' must be an array of non-empty strings.",
                    field="unresolved_errors",
                )
            )
    return errors


def validate_schema(cases_data: Any) -> list[dict[str, str]]:
    """Validate test case suite JSON against references/test-case-schema.json."""
    if not isinstance(cases_data, dict):
        return [make_error("schema", "Root value must be a JSON object.")]

    errors: list[dict[str, str]] = []
    for missing in sorted(TOP_LEVEL_REQUIRED_FIELDS - cases_data.keys()):
        errors.append(
            make_error("schema", f"Missing required top-level field '{missing}'.", field=missing)
        )
    for extra in sorted(cases_data.keys() - TOP_LEVEL_ALLOWED_FIELDS):
        errors.append(
            make_error("schema", f"Unexpected top-level field '{extra}'.", field=extra)
        )

    for str_field in ("project", "source_stories"):
        if str_field in cases_data and not _is_non_empty_str(cases_data[str_field]):
            errors.append(
                make_error(
                    "schema",
                    f"Top-level field '{str_field}' must be a non-empty string.",
                    field=str_field,
                )
            )

    test_cases = cases_data.get("test_cases")
    blocked_stories = cases_data.get("blocked_stories")
    has_blocked = isinstance(blocked_stories, list) and len(blocked_stories) > 0
    if "test_cases" in cases_data:
        if not isinstance(test_cases, list):
            errors.append(
                make_error(
                    "schema",
                    "Field 'test_cases' must be an array.",
                    field="test_cases",
                )
            )
        elif len(test_cases) == 0 and not has_blocked:
            errors.append(
                make_error(
                    "schema",
                    "Field 'test_cases' must be a non-empty array unless 'blocked_stories' is non-empty.",
                    field="test_cases",
                )
            )
        else:
            for idx, item in enumerate(test_cases):
                errors.extend(_validate_test_case(item, idx))

    errors.extend(_validate_optional_sections(cases_data))
    return errors


def _extract_all_story_ids(stories_data: Any) -> set[str]:
    if not isinstance(stories_data, dict) or not isinstance(stories_data.get("stories"), list):
        return set()
    return {
        story["story_id"]
        for story in stories_data["stories"]
        if isinstance(story, dict) and _is_non_empty_str(story.get("story_id"))
    }


def _validate_blocked_stories_traceability(
    cases_data: dict[str, Any],
    all_story_ids: set[str],
) -> tuple[set[str], list[dict[str, str]]]:
    blocked = cases_data.get("blocked_stories")
    if not isinstance(blocked, list):
        return set(), []

    errors: list[dict[str, str]] = []
    blocked_ids: set[str] = set()
    for idx, entry in enumerate(blocked):
        if not isinstance(entry, dict) or not _is_non_empty_str(entry.get("story_id")):
            continue
        story_id = entry["story_id"]
        if story_id not in all_story_ids:
            errors.append(
                make_error(
                    "traceability",
                    f"blocked_stories[{idx}].story_id '{story_id}' does not match any story in input stories.",
                    field=f"blocked_stories[{idx}].story_id",
                    story_id=story_id,
                )
            )
            continue
        blocked_ids.add(story_id)

    test_cases = cases_data.get("test_cases")
    if isinstance(test_cases, list):
        for idx, item in enumerate(test_cases):
            if not isinstance(item, dict):
                continue
            story_id = item.get("story_id")
            if isinstance(story_id, str) and story_id in blocked_ids:
                tc_id = item.get("tc_id") if isinstance(item.get("tc_id"), str) else None
                errors.append(
                    make_error(
                        "traceability",
                        f"story_id '{story_id}' cannot appear in both 'test_cases' and 'blocked_stories'.",
                        field=f"test_cases[{idx}].story_id",
                        tc_id=tc_id,
                        story_id=story_id,
                    )
                )
    return blocked_ids, errors


def extract_story_index(
    stories_data: Any,
) -> tuple[dict[str, set[str]], list[dict[str, str]]]:
    """Extract valid story_id -> {ac_id, ...} mappings from a stories JSON object."""
    if not isinstance(stories_data, dict) or not isinstance(stories_data.get("stories"), list):
        return {}, [make_error("stories_input", "Stories JSON must contain a 'stories' array.")]

    valid_story_acs: dict[str, set[str]] = {}
    errors: list[dict[str, str]] = []
    for idx, story in enumerate(stories_data["stories"]):
        if not isinstance(story, dict) or not _is_non_empty_str(story.get("story_id")):
            errors.append(
                make_error(
                    "stories_input",
                    f"stories[{idx}] must be an object with a non-empty 'story_id'.",
                    field=f"stories[{idx}].story_id",
                )
            )
            continue
        story_id = story["story_id"]
        ac_list = story.get("acceptance_criteria")
        if not isinstance(ac_list, list) or len(ac_list) == 0:
            # Stories without testable ACs are handled by the completeness gate (blocked_stories).
            continue
        ac_ids: set[str] = set()
        for ac_idx, ac in enumerate(ac_list):
            if isinstance(ac, dict) and _is_non_empty_str(ac.get("ac_id")):
                ac_ids.add(ac["ac_id"])
            else:
                errors.append(
                    make_error(
                        "stories_input",
                        f"Missing 'ac_id' in stories[{idx}].acceptance_criteria[{ac_idx}].",
                        story_id=story_id,
                    )
                )
        if ac_ids:
            valid_story_acs[story_id] = ac_ids
    return valid_story_acs, errors


def _validate_unique_ids(test_cases: list[Any]) -> list[dict[str, str]]:
    errors: list[dict[str, str]] = []
    seen: dict[str, int] = {}
    for idx, item in enumerate(test_cases):
        if not isinstance(item, dict):
            continue
        tc_id = item.get("tc_id")
        if not isinstance(tc_id, str):
            continue
        if tc_id in seen:
            errors.append(
                make_error(
                    "unique_id",
                    f"Duplicate tc_id '{tc_id}' found at index {idx} (first seen at index {seen[tc_id]}).",
                    field=f"test_cases[{idx}].tc_id",
                    tc_id=tc_id,
                )
            )
        else:
            seen[tc_id] = idx
    return errors


def validate_coverage(
    cases_data: dict[str, Any],
    valid_story_acs: dict[str, set[str]],
) -> tuple[list[dict[str, str]], dict[str, Any]]:
    """Verify unique tc_id, story/AC traceability, 100% AC coverage, and type diversity."""
    test_cases = cases_data.get("test_cases")
    if not isinstance(test_cases, list):
        return [], {}

    errors = _validate_unique_ids(test_cases)
    covered_acs: set[str] = set()
    types_by_story: dict[str, set[str]] = defaultdict(set)

    for idx, item in enumerate(test_cases):
        if not isinstance(item, dict):
            continue
        tc_id = item.get("tc_id") if isinstance(item.get("tc_id"), str) else None
        story_id = item.get("story_id")
        ac_ref = item.get("ac_ref")
        tc_type = item.get("type")

        if not isinstance(story_id, str) or story_id not in valid_story_acs:
            errors.append(
                make_error(
                    "traceability",
                    f"story_id '{story_id}' does not match any valid story in input stories.",
                    field=f"test_cases[{idx}].story_id",
                    tc_id=tc_id,
                    story_id=str(story_id) if story_id is not None else None,
                )
            )
            continue

        if isinstance(tc_type, str) and tc_type in VALID_TYPES:
            types_by_story[story_id].add(tc_type)

        if not isinstance(ac_ref, str) or ac_ref not in valid_story_acs[story_id]:
            errors.append(
                make_error(
                    "traceability",
                    f"ac_ref '{ac_ref}' does not exist under story '{story_id}'.",
                    field=f"test_cases[{idx}].ac_ref",
                    tc_id=tc_id,
                    story_id=story_id,
                    ac_id=str(ac_ref) if ac_ref is not None else None,
                )
            )
            continue

        covered_acs.add(ac_ref)

    all_expected_acs: set[str] = set()
    for story_id, ac_ids in sorted(valid_story_acs.items()):
        all_expected_acs.update(ac_ids)
        for missing_ac in sorted(ac_ids - covered_acs):
            errors.append(
                make_error(
                    "ac_coverage",
                    f"Acceptance criterion '{missing_ac}' in story '{story_id}' has 0 test cases.",
                    story_id=story_id,
                    ac_id=missing_ac,
                )
            )
        missing_types = sorted(VALID_TYPES - types_by_story[story_id])
        if missing_types:
            errors.append(
                make_error(
                    "type_coverage",
                    f"Story '{story_id}' is missing required test case type(s): {missing_types}.",
                    story_id=story_id,
                )
            )

    summary = {
        "total_test_cases": len(test_cases),
        "valid_stories": len(valid_story_acs),
        "total_acs": len(all_expected_acs),
        "covered_acs": len(covered_acs & all_expected_acs),
        "types_by_story": {
            sid: sorted(types_by_story[sid]) for sid in sorted(valid_story_acs)
        },
    }
    return errors, summary


def validate_suite(
    cases_data: Any,
    stories_data: Any | None = None,
) -> dict[str, Any]:
    """Run schema validation and optional story/AC traceability checks."""
    errors = validate_schema(cases_data)
    summary: dict[str, Any] = {}

    if isinstance(cases_data, dict) and isinstance(cases_data.get("test_cases"), list):
        summary["total_test_cases"] = len(cases_data["test_cases"])
        if stories_data is None:
            errors.extend(_validate_unique_ids(cases_data["test_cases"]))
        else:
            all_story_ids = _extract_all_story_ids(stories_data)
            valid_story_acs, story_errors = extract_story_index(stories_data)
            errors.extend(story_errors)
            blocked_ids, blocked_errors = _validate_blocked_stories_traceability(
                cases_data, all_story_ids
            )
            errors.extend(blocked_errors)
            effective_story_acs = {
                sid: acs for sid, acs in valid_story_acs.items() if sid not in blocked_ids
            }
            coverage_errors, coverage_summary = validate_coverage(
                cases_data, effective_story_acs
            )
            errors.extend(coverage_errors)
            coverage_summary["blocked_stories"] = len(blocked_ids)
            summary.update(coverage_summary)

    return {"valid": len(errors) == 0, "summary": summary, "errors": errors}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Validate QC test case JSON against schema and story AC coverage."
    )
    parser.add_argument(
        "--stories",
        type=Path,
        required=True,
        help="Path to input User Stories JSON file.",
    )
    parser.add_argument(
        "--cases",
        type=Path,
        required=True,
        help="Path to generated test cases JSON file.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """CLI entry point. Exits 0 on pass, 1 on validation failure."""
    args = parse_args(argv)
    try:
        stories_data = load_json_file(args.stories)
        cases_data = load_json_file(args.cases)
    except ValueError as exc:
        output = {
            "valid": False,
            "summary": {},
            "errors": [make_error("input", str(exc))],
        }
        print(json.dumps(output, indent=2))
        return 1

    result = validate_suite(cases_data, stories_data)
    print(json.dumps(result, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
