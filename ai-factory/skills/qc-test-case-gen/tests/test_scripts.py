"""Unit tests for qc-test-case-gen deterministic runtime scripts."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
VALIDATE_SCRIPT = SCRIPTS_DIR / "validate_test_cases.py"
EXPORT_SCRIPT = SCRIPTS_DIR / "export_test_cases.py"


def make_sample_stories() -> dict[str, Any]:
    return {
        "project": "meeting-room-booking",
        "stories": [
            {
                "story_id": "US-001",
                "title": "Book a room",
                "acceptance_criteria": [
                    {"ac_id": "AC-001-1", "gherkin": "Given free room, Then confirmed."},
                    {"ac_id": "AC-001-2", "gherkin": "Given invalid duration, Then HTTP 400."},
                ],
            }
        ],
    }


def make_valid_cases() -> dict[str, Any]:
    return {
        "project": "meeting-room-booking",
        "source_stories": "sample-stories.json",
        "test_cases": [
            {
                "tc_id": "TC-001",
                "story_id": "US-001",
                "ac_ref": "AC-001-1",
                "title": "Book free room happy path",
                "type": "positive",
                "preconditions": ["Room R-101 is free"],
                "steps": ["Submit booking from 09:00 to 10:00"],
                "expected_result": "Booking status is CONFIRMED",
                "priority": "P0",
            },
            {
                "tc_id": "TC-002",
                "story_id": "US-001",
                "ac_ref": "AC-001-2",
                "title": "Reject booking under minimum duration",
                "type": "negative",
                "preconditions": ["Room R-101 is free"],
                "steps": ["Submit booking of 10 minutes"],
                "expected_result": "HTTP 400 validation error",
                "priority": "P1",
            },
            {
                "tc_id": "TC-003",
                "story_id": "US-001",
                "ac_ref": "AC-001-2",
                "title": "Accept booking at exact 15 minute minimum",
                "type": "boundary",
                "preconditions": ["Room R-101 is free"],
                "steps": ["Submit booking of 15 minutes"],
                "expected_result": "Booking status is CONFIRMED",
                "priority": "P1",
            },
        ],
    }


def write_json(path: Path, data: Any) -> Path:
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path


def run_cli(script: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class ValidateTestCasesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_valid_suite_passes(self) -> None:
        stories = write_json(self.tmp_path / "stories.json", make_sample_stories())
        cases = write_json(self.tmp_path / "cases.json", make_valid_cases())

        proc = run_cli(VALIDATE_SCRIPT, ["--stories", str(stories), "--cases", str(cases)])
        payload = json.loads(proc.stdout)

        self.assertEqual(proc.returncode, 0)
        self.assertTrue(payload["valid"])
        self.assertEqual(payload["errors"], [])
        self.assertEqual(payload["summary"]["covered_acs"], 2)
        self.assertEqual(payload["summary"]["total_acs"], 2)

    def test_story_without_ac_is_skipped_by_completeness_gate(self) -> None:
        stories_data = make_sample_stories()
        stories_data["stories"].append(
            {"story_id": "US-002", "title": "Draft story", "acceptance_criteria": []}
        )
        cases_data = make_valid_cases()
        cases_data["blocked_stories"] = [
            {"story_id": "US-002", "reason": "No testable acceptance criteria provided."}
        ]
        stories = write_json(self.tmp_path / "stories.json", stories_data)
        cases = write_json(self.tmp_path / "cases.json", cases_data)

        proc = run_cli(VALIDATE_SCRIPT, ["--stories", str(stories), "--cases", str(cases)])
        payload = json.loads(proc.stdout)

        self.assertEqual(proc.returncode, 0)
        self.assertTrue(payload["valid"])
        self.assertEqual(payload["summary"]["valid_stories"], 1)

    def test_missing_ac_and_type_coverage_fail(self) -> None:
        cases_data = make_valid_cases()
        # Keep only the single positive test case on AC-001-1.
        cases_data["test_cases"] = [cases_data["test_cases"][0]]
        stories = write_json(self.tmp_path / "stories.json", make_sample_stories())
        cases = write_json(self.tmp_path / "cases.json", cases_data)

        proc = run_cli(VALIDATE_SCRIPT, ["--stories", str(stories), "--cases", str(cases)])
        payload = json.loads(proc.stdout)
        checks = {err["check"] for err in payload["errors"]}

        self.assertEqual(proc.returncode, 1)
        self.assertFalse(payload["valid"])
        self.assertIn("ac_coverage", checks)
        self.assertIn("type_coverage", checks)

    def test_duplicate_tc_id_and_extra_field_fail(self) -> None:
        cases_data = make_valid_cases()
        cases_data["test_cases"][1]["tc_id"] = "TC-001"
        cases_data["test_cases"][0]["undocumented_field"] = "oops"
        stories = write_json(self.tmp_path / "stories.json", make_sample_stories())
        cases = write_json(self.tmp_path / "cases.json", cases_data)

        proc = run_cli(VALIDATE_SCRIPT, ["--stories", str(stories), "--cases", str(cases)])
        payload = json.loads(proc.stdout)
        checks = {err["check"] for err in payload["errors"]}

        self.assertEqual(proc.returncode, 1)
        self.assertIn("unique_id", checks)
        self.assertIn("schema", checks)

    def test_unknown_story_and_mismatched_ac_fail_traceability(self) -> None:
        cases_data = make_valid_cases()
        cases_data["test_cases"][0]["story_id"] = "US-999"
        cases_data["test_cases"][1]["ac_ref"] = "AC-001-9"
        stories = write_json(self.tmp_path / "stories.json", make_sample_stories())
        cases = write_json(self.tmp_path / "cases.json", cases_data)

        proc = run_cli(VALIDATE_SCRIPT, ["--stories", str(stories), "--cases", str(cases)])
        payload = json.loads(proc.stdout)
        trace_errors = [e for e in payload["errors"] if e["check"] == "traceability"]

        self.assertEqual(proc.returncode, 1)
        self.assertGreaterEqual(len(trace_errors), 2)

    def test_invalid_json_fails_cleanly(self) -> None:
        stories = write_json(self.tmp_path / "stories.json", make_sample_stories())
        broken_cases = self.tmp_path / "broken.json"
        broken_cases.write_text("{not valid json", encoding="utf-8")

        proc = run_cli(VALIDATE_SCRIPT, ["--stories", str(stories), "--cases", str(broken_cases)])
        payload = json.loads(proc.stdout)

        self.assertEqual(proc.returncode, 1)
        self.assertFalse(payload["valid"])
        self.assertEqual(payload["errors"][0]["check"], "input")

    def test_all_blocked_stories_with_vague_ac_passes(self) -> None:
        stories_data = {
            "project": "meeting-room-booking",
            "stories": [
                {"story_id": "US-005", "title": "Reminders", "acceptance_criteria": []},
                {
                    "story_id": "US-006",
                    "title": "Fast search",
                    "acceptance_criteria": [
                        {"ac_id": "AC-006-1", "gherkin": "Then it should feel fast enough."}
                    ],
                },
            ],
        }
        cases_data = {
            "project": "meeting-room-booking",
            "source_stories": "stories-ambiguous.json",
            "test_cases": [],
            "blocked_stories": [
                {"story_id": "US-005", "reason": "No acceptance criteria provided."},
                {"story_id": "US-006", "reason": "AC-006-1 is subjective and untestable."},
            ],
        }
        stories = write_json(self.tmp_path / "stories.json", stories_data)
        cases = write_json(self.tmp_path / "cases.json", cases_data)

        proc = run_cli(VALIDATE_SCRIPT, ["--stories", str(stories), "--cases", str(cases)])
        payload = json.loads(proc.stdout)

        self.assertEqual(proc.returncode, 0)
        self.assertTrue(payload["valid"])
        self.assertEqual(payload["errors"], [])
        self.assertEqual(payload["summary"]["blocked_stories"], 2)
        self.assertEqual(payload["summary"]["valid_stories"], 0)

    def test_empty_test_cases_without_blocked_stories_fails(self) -> None:
        stories = write_json(self.tmp_path / "stories.json", make_sample_stories())
        cases_data = {
            "project": "meeting-room-booking",
            "source_stories": "sample-stories.json",
            "test_cases": [],
        }
        cases = write_json(self.tmp_path / "cases.json", cases_data)

        proc = run_cli(VALIDATE_SCRIPT, ["--stories", str(stories), "--cases", str(cases)])
        payload = json.loads(proc.stdout)
        checks = {err["check"] for err in payload["errors"]}

        self.assertEqual(proc.returncode, 1)
        self.assertFalse(payload["valid"])
        self.assertIn("schema", checks)

    def test_blocked_story_unknown_or_conflicting_with_test_cases_fails(self) -> None:
        stories = write_json(self.tmp_path / "stories.json", make_sample_stories())
        cases_data = make_valid_cases()
        cases_data["blocked_stories"] = [
            {"story_id": "US-001", "reason": "Conflicting with generated test cases."},
            {"story_id": "US-999", "reason": "Unknown story."},
        ]
        cases = write_json(self.tmp_path / "cases.json", cases_data)

        proc = run_cli(VALIDATE_SCRIPT, ["--stories", str(stories), "--cases", str(cases)])
        payload = json.loads(proc.stdout)
        trace_errors = [e for e in payload["errors"] if e["check"] == "traceability"]

        self.assertEqual(proc.returncode, 1)
        self.assertGreaterEqual(len(trace_errors), 2)


class ExportTestCasesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp.name)
        self.allowed_root = self.tmp_path / "exports"
        self.allowed_root.mkdir()
        self.stories = write_json(self.tmp_path / "stories.json", make_sample_stories())
        self.cases = write_json(self.tmp_path / "cases.json", make_valid_cases())

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_export_json_and_csv_succeed(self) -> None:
        out_dir = self.allowed_root / "run-1"

        json_proc = run_cli(
            EXPORT_SCRIPT,
            [
                "--cases",
                str(self.cases),
                "--stories",
                str(self.stories),
                "--format",
                "json",
                "--out-dir",
                str(out_dir),
                "--allowed-root",
                str(self.allowed_root),
            ],
        )
        self.assertEqual(json_proc.returncode, 0)
        json_file = Path(json.loads(json_proc.stdout)["path"])
        self.assertTrue(json_file.exists())

        csv_proc = run_cli(
            EXPORT_SCRIPT,
            [
                "--cases",
                str(self.cases),
                "--stories",
                str(self.stories),
                "--format",
                "csv",
                "--out-dir",
                str(out_dir),
                "--allowed-root",
                str(self.allowed_root),
            ],
        )
        self.assertEqual(csv_proc.returncode, 0)
        csv_file = Path(json.loads(csv_proc.stdout)["path"])
        with csv_file.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["tc_id"], "TC-001")

    def test_unsupported_format_is_rejected(self) -> None:
        proc = run_cli(
            EXPORT_SCRIPT,
            [
                "--cases",
                str(self.cases),
                "--format",
                "xml",
                "--out-dir",
                str(self.allowed_root),
                "--allowed-root",
                str(self.allowed_root),
            ],
        )
        payload = json.loads(proc.stdout)

        self.assertEqual(proc.returncode, 1)
        self.assertFalse(payload["exported"])
        self.assertIn("Unsupported format", payload["error"])

    def test_path_traversal_is_blocked(self) -> None:
        traversal_dir = self.allowed_root / ".." / "outside"
        proc = run_cli(
            EXPORT_SCRIPT,
            [
                "--cases",
                str(self.cases),
                "--format",
                "json",
                "--out-dir",
                str(traversal_dir),
                "--allowed-root",
                str(self.allowed_root),
            ],
        )
        payload = json.loads(proc.stdout)

        self.assertEqual(proc.returncode, 1)
        self.assertFalse(payload["exported"])
        self.assertIn("outside allowed export root", payload["error"])
        self.assertFalse((self.tmp_path / "outside").exists())

    def test_overwrite_requires_explicit_flag(self) -> None:
        out_dir = self.allowed_root / "run-overwrite"
        base_args = [
            "--cases",
            str(self.cases),
            "--format",
            "json",
            "--out-dir",
            str(out_dir),
            "--allowed-root",
            str(self.allowed_root),
        ]

        first = run_cli(EXPORT_SCRIPT, base_args)
        self.assertEqual(first.returncode, 0)

        second = run_cli(EXPORT_SCRIPT, base_args)
        self.assertEqual(second.returncode, 1)
        self.assertIn("Refusing to overwrite", json.loads(second.stdout)["error"])

        third = run_cli(EXPORT_SCRIPT, [*base_args, "--overwrite"])
        self.assertEqual(third.returncode, 0)

    def test_invalid_cases_abort_before_writing_file(self) -> None:
        bad_cases = write_json(self.tmp_path / "bad.json", {"project": "x", "test_cases": []})
        out_dir = self.allowed_root / "should-not-exist"
        proc = run_cli(
            EXPORT_SCRIPT,
            [
                "--cases",
                str(bad_cases),
                "--format",
                "json",
                "--out-dir",
                str(out_dir),
                "--allowed-root",
                str(self.allowed_root),
            ],
        )

        self.assertEqual(proc.returncode, 1)
        self.assertIn("Validation failed", json.loads(proc.stdout)["error"])
        self.assertFalse(out_dir.exists())

    def test_export_csv_neutralizes_formula_injection(self) -> None:
        cases_data = make_valid_cases()
        cases_data["test_cases"][0]["title"] = "=CMD|' /C calc'!A0"
        cases_data["test_cases"][0]["expected_result"] = "+1+1"
        cases_data["test_cases"][1]["steps"] = ["-2+3", "@SUM(A1:A2)"]
        cases_path = write_json(self.tmp_path / "formula-cases.json", cases_data)
        out_dir = self.allowed_root / "run-csv-safe"

        proc = run_cli(
            EXPORT_SCRIPT,
            [
                "--cases",
                str(cases_path),
                "--stories",
                str(self.stories),
                "--format",
                "csv",
                "--out-dir",
                str(out_dir),
                "--allowed-root",
                str(self.allowed_root),
            ],
        )
        self.assertEqual(proc.returncode, 0)
        csv_file = Path(json.loads(proc.stdout)["path"])
        with csv_file.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))

        self.assertEqual(rows[0]["title"], "'=CMD|' /C calc'!A0")
        self.assertEqual(rows[0]["expected_result"], "'+1+1")
        self.assertEqual(rows[1]["steps"], "'-2+3 | @SUM(A1:A2)")


if __name__ == "__main__":
    unittest.main()
