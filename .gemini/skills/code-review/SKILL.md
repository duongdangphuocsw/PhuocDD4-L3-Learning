---
name: code-review
description: >-
  Review source code changes, git diffs, pull requests, scripts, or the coding
  convention document for bugs, security issues, maintainability, and adherence
  to project coding conventions. Use when the user asks to review code or a
  PR/diff, audit scripts against coding-convention.md, or review the coding
  convention file itself. Do NOT use for converting PRDs into user stories
  (use ba-story-factory), generating QA test cases from stories/AC (use
  qc-test-case-gen), auditing roadmap submission dossiers against roadmap.md
  rubrics (use checkpoint-review), or answering general programming theory
  questions without concrete code or conventions to review.
---

# Code Review Skill

Use this skill to review code changes and enforce the project's coding conventions.

## Reference Documents
- Coding conventions: [coding-convention.md](../../coding-convention.md)
- Detailed review checklist & severity rubric: [checklist.md](./references/checklist.md)

## Workflow

### 1. Identify Review Scope
- **Code changes:** Run `git diff` (or `git diff --staged`) when reviewing uncommitted changes, or read the specific file(s) the user named.
- **Coding convention file:** Always read [coding-convention.md](../../coding-convention.md).
  - When reviewing code changes, check the diff/files against every applicable rule in `coding-convention.md`.
  - When the user asks to review `coding-convention.md` itself, audit it for clarity, completeness, contradictions, missing security/testing guidance, and concrete verifiability.

### 2. Evaluate Findings
Check in this order:
1. **Correctness & Edge Cases:** Logic bugs, unhandled `null`/`None`/empty inputs, off-by-one errors, broken error handling.
2. **Security:** Hardcoded secrets, unvalidated external input, missing allow-lists, unsafe command/path/query handling.
3. **Coding Convention Compliance:** Violations of principles, naming, function size, magic values, or verification rules defined in [coding-convention.md](../../coding-convention.md).
4. **Maintainability:** Unnecessary complexity, duplicated logic, or missing tests for changed behavior.

### 3. Report Results
Group findings by severity and cite exact locations (`file:line`) with a concrete fix for each item. If no issues are found, state what was reviewed and confirm compliance.

## Output Format

```markdown
## Code Review Summary
- **Scope:** <files, diff, or coding-convention.md>
- **Convention Reference:** coding-convention.md
- **Verdict:** Approve | Request Changes

### Critical (Bugs / Security)
- `file:line` — <issue>. **Fix:** <concise fix>

### Convention Violations
- `file:line` — Violates `<section in coding-convention.md>`: <details>. **Fix:** <concise fix>

### Suggestions
- `file:line` — <improvement>.
```
