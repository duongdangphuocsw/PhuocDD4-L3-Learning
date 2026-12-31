# Workspace Context & Rules (`PhuocDD4-L3-Learning`)

This repository implements the **L3 Learning Roadmap** ([roadmap.md](../roadmap.md)) concurrently with the **AI Factory Core** product ([PROJECT_IDEA.md](../PROJECT_IDEA.md), [plan.md](../plan.md)).

## 1. Repository Architecture & Ownership Boundaries

- **`ai-factory/` — Product Source of Truth:** All Digital Worker skills (`ai-factory/skills/`), shared fixtures (`ai-factory/fixtures/`), schemas, MCP servers, RAG pipeline, agent harness, orchestrator, and workflows live here. Keep product assets harness-agnostic.
- **`1. Prompting/` .. `7. Workflow/` — Mentor Submission Dossiers:** Evidence logs, evaluation tables, and `README.md` deliverables mapped 1:1 to [roadmap.md](../roadmap.md) items. Link into `ai-factory/` using relative paths rather than duplicating source code.
- **`.gemini/` — Developer Tooling & Local Harness Adapter:** Repo-only helper skills (`code-review`, `checkpoint-review`), engineering standards ([coding-convention.md](./coding-convention.md)), Gemini CLI settings ([settings.json](./settings.json)), and relative symlinks exposing `ai-factory/skills/*` for local discovery (`./.gemini/scripts/sync-skills.sh`). Do **not** build AI Factory product modules directly inside `.gemini/`.

## 2. Working Rules

1. **Roadmap-First Gating:** Every deliverable (`Cần nộp`) and acceptance criterion (`Tiêu chí` / `Tự kiểm trước khi nộp`) in [roadmap.md](../roadmap.md) for the active task must be verified and logged in its submission folder before advancing.
2. **Skill Separation:**
   - Keep `scripts/` inside a skill strictly for deterministic **runtime** scripts invoked by the agent (exit `0` on pass, non-zero with structured actionable field errors on failure).
   - Place unit tests (`test_*.py`) in `tests/` outside `scripts/` so agents never confuse test suites with callable runtime tools.
   - Offload bulky JSON schemas and rubrics to `references/` (or shared `ai-factory/schemas/` once used by multiple components).
   - After adding or renaming a skill under `ai-factory/skills/`, run `./.gemini/scripts/sync-skills.sh`.
3. **Python & Script Standards:**
   - Target **Python 3.12+**. Use type hints on all public functions and CLI helpers.
   - Prefer Python standard library (`json`, `csv`, `pathlib`, `argparse`, `unittest`) in Phase 1 skill scripts unless an external package is explicitly justified and pinned.
   - Enforce path allow-lists (`Path.resolve()` boundary check) and explicit `--overwrite` flags on any file-export script. Never use `subprocess` with `shell=True` on untrusted input.
4. **Portable Documentation Links:**
   - Always use **repository-relative Markdown links** (e.g., `[SKILL.md](../../ai-factory/skills/qc-test-case-gen/SKILL.md)`) in repo docs and submission `README.md` files.
   - Never commit machine-local absolute paths (such as `/Users/...` or `file:///Users/...`) or absolute symlinks.

## 3. Coding Conventions

All code and scripts written or reviewed in this repository must comply with [coding-convention.md](./coding-convention.md):

@./coding-convention.md

## 4. Response Style
- Avoid long paragraphs. Use short sentences with clear line breaks.
- Use `-` and `+` bullets to organize points and sub-points.
- Always reply in Vietnamese though the input is another language. Keep technical terms in English.

