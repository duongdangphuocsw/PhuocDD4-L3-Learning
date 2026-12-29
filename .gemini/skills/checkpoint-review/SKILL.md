---
name: checkpoint-review
description: >-
  Audit a roadmap submission dossier (S03-S07, T01-T03, R01-R02, H01-H02,
  A01-A08, M01-M03, O01-O03, W01-W03) against roadmap.md deliverables,
  acceptance criteria, link integrity, and path portability before mentor
  review. Use when the user asks to check, verify, or audit a roadmap task,
  checkpoint submission folder, or mentor deliverable readiness. Do NOT use
  for reviewing Python/JS source code quality or git diffs (use code-review),
  converting PRDs into user stories (use ba-story-factory), or generating QA
  test cases (use qc-test-case-gen).
---

# Checkpoint & Dossier Review Skill

Pre-flight audit skill ensuring a roadmap submission dossier meets every deliverable (`Cần nộp`), criterion (`Tiêu chí` / `Tự kiểm trước khi nộp`), and repository hygiene rule before requesting mentor review.

## Workflow

### 1. Locate Target Rubric & Dossier
1. Identify the target roadmap item ID (e.g., `S05`, `T01`, `A06`) from the user prompt.
2. Read the exact section for that ID in [roadmap.md](../../../roadmap.md) (and active phase notes in [plan.md](../../../plan.md) or `tasks-phase-*.md` if present).
3. Locate the corresponding submission folder under `1. Prompting/` .. `7. Workflow/` and confirm a `README.md` exists (not just `.gitkeep`).

### 2. Run Deterministic Link & Portability Check
Run [check_dossier_links.py](./scripts/check_dossier_links.py) against the target submission directory (or `.` for a repo-wide check):

```bash
python3 .gemini/skills/checkpoint-review/scripts/check_dossier_links.py "<submission-folder>"
```

This script deterministically flags:
- Machine-local hardcoded paths (`file:///Users/...`, `/Users/...`, `/home/...`).
- Broken relative Markdown links whose target file or directory does not exist.
- Empty dossier directories containing only `.gitkeep`.

### 3. Verify Deliverables & Criteria Against Evidence
For every bullet under **`Cần nộp`** and **`Tiêu chí` / `Tự kiểm trước khi nộp`** in [roadmap.md](../../../roadmap.md):
- Open each linked artifact, script, test suite, or execution log in `ai-factory/` and the dossier folder.
- Confirm concrete evidence exists (e.g., real run logs, A/B baseline tables, unit tests passing, negative/rejection cases) rather than placeholder prose.
- If the task includes Python scripts, verify unit tests are placed outside runtime `scripts/` and pass when executed.

### 4. Report Pre-Flight Verdict

Use this structure:

```markdown
## Checkpoint Readiness Audit: <ID>
- **Dossier:** `<path>`
- **Link & Portability Check:** Pass | Fail (<N> issue(s))
- **Verdict:** Ready for Mentor Review | Gaps Found

### Rubric Verification (`roadmap.md`)
- [x] <Deliverable / Criterion 1> — Verified in `<file>`
- [ ] <Deliverable / Criterion 2> — **Gap:** <what is missing>

### Required Fixes Before Submission
1. `<file:line>` — <actionable fix>
```
