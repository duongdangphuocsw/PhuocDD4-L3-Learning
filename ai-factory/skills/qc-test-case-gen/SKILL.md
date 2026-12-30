---
name: qc-test-case-gen
description: >-
  Generate structured, traceable QA test cases (positive, negative, and
  boundary) from approved User Stories, PRDs, or Gherkin Acceptance Criteria
  with story/AC ID traceability. Use when the user asks to generate, derive, or
  create test cases, test scenarios, or a test coverage matrix from concrete
  stories or acceptance criteria. Do NOT use for writing user stories or
  acceptance criteria from a PRD (use ba-story-factory instead), answering
  general QA/testing theory questions (such as explaining boundary value
  analysis, equivalence partitioning, or load testing concepts), or reviewing
  source code and pull requests (use code-review instead).
---

# QC Test Case Generator Skill

Digital worker skill for QC/QA Engineers in the AI Factory MVP pipeline (`User Stories + AC -> Traceable Test Cases`).

## Reference Schema & Lifecycle

- Load and follow [references/test-case-schema.json](./references/test-case-schema.json) for all structured JSON output. Do not invent undocumented fields.
- Ownership, semantic version, and deprecation policy are tracked in [metadata.yaml](./metadata.yaml) and [CHANGELOG.md](./CHANGELOG.md).

## Workflow

Execute these 4 steps in order. Do not skip gates or self-verification.

### Step 1 — Intake & Completeness Gate

1. Read the input User Stories and Gherkin Acceptance Criteria (for example, `ai-factory/fixtures/sample-stories-booking.json`).
2. Verify every story has:
   - A non-empty `story_id` (e.g., `US-001`).
   - At least one testable Acceptance Criterion (`ac_id` + concrete `Given/When/Then` or verifiable rule).
3. **Decision Point — Completeness Gate:**
   - **If all stories are complete:** Proceed to Step 2.
   - **If any story has missing, empty, or untestable AC** (e.g., subjective wording like `"fast enough"`, `"work well"`, or `"user-friendly"` with no measurable threshold, observable outcome, or required constraint):
     - **Do NOT invent requirements or fabricate test cases** for that story.
     - Record it in `blocked_stories` with `story_id` and exact `reason` (listing what measurable AC is missing).
     - If **no** valid stories remain, emit JSON with `"test_cases": []` and the populated `"blocked_stories"` array, validate it with `validate_test_cases.py` (Step 4), and **STOP** to return the Missing AC Report so the BA/user can clarify.
     - If valid stories remain, continue Step 2 only for valid stories and report `blocked_stories` alongside the output.

### Step 2 — Coverage Matrix Draft

1. For each valid story and each `ac_id`, draft a compact coverage matrix before writing full JSON:
   - Map every `ac_id` to at least 1 test case.
   - Cover all 3 categories across each story (and per AC where applicable):
     - `positive`: valid happy-path behavior.
     - `negative`: invalid input, unauthorized role, or state conflict.
     - `boundary`: exact min/max limits, off-by-one values, or state-transition edges.
2. **Decision Point — Boundary Derivation:**
   - When an AC defines explicit numeric/time limits (e.g., `15 min` to `4 hours`, `30 days ahead`, `max 8 occurrences`), test exact boundary values (`15 min`, `240 min`, `8`) and off-by-one invalid values (`14 min`, `245 min`, `9`).
   - When an AC has no numeric limit, derive boundary cases from state transitions or role boundaries — never fabricate arbitrary numbers not present in the AC.

### Step 3 — Generate Structured Output

1. Convert the coverage matrix into a single JSON object matching [references/test-case-schema.json](./references/test-case-schema.json).
2. Required fields for every test case:
   - `tc_id` (`TC-001`, `TC-002`, ...)
   - `story_id`
   - `ac_ref`
   - `type` (`positive` | `negative` | `boundary`)
   - `preconditions` (non-empty list)
   - `steps` (non-empty ordered list)
   - `expected_result` (observable outcome, status code, or state change)
   - `priority` (`P0` | `P1` | `P2`)

### Step 4 — Verification & Bounded Self-Fix Loop (`MAX_ITERATIONS = 3`)

Initialize `iteration = 1`. Do **not** eyeball schema or coverage checks manually—always run the deterministic script:

```bash
python3 ai-factory/skills/qc-test-case-gen/scripts/validate_test_cases.py \
  --stories <stories.json> \
  --cases <cases.json>
```

The script enforces:
- **(a) Schema validity:** Valid JSON, required fields present, enums (`type`, `priority`) and ID patterns valid, `preconditions`/`steps` non-empty, no extra undeclared fields, and non-empty `test_cases` unless `blocked_stories` is non-empty.
- **(b) 100% AC traceability:** Every valid (non-blocked) input `ac_id` appears in at least one `ac_ref`, every `story_id` / `ac_ref` and `blocked_stories[*].story_id` matches an actual input story/AC, and no story appears in both `test_cases` and `blocked_stories`.
- **(c) Type coverage:** Every valid (non-blocked) story includes at least 1 `positive`, 1 `negative`, and 1 `boundary` test case.
- **(d) Unique IDs:** All `tc_id` values are unique.

**Decision Point — Loop Control:**
- **Pass (`exit 0`):** Stop the loop and return the JSON plus the coverage summary from stdout.
- **Fail (`exit 1`) & `iteration < 3`:**
  1. Read the structured `errors` array from stdout (`check`, `field`, `tc_id`, `story_id`, `ac_id`, `message`).
  2. Patch **only** the failing items (do not rewrite already passing test cases).
  3. Increment `iteration` (`iteration += 1`) and re-run `validate_test_cases.py`.
- **Fail (`exit 1`) & `iteration == 3` (Hard Stop):**
  1. Stop immediately — do not loop further.
  2. Return the best available draft JSON with `unresolved_errors` listing every remaining failure from the script output.

### Exporting Output Files

When the user asks to save test cases to disk (`json` or `csv`), do **not** write CSV files manually or use ad-hoc shell commands. Always use the guarded export script:

```bash
python3 ai-factory/skills/qc-test-case-gen/scripts/export_test_cases.py \
  --cases <cases.json> \
  --stories <stories.json> \
  --format <json|csv> \
  --out-dir ai-factory/exports/<subdir>
```

The script validates the file before writing, rejects unsupported formats, blocks paths outside `ai-factory/exports/`, neutralizes spreadsheet formula injection in CSV cells, and refuses to overwrite existing files unless `--overwrite` is explicitly passed.

