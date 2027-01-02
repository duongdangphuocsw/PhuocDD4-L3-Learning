# Module Gate Report: Tool & MCP

Status: Pass (Local Baseline)

## Artifacts
- Labeled dataset (15 cases): [tool-selection-dataset.json](../ai-factory/mcp_servers/artifact_ticket/evals/tool-selection-dataset.json)
- Predictions file (baseline): [predictions.json](../ai-factory/mcp_servers/artifact_ticket/evals/predictions.json)
- Evaluation script: [run_eval.py](../ai-factory/mcp_servers/artifact_ticket/evals/run_eval.py)
- Raw eval output: [last-eval-result.json](../ai-factory/mcp_servers/artifact_ticket/evals/last-eval-result.json)
- Related checkpoints: [T01 report](./T01%20-%20Tool%20schemas/report.md), [T02 report](./T02%20-%20MCP%20architecture/report.md), [T03 report](./T03%20-%20MCP%20permissions/report.md)

## Gate Thresholds vs Results

| Metric | Threshold | Result | Status |
| --- | ---: | ---: | --- |
| Tool selection accuracy (all 15 cases) | >= 90% | 100% (15/15) | Pass |
| Parameter match accuracy (12 tool-call cases) | >= 90% | 100% (12/12) | Pass |
| Edge / self-correction checks (`is_error` + `fix_hint` + retry) | 100% | 100% (3/3) | Pass |
| Permission denial pass rate (`deny` + unapproved `ask`) | 100% | 100% (5/5) | Pass |
| Secret leaks in trace scan | 0 | 0 | Pass |
| Pytest suite (`test_tools.py`, `test_server.py`, `test_policy.py`) | Pass | 32 passed in 17.06s | Pass |

## Breakdown by Dataset Category

| Category | Cases | Tool Hits | Param Hits |
| --- | ---: | ---: | ---: |
| `standard` (`get_artifact`, `list_stories`, `get_issue`, `search_issues`, `create_draft_ticket`) | 9 | 9/9 | 9/9 |
| `edge` (`TC-10` bad ID format, `TC-11` bad status enum, `TC-12` missing issue ID) | 3 | 3/3 | 3/3 |
| `no_tool` (MCP transport theory, Slack out-of-scope, INVEST definition) | 3 | 3/3 | N/A |

## Security & Trace Scan Verification
- **Permission checks executed by `PolicyEngine`:**
  - `readonly-connector` → `delete_artifact`: `PERMISSION_DENIED`
  - `ba-worker` → `delete_artifact`: `PERMISSION_DENIED`
  - `qc-worker` → `delete_artifact`: `PERMISSION_DENIED`
  - `ba-worker` → `create_draft_ticket` (unapproved): `APPROVAL_REQUIRED`
  - `readonly-connector` → `nonexistent_tool`: `PERMISSION_DENIED` (default-deny)
- **Trace scan:** Scanned `eval-audit.jsonl` (including injected canary secrets: `Bearer ...`, `sk-...`, `ghp_...`, `AIza...`) and `mcp-audit.jsonl`. Result: `0` leaks.

## Reproduce
```bash
.venv/bin/python ai-factory/mcp_servers/artifact_ticket/evals/run_eval.py \
  --output ai-factory/mcp_servers/artifact_ticket/evals/last-eval-result.json
```

## Notes / Next Improvement
- `predictions.json` currently holds a **local baseline** rather than live LLM tool-call outputs (no external LLM API was invoked inside the sandbox). Before Phase 4 (Harness) baseline comparison, re-run with live model/client predictions via `--predictions <live-output.json>`.
- All automated checks (`pytest`, edge `is_error`/`fix_hint`/retry, policy denials, and canary secret redaction scan) executed directly against the real server code.
