# S01: Agent Skill Anatomy

## 1. Skill Artifacts

- **Main Skill File (Level 1 Frontmatter + Level 2 Workflow):** [code-review/SKILL.md](../../.gemini/skills/code-review/SKILL.md)
- **Progressive-Disclosure Reference Checklist (Level 3):** [checklist.md](../../.gemini/skills/code-review/references/checklist.md)
- **Project Coding Convention Reference:** [coding-convention.md](../../.gemini/coding-convention.md)

## 2. Anatomy Design Notes

- **Level 1 (`name` + `description` frontmatter):** Defines clear positive trigger intent and explicit negative boundaries (`Do NOT use...`) against sibling skills (`ba-story-factory`, `qc-test-case-gen`, `checkpoint-review`).
- **Level 2 (`SKILL.md` body):** Keeps the core 3-step review workflow and structured Markdown output format concise so context usage stays minimal on activation.
- **Level 3 (`references/checklist.md`):** Offloads the detailed severity rubric and convention checklist into `references/` for on-demand progressive disclosure.

## 3. Execution Evidence

![Using code-review skill](./evidences/using-code-review.png)
