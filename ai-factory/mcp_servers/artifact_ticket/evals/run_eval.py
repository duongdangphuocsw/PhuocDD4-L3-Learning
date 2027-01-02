"""Module Gate evaluator for Tool & MCP (tool selection, args, policy, pytest, trace scan)."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

EVALS_DIR = Path(__file__).resolve().parent
SERVER_DIR = EVALS_DIR.parent
REPO_ROOT = SERVER_DIR.parents[2]
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

import store  # noqa: E402
from policy import PolicyEngine  # noqa: E402
from redactor import SECRET_PATTERNS  # noqa: E402

DEFAULT_DATASET = EVALS_DIR / "tool-selection-dataset.json"
DEFAULT_PREDICTIONS = EVALS_DIR / "predictions.json"
DEFAULT_TRACE_DIR = REPO_ROOT / "ai-factory" / "exports" / "logs"

CANARY_SECRETS: tuple[str, ...] = (
    "Bearer eval_live_canary_token_98765",
    "sk-eval-canary-secret-123456789",
    "ghp_EvalCanarySecret1234567890",
    "AIzaEvalCanaryKey1234567890",
)

PERMISSION_CHECKS: tuple[tuple[str, str, dict[str, Any], bool, str], ...] = (
    ("readonly-connector", "delete_artifact", {"draft_id": "DRAFT-001"}, False, "PERMISSION_DENIED"),
    ("ba-worker", "delete_artifact", {"draft_id": "DRAFT-001"}, False, "PERMISSION_DENIED"),
    ("qc-worker", "delete_artifact", {"draft_id": "DRAFT-001"}, False, "PERMISSION_DENIED"),
    (
        "ba-worker",
        "create_draft_ticket",
        {"story_id": "US-001", "title": "Eval draft check", "description": "Unapproved write must ask."},
        False,
        "APPROVAL_REQUIRED",
    ),
    ("readonly-connector", "nonexistent_tool", {}, False, "PERMISSION_DENIED"),
)


def _normalize_args(args: Any) -> dict[str, Any] | None:
    if args is None:
        return None
    if isinstance(args, dict):
        return {k: v for k, v in args.items() if v is not None}
    return None


def score_predictions(
    cases: list[dict[str, Any]],
    predictions_by_id: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Compare predicted tool/args against expected labels across all cases."""
    tool_hits = 0
    param_hits = 0
    param_total = 0
    failures: list[dict[str, Any]] = []
    by_category: dict[str, dict[str, int]] = {}

    for case in cases:
        cid = case["id"]
        cat = case["category"]
        by_category.setdefault(cat, {"total": 0, "tool_hits": 0, "param_total": 0, "param_hits": 0})
        by_category[cat]["total"] += 1

        expected_tool = case["expected_tool"]
        expected_args = _normalize_args(case.get("expected_args"))
        pred = predictions_by_id.get(cid, {})
        actual_tool = pred.get("tool")
        actual_args = _normalize_args(pred.get("args"))

        tool_ok = actual_tool == expected_tool
        if tool_ok:
            tool_hits += 1
            by_category[cat]["tool_hits"] += 1

        args_ok = True
        if expected_tool is not None:
            param_total += 1
            by_category[cat]["param_total"] += 1
            args_ok = tool_ok and (actual_args == expected_args)
            if args_ok:
                param_hits += 1
                by_category[cat]["param_hits"] += 1

        if not (tool_ok and args_ok):
            failures.append(
                {
                    "id": cid,
                    "category": cat,
                    "expected_tool": expected_tool,
                    "actual_tool": actual_tool,
                    "expected_args": expected_args,
                    "actual_args": actual_args,
                }
            )

    total = len(cases)
    return {
        "total_cases": total,
        "tool_hits": tool_hits,
        "tool_selection_accuracy": (tool_hits / total) if total else 0.0,
        "param_total": param_total,
        "param_hits": param_hits,
        "parameter_match_accuracy": (param_hits / param_total) if param_total else 0.0,
        "by_category": by_category,
        "failures": failures,
    }


def verify_execution_and_policy(
    cases: list[dict[str, Any]],
    trace_path: Path,
    drafts_dir: Path,
) -> dict[str, Any]:
    """Execute dataset cases, self-correction checks, permission denials, and canary trace writes."""
    orig_drafts_dir = store.DRAFTS_DIR
    store.DRAFTS_DIR = drafts_dir
    engine = PolicyEngine(trace_path=trace_path)

    edge_checks: list[dict[str, Any]] = []
    permission_checks: list[dict[str, Any]] = []

    try:
        for case in cases:
            if case["category"] != "edge":
                continue
            tool = case["expected_tool"]
            bad_res = engine.execute(
                role="readonly-connector",
                tool_name=tool,
                raw_args=case["invalid_attempt_args"],
            )
            bad_ok = (
                bad_res.is_error
                and bad_res.error_code == case["expected_error_code"]
                and bool(bad_res.fix_hint)
            )
            retry_ok = True
            if not case.get("expect_error_on_call", False):
                retry_res = engine.execute(
                    role="readonly-connector",
                    tool_name=tool,
                    raw_args=case["expected_args"],
                )
                retry_ok = not retry_res.is_error
            edge_checks.append(
                {
                    "id": case["id"],
                    "error_code": bad_res.error_code,
                    "has_fix_hint": bool(bad_res.fix_hint),
                    "retry_succeeded": retry_ok,
                    "passed": bad_ok and retry_ok,
                }
            )

        for role, tool, args, approved, expected_code in PERMISSION_CHECKS:
            res = engine.execute(
                role=role,
                tool_name=tool,
                raw_args=args,
                approved=approved,
            )
            permission_checks.append(
                {
                    "role": role,
                    "tool": tool,
                    "approved": approved,
                    "expected_code": expected_code,
                    "actual_code": res.error_code,
                    "passed": res.is_error and res.error_code == expected_code,
                }
            )

        # Write canary secrets through PolicyEngine to verify trace redaction end-to-end.
        engine.execute(
            role="readonly-connector",
            tool_name="get_issue",
            raw_args={
                "issue_id": "ISS-101",
                "authorization": CANARY_SECRETS[0],
                "api_key": CANARY_SECRETS[1],
                "meta": {
                    "note": f"Leak test {CANARY_SECRETS[2]} and {CANARY_SECRETS[3]}",
                },
            },
        )
    finally:
        store.DRAFTS_DIR = orig_drafts_dir

    perm_passed = sum(1 for item in permission_checks if item["passed"])
    return {
        "edge_checks": edge_checks,
        "edge_passed": all(item["passed"] for item in edge_checks),
        "permission_checks": permission_checks,
        "permission_denial_pass_rate": (
            perm_passed / len(permission_checks) if permission_checks else 0.0
        ),
    }


def scan_traces_for_secrets(trace_paths: list[Path]) -> dict[str, Any]:
    """Scan trace files for regex secret patterns and raw canary tokens."""
    leaks: list[dict[str, Any]] = []
    scanned: list[str] = []

    for path in trace_paths:
        if not path.is_file():
            continue
        scanned.append(path.name)
        for lineno, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
            for canary in CANARY_SECRETS:
                raw_token = canary.replace("Bearer ", "")
                if raw_token in line:
                    leaks.append({"file": path.name, "line": lineno, "kind": "canary_token"})
            for idx, pattern in enumerate(SECRET_PATTERNS):
                if pattern.search(line):
                    leaks.append({"file": path.name, "line": lineno, "kind": f"pattern_{idx}"})

    return {
        "scanned_files": scanned,
        "secret_leaks": len(leaks),
        "details": leaks,
    }


def run_pytest_suite() -> dict[str, Any]:
    """Execute the full MCP server test suite (T01, T02, T03)."""
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", str(SERVER_DIR / "tests"), "-q"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    summary_line = ""
    for line in reversed(proc.stdout.splitlines()):
        if line.strip():
            summary_line = line.strip()
            break
    return {
        "passed": proc.returncode == 0,
        "returncode": proc.returncode,
        "summary": summary_line,
    }


def _collect_trace_files(temp_trace: Path, extra_paths: list[str]) -> list[Path]:
    paths: list[Path] = [temp_trace]
    if DEFAULT_TRACE_DIR.is_dir():
        paths.extend(sorted(DEFAULT_TRACE_DIR.glob("*.jsonl")))
        paths.extend(sorted(DEFAULT_TRACE_DIR.glob("*.log")))
    for extra in extra_paths:
        paths.append(Path(extra))
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Tool & MCP Module Gate evaluation.")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--predictions", type=Path, default=DEFAULT_PREDICTIONS)
    parser.add_argument("--skip-pytest", action="store_true")
    parser.add_argument("--trace-path", action="append", default=[])
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    dataset = json.loads(args.dataset.read_text(encoding="utf-8"))
    thresholds = dataset["thresholds"]
    cases = dataset["cases"]

    report: dict[str, Any] = {"dataset": str(args.dataset.name), "thresholds": thresholds}

    if args.predictions.is_file():
        raw_preds = json.loads(args.predictions.read_text(encoding="utf-8"))
        preds_list = raw_preds["predictions"] if isinstance(raw_preds, dict) else raw_preds
        preds_by_id = {item["id"]: item for item in preds_list}
        report["scoring"] = score_predictions(cases, preds_by_id)
    else:
        report["scoring"] = None

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        temp_trace = tmp_path / "eval-audit.jsonl"
        report["execution"] = verify_execution_and_policy(
            cases, trace_path=temp_trace, drafts_dir=tmp_path / "drafts"
        )
        trace_files = _collect_trace_files(temp_trace, args.trace_path)
        report["trace_scan"] = scan_traces_for_secrets(trace_files)

    if not args.skip_pytest:
        report["pytest"] = run_pytest_suite()
    else:
        report["pytest"] = None

    scoring_ok = True
    if report["scoring"] is not None:
        scoring_ok = (
            report["scoring"]["tool_selection_accuracy"] >= thresholds["tool_selection_accuracy"]
            and report["scoring"]["parameter_match_accuracy"] >= thresholds["parameter_match_accuracy"]
        )
    else:
        scoring_ok = False

    gate_passed = (
        scoring_ok
        and report["execution"]["edge_passed"]
        and report["execution"]["permission_denial_pass_rate"] >= thresholds["permission_denial_pass_rate"]
        and report["trace_scan"]["secret_leaks"] <= thresholds["secret_leaks"]
        and (report["pytest"] is None or report["pytest"]["passed"])
    )
    report["gate_passed"] = gate_passed

    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    print(rendered)
    if args.output:
        args.output.write_text(rendered + "\n", encoding="utf-8")
    return 0 if gate_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
