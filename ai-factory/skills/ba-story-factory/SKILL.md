---
name: ba-story-factory
description: >-
  Convert a PRD, feature brief, or meeting notes into structured Epics,
  INVEST-checked User Stories, and Gherkin Acceptance Criteria (Given/When/Then)
  in JSON or Markdown. Use when the user asks to break down requirements, draft
  user stories, write acceptance criteria, or turn a product spec/PRD into
  backlog items. Do NOT use for generating QA test cases from stories or AC
  (use qc-test-case-gen instead), reviewing code, or answering general
  Agile/Scrum/BA theory questions (such as explaining INVEST or Gherkin syntax
  without a concrete requirement to convert).
---

# BA Story Factory Skill

Digital worker skill for Business Analysts in the AI Factory MVP pipeline (`PRD / Feature Brief -> Epics + User Stories + Gherkin AC`).

## Workflow (v0.1 — Initial Structure)
1. **Read Input:** Inspect the provided PRD, feature brief, or meeting notes.
2. **Identify Ambiguities:** Flag missing roles, bounds, or business rules before inventing requirements.
3. **Draft Stories:** Produce `US-XXX` stories with role, goal, benefit, and testable `AC-XXX-Y` Gherkin criteria (`Given / When / Then`).
4. **INVEST Check:** Verify each story is Independent, Negotiable, Valuable, Estimable, Small, and Testable.
