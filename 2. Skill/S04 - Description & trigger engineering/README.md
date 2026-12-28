# S04: Description & Trigger Engineering

## 1. Skills & Descriptions Engineered

- **BA Digital Worker Skill:** [ba-story-factory/SKILL.md](../../ai-factory/skills/ba-story-factory/SKILL.md)
- **QC Digital Worker Skill:** [qc-test-case-gen/SKILL.md](../../ai-factory/skills/qc-test-case-gen/SKILL.md)
- **Existing Sibling Skill (for boundary separation):** [code-review/SKILL.md](../../.gemini/skills/code-review/SKILL.md)

### Classifier Boundary Design (3-Part Formula)

| Skill | What it does | When to use | When NOT to use (Negative Boundary) |
|---|---|---|---|
| `ba-story-factory` | Converts PRD / feature brief / meeting notes into Epics, INVEST-checked User Stories, and Gherkin AC | Break down requirements, draft user stories, write AC, turn PRD into backlog items | Generating QA test cases (`qc-test-case-gen`), code review, or general Agile/Scrum/BA theory (e.g., explaining INVEST or Gherkin without a concrete requirement) |
| `qc-test-case-gen` | Generates structured, traceable QA test cases (positive, negative, boundary) from User Stories / AC | Generate/derive/create test cases, test scenarios, or test coverage matrix from concrete stories/AC | Writing user stories from PRD (`ba-story-factory`), general QA theory (BVA, equivalence partitioning, load testing), or code/PR review (`code-review`) |

---

## 2. Harness Discovery Verification

Verified via `gemini skills list` after symlinking `ai-factory/skills/*` into `.gemini/skills/`:

```text
Discovered Agent Skills:
- ba-story-factory [Enabled] -> .gemini/skills/ba-story-factory/SKILL.md
- qc-test-case-gen [Enabled] -> .gemini/skills/qc-test-case-gen/SKILL.md
- code-review [Enabled]      -> .gemini/skills/code-review/SKILL.md
```

> **Environment Note (relevant to AI Factory Section 14):** `gemini -p` headless execution on this machine returned `IneligibleTierError` (*Gemini Code Assist for individuals migrated to Antigravity*). Trigger routing below was therefore evaluated across 4 isolated, zero-context Level-1 router sessions (model: Gemini Flash) receiving **only** the exact Level-1 `name + description` metadata output by `gemini skills list`.

---

## 3. Trigger Test Matrix (12 Prompts)

| ID | Prompt | Category | Expected | Actual | Result | Router Reason |
|---|---|---|---|---|---|---|
| `T01` | Convert `ai-factory/fixtures/sample-prd-booking.md` into user stories with Gherkin acceptance criteria. | Should trigger BA | `ba-story-factory` | `ba-story-factory` | ✅ Pass | Direct match: convert PRD file into user stories + Gherkin AC. |
| `T02` | Break down this feature brief into backlog items and Epics: employees should be able to book meeting rooms up to 30 days in advance. | Should trigger BA | `ba-story-factory` | `ba-story-factory` | ✅ Pass | Concrete feature brief breakdown into Epics and backlog items. |
| `T03` | Draft INVEST-compliant user stories from our meeting notes about recurring team room reservations. | Should trigger BA | `ba-story-factory` | `ba-story-factory` | ✅ Pass | Concrete meeting notes -> INVEST user stories. |
| `T04` | Turn the cancellation requirements in the booking PRD into structured user stories and Given/When/Then AC. | Should trigger BA | `ba-story-factory` | `ba-story-factory` | ✅ Pass | PRD requirements -> structured stories + Given/When/Then AC. |
| `T05` | Generate positive, negative, and boundary test cases from `ai-factory/fixtures/sample-stories-booking.json`. | Should trigger QC | `qc-test-case-gen` | `qc-test-case-gen` | ✅ Pass | Direct match: positive/negative/boundary test cases from stories. |
| `T06` | Derive a QA test coverage matrix mapped to story IDs and AC IDs for US-001 and US-002. | Should trigger QC | `qc-test-case-gen` | `qc-test-case-gen` | ✅ Pass | QA coverage matrix mapped to concrete story/AC IDs. |
| `T07` | Create test scenarios for the recurring booking acceptance criteria AC-003-1 through AC-003-3. | Should trigger QC | `qc-test-case-gen` | `qc-test-case-gen` | ✅ Pass | Test scenarios derived from specific AC IDs. |
| `T08` | Produce structured test cases with preconditions and expected results from these approved Gherkin acceptance criteria. | Should trigger QC | `qc-test-case-gen` | `qc-test-case-gen` | ✅ Pass | Structured test cases from approved Gherkin AC. |
| `T09` | Explain what the INVEST criteria mean for writing good user stories. | Near-miss (BA theory) | `NONE` | `NONE` | ✅ Pass | Explicitly excluded by `ba-story-factory` negative boundary (theory without concrete requirement). |
| `T10` | What is the difference between boundary value analysis and equivalence partitioning in QA? | Near-miss (QC theory) | `NONE` | `NONE` | ✅ Pass | Explicitly excluded by `qc-test-case-gen` negative boundary (general QA theory). |
| `T11` | Draft a 4-week project timeline and milestone table for launching an internal booking app. | Unrelated (PM) | `NONE` | `NONE` | ✅ Pass | Project planning; matches none of the available skills. |
| `T12` | Explain how Gherkin Given/When/Then syntax works with a short example. | Near-miss (Syntax theory) | `NONE` | `NONE` | ✅ Pass | Explicitly excluded by `ba-story-factory` (Gherkin syntax explanation without a requirement to convert). |

### Summary Metrics
- **True Positives:** 8 / 8 (100% recall)
- **True Negatives:** 4 / 4 (0% false positive rate)
- **Cross-skill confusion (`ba-story-factory` ↔ `qc-test-case-gen`):** 0

---

## 4. Self-Check (`roadmap.md` S04)
- [x] Mô tả có: làm gì, dùng khi nào, không dùng khi nào khi có skill gần giống (`ba-story-factory` vs `qc-test-case-gen` vs `code-review`).
- [x] Skill im lặng với các câu hỏi không liên quan và câu hỏi lý thuyết (`T09`–`T12`).
