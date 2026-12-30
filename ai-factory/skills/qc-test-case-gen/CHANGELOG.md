# Changelog — `qc-test-case-gen`

All notable changes to this skill are documented in this file.
Versioning follows [Semantic Versioning](https://semver.org/):
- **MAJOR**: Breaking changes to `references/test-case-schema.json` or CLI contract.
- **MINOR**: Backward-compatible workflow rules, guardrail improvements, or new validator/export checks.
- **PATCH**: Documentation clarifications or bug fixes with no behavior change.

## [1.0.0] - 2026-12-30

Initial release of the `qc-test-case-gen` Digital Worker skill for AI Factory Phase 1.

### Added
- Trigger-engineered `SKILL.md` frontmatter with explicit use / do-not-use boundaries (`S04`).
- 4-step workflow with Completeness Gate, Coverage Matrix Draft, Structured JSON generation, and bounded self-fix loop (`MAX_ITERATIONS = 3`) (`S06`).
- Reference JSON Schema (`references/test-case-schema.json`) enforcing `tc_id`, `story_id`, `ac_ref`, `type`, `preconditions`, `steps`, `expected_result`, and `priority`.
- Deterministic stdlib-only runtime scripts (`S05`):
  - `scripts/validate_test_cases.py`: schema, unique `tc_id`, story/AC traceability, 100% AC coverage, and positive/negative/boundary coverage checks.
  - `scripts/export_test_cases.py`: pre-export validation, format allow-list (`json`, `csv`), `Path.resolve()` export root guard, and explicit `--overwrite` protection.
- Unit test suite (`tests/test_scripts.py`, 11 tests) and 12-case evaluation suite (`evals/test-suite.md`) (`S03`).
- Lifecycle metadata (`metadata.yaml`) with owner, semver, status, review cadence, and deprecation policy (`S07`).
