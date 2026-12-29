# S06: Skill Instructions — Workflows & Feedback Loops

## Files
- Skill: [SKILL.md](../../ai-factory/skills/qc-test-case-gen/SKILL.md)
- Schema: [test-case-schema.json](../../ai-factory/skills/qc-test-case-gen/references/test-case-schema.json)
- Input fixture: [sample-stories-booking.json](../../ai-factory/fixtures/sample-stories-booking.json)

## Workflow Summary
1. **Intake & Completeness Gate:** Check that every story has testable ACs. If AC is missing, do not invent test cases—log it in `blocked_stories` and stop if no valid stories remain.
2. **Coverage Matrix Draft:** Map every valid `ac_id` to `positive`, `negative`, and `boundary` cases. Derive exact/off-by-one limits only from AC constraints.
3. **Generate Output:** Produce JSON matching `references/test-case-schema.json`.
4. **Verification & Bounded Self-Fix Loop (`max = 3`):**
   - Check: schema validity, 100% `ac_ref` coverage, all 3 types per story, unique `tc_id`.
   - If failed and `iteration < 3`: patch only failed items, then re-check.
   - If `iteration == 3` still fails: hard stop and return best draft + `unresolved_errors`.

## Run Log (Gate + Self-Fix Loop)

Input: `sample-stories-booking.json` (`US-001`..`US-003`) + extra broken story `US-004` (`acceptance_criteria: []`).

```text
[Step 1 - Completeness Gate]
- US-001..US-003: PASS (9 testable ACs total)
- US-004: BLOCKED (empty acceptance_criteria -> added to blocked_stories, no test cases invented)
-> Decision: continue with US-001..US-003.

[Step 4 - Iteration 1 / 3] (Draft 1: TC-001..TC-014)
- (a) Schema validity: PASS
- (b) AC traceability: FAIL -> AC-003-2 has 0 test cases
- (c) Type coverage:   FAIL -> US-002 has 0 boundary cases (positive=2, negative=2, boundary=0)
- (d) Unique tc_id:    PASS (14 unique IDs)
-> Decision: FAIL & iteration < 3 -> patch only failed items.

[Patch Applied]
+ TC-015 (US-002 / AC-002-3 / boundary): cancel booking B-101 at exact start time -> HTTP 409
+ TC-016 (US-003 / AC-003-2 / negative): standard Employee requests recurring booking -> HTTP 403
(TC-001..TC-014 left untouched)

[Step 4 - Iteration 2 / 3] (Draft 2: TC-001..TC-016)
- (a) Schema validity: PASS
- (b) AC traceability: PASS (9/9 ACs covered)
- (c) Type coverage:   PASS (US-001: 1+/2-/3b, US-002: 2+/2-/1b, US-003: 1+/2-/2b)
- (d) Unique tc_id:    PASS (16 unique IDs)
-> Decision: PASS -> stop loop and return final JSON.
```

## Self-Check
- [x] `SKILL.md` has ordered steps and clear decision points.
- [x] Self-fix loop has a hard cap (`MAX_ITERATIONS = 3`) and clear fallback on limit.
- [x] Run log shows both the missing-AC gate and the fix loop in action.
