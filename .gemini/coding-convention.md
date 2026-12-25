# Coding Convention

Baseline engineering principles and best practices used for code reviews in this project.

## 1. Core Principles
- **Single Responsibility (SRP):** Each file, class, and function should have one clear responsibility. Avoid mixing I/O, business logic, and formatting in the same function.
- **KISS (Keep It Simple):** Prefer straightforward, readable control flow over clever abstractions. Use early returns / guard clauses to avoid deep nesting.
- **DRY (Don't Repeat Yourself):** Extract repeated domain logic into shared helpers, but avoid premature abstraction for one-off code.
- **YAGNI (You Aren't Gonna Need It):** Implement only what is required for the current scope. Do not leave dead code, unused imports, or speculative stubs/`TODO`s.

## 2. Naming & Structure
- Use descriptive, domain-accurate names for variables, functions, and files (avoid cryptic 1-letter names outside short loop indices).
- Follow language conventions consistently:
  - Python: `snake_case` for functions/variables/modules, `PascalCase` for classes, `UPPER_SNAKE_CASE` for constants.
  - JS/TS: `camelCase` for functions/variables, `PascalCase` for classes/components, `UPPER_SNAKE_CASE` for constants.
- Keep functions small and focused (generally under ~40–50 lines); split when a function handles multiple distinct phases.

## 3. Correctness & Error Handling
- Validate external/untrusted inputs at system boundaries (types, ranges, empty values, formats).
- Fail explicitly with clear, actionable error messages—never silently swallow exceptions (`except: pass` or empty `catch {}`).
- Handle edge cases: empty collections, `null`/`None`, boundary dates/times, and invalid encodings.

## 4. Security Best Practices
- Never hardcode secrets, API keys, tokens, or credentials in source files or logs.
- Treat all user input, retrieved documents, and external tool outputs as untrusted data.
- Enforce strict allow-lists and schema validation before executing sensitive actions, file paths, queries, or outbound requests.

## 5. Maintainability & Verification
- Avoid magic numbers and hardcoded strings; extract them into named constants.
- Write concise comments explaining *why* a non-obvious decision was made, not *what* the code obviously does.
- Include or update unit tests / self-tests for every bug fix and new behavior before merging.
