# Changelog — `qc-test-case-gen`

All notable changes to this skill are documented in this file.
Versioning follows [Semantic Versioning](https://semver.org/):
- **MAJOR**: Breaking changes to `references/test-case-schema.json` or CLI contract.
- **MINOR**: Backward-compatible workflow rules, guardrail improvements, or new validator/export checks.
- **PATCH**: Documentation clarifications or bug fixes with no behavior change.

## [1.1.0] - 2026-12-30

Addresses Finding A (all-blocked story validation mismatch on `F2`) and Finding B (CSV formula injection) surfaced in the `S03` evaluation.

### Changed
- `references/test-case-schema.json`: allow `"test_cases": []` when `"blocked_stories"` is non-empty via `anyOf` constraint.
- `scripts/validate_test_cases.py`:
  - Permit empty `test_cases` when `blocked_stories` is non-empty (still rejects empty `test_cases` when `blocked_stories` is missing/empty).
  - Validate that every `blocked_stories[*].story_id` exists in input stories and does not also appear in `test_cases`.
  - Exclude explicitly blocked stories (including vague/untestable AC stories) from `ac_coverage` and `type_coverage` checks; report `blocked_stories` count in summary.
- `SKILL.md`: clarify untestable/vague AC criteria in Step 1, require running `validate_test_cases.py` on all-blocked outputs, and document CSV formula-injection neutralization and lifecycle metadata links.

### Security
- `scripts/export_test_cases.py`: add `sanitize_csv_cell()` to prefix cells starting with `=`, `+`, `-`, `@`, `\t`, or `\r` with `'` to prevent spreadsheet formula injection.

### Tests
- `tests/test_scripts.py`: add 4 unit tests covering all-blocked suites, empty `test_cases` without `blocked_stories`, unknown/conflicting `blocked_stories`, and CSV formula-injection neutralization (`15/15` passing).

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
