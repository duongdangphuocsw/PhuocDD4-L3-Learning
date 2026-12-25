# Code Review Reference Checklist

Supporting reference for the `code-review` skill. Load this checklist during review to keep findings consistent and verifiable.

## 1. Code Change Review
- **Correctness & Edge Cases:**
  - Empty, `null`/`None`, malformed, or boundary inputs handled explicitly.
  - No off-by-one loops, unhandled exceptions, or silent failure paths.
  - Return types and side effects match caller expectations.
- **Security:**
  - No hardcoded secrets, tokens, or PII in code, tests, or logs.
  - External/untrusted inputs validated before shell, SQL, file-path, or outbound calls.
  - Allow-lists and strict schemas enforced on sensitive operations.
- **Convention Compliance:**
  - Cross-check every changed file against `coding-convention.md` (SRP, KISS, DRY, YAGNI, naming, function size, magic values, tests).

## 2. Coding Convention File Audit
Use when reviewing `coding-convention.md` itself:
- **Clarity & Actionability:** Every rule can be objectively checked during a PR review (avoid vague advice like "write clean code").
- **Consistency:** No conflicting rules across sections.
- **Coverage:** Includes principles, naming/structure, error handling, security, and verification/testing.
- **Conciseness:** Rules stay short and scannable so reviewers actually apply them.

## 3. Severity Rubric
- **Critical:** Confirmed bug, crash, data loss, or security vulnerability → **Request Changes**.
- **Convention Violation:** Clear break of a rule in `coding-convention.md` → **Request Changes** if recurring or risky, otherwise note clearly.
- **Suggestion:** Minor clarity or readability improvement → does not block approval.
