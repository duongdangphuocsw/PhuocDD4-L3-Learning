# S05: Skill runtime: tools, scripts & permissions

Status: Done

## Submission
- Skill with scripts: [SKILL.md](../../ai-factory/skills/qc-test-case-gen/SKILL.md)
- Scripts: [validate_test_cases.py](../../ai-factory/skills/qc-test-case-gen/scripts/validate_test_cases.py), [export_test_cases.py](../../ai-factory/skills/qc-test-case-gen/scripts/export_test_cases.py)
- Unit tests: [test_scripts.py](../../ai-factory/skills/qc-test-case-gen/tests/test_scripts.py)

## Evidence

Permission table:

| Tool / Script | Scope | Risk | Why needed | Control |
| --- | --- | --- | --- | --- |
| `read_file` | Stories JSON, schema | Low | Load input and output schema | Read-only; stories treated as untrusted data |
| `write_file` | Draft cases JSON | Medium | Let scripts inspect the draft | Never writes final exports |
| `validate_test_cases.py` | Reads `--stories`, `--cases` | Low | Schema, unique `tc_id`, AC coverage | Fixed script, no writes, exit 0/1 with field errors |
| `export_test_cases.py` | Writes `json`/`csv` only in `ai-factory/exports/` | High | Deliver validated suite | Fixed script: validates first, blocks `../` and symlinks, needs `--overwrite` |

Fixed scripts (not the agent) handle: validation, export, path check, overwrite guard.

Tests: `python3 -m unittest discover -s ai-factory/skills/qc-test-case-gen/tests` → 11/11 pass.
