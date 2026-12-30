# S06: Skill instructions: workflows & feedback loops

Status: Done

## Submission
- `SKILL.md` đủ các bước + điểm ra quyết định: [SKILL.md](../../ai-factory/skills/qc-test-case-gen/SKILL.md)
- Validator của vòng sửa lỗi: [validate_test_cases.py](../../ai-factory/skills/qc-test-case-gen/scripts/validate_test_cases.py)
- Input fixture: [sample-stories-booking.json](../../ai-factory/fixtures/sample-stories-booking.json) + story lỗi `US-004` (`acceptance_criteria: []`)

## Evidence
```text
[Step 1 - Gate] US-001..003 PASS (9 ACs) | US-004 BLOCKED -> blocked_stories
[Iter 1/3] Draft TC-001..014
  schema PASS | ac_ref FAIL (AC-003-2: 0 TC) | type FAIL (US-002: 0 boundary) | unique_id PASS
  -> FAIL, iter < 3 -> patch only failed items
  + TC-015 (US-002/AC-002-3/boundary)  + TC-016 (US-003/AC-003-2/negative)
[Iter 2/3] Draft TC-001..016
  schema PASS | ac_ref PASS (9/9) | type PASS | unique_id PASS (16 IDs)
  -> PASS -> stop, return JSON
```
Hard cap: `iteration == 3` vẫn fail -> trả best draft + `unresolved_errors`.
