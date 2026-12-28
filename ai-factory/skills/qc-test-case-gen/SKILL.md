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

> Note: Full step-by-step workflow, JSON schema, and bounded self-fix loop are built in Task 2 (`S06`) and deterministic scripts in Task 3 (`S05`).

## Scope
- Input: Approved User Stories + Gherkin Acceptance Criteria (e.g., `sample-stories-booking.json`).
- Output: Structured positive, negative, and boundary test cases mapped to `story_id` and `ac_ref`.
