---
name: write-report
description: >-
  Create or update the short report.md of a roadmap exercise (S03-S07, T01-T03,
  A01-A08, M01-M03, O01-O03, W01-W03, H01-H02, R01-R02) so a mentor can review
  the submission quickly. Use when the user asks to write, draft, update, or
  refresh the report for a roadmap task ID. Do NOT use for auditing a dossier
  against the roadmap (use checkpoint-review), reviewing code (use code-review),
  writing READMEs or general docs, or explaining what a report is.
---

# Write Report Skill

Writes `report.md` for one roadmap item. Short: reviewer sees what was submitted and the evidence.

## Format (max 60 lines)
Use [report-template.md](./references/report-template.md). Keep headings in English; write body content in Vietnamese while keeping English technical/glossary terms (e.g. `Done`, `Partial`, `Blockers`, `script`, `test`, `log`, `PR`, `link`):
- `# <ID>: <Tiêu đề>` + one-line `Status: Done | Partial (<phần còn thiếu>)`.
- `## Submission`: one relative link per `Cần nộp` item.
- `## Steps`: short numbered steps of what was done (optional short sub-bullets).
- `## Result`: short bullets of outcomes and test/verification summary.
- `## Blockers` (optional): include only if there are blockers or missing parts; omit otherwise.
- `## Evidence`: one small table or one short log (max ~25 lines, key lines only).
- No self-check, no notes, no prose paragraphs, no copied code.

## Workflow
1. **Identify item.** Get the ID from the user or the current folder. If missing or ambiguous, ask. Never guess.
2. **Extract.** Run:
   ```bash
   python3 .gemini/skills/write-report/scripts/extract_item.py <ID>
   ```
   Output gives `deliverable`, `criteria`, `folder`, `report_exists`.
   - `folder` is `null`: ask the user which folder to use. Do not invent module numbering.
3. **Choose mode.**
   - `report_exists: true`: update only stale parts. Keep valid evidence.
   - Otherwise: create from the template inside `folder`.
4. **Gather evidence.** Read only the linked files (logs, results, SKILL.md).
   - Pick evidence that makes each criterion checkable (use `criteria` as a guide, do not copy them).
   - Evidence type follows `deliverable` wording: table, log, image, PR/repo link.
   - Missing evidence: never invent results. Mark `Status: Partial (<phần còn thiếu>)`, list under `## Blockers`, and tell the user.
5. **Write.** Repo-relative links only. Never `/Users/...` or `file://`.
6. **Lint loop (max 3 iterations).**
   ```bash
   python3 .gemini/skills/write-report/scripts/lint_report.py "<folder>/report.md"
   ```
   - Exit 0: stop.
   - Exit 1: fix only the listed errors, re-run.
   - Still failing after 3: stop, return remaining errors to the user.
7. **Reply** in Vietnamese: report path, criteria without evidence, missing evidence. Do not mark the roadmap item done.

## Safety
- Edit only the target `report.md`. Do not touch `roadmap.md` or other dossier files.
- Scripts are read-only (stdlib, no `shell=True`).
