# Plan: Concurrent L3 Roadmap & AI Factory Build

> **Priority:** Complete 100% of [roadmap.md](file:///Users/mac/Documents/Code/Projects/PhuocDD4-L3-Learning/roadmap.md) first, while concurrently building the **AI Factory Core** from [PROJECT_IDEA.md](file:///Users/mac/Documents/Code/Projects/PhuocDD4-L3-Learning/PROJECT_IDEA.md) (MVP scope: **Idea → PRD → User Stories + AC → Test Cases** + `RunnerAdapter` architecture).
> Remaining platform layers (Web UI, Auth/RBAC, Dashboards, Dev/QA Sandboxes, Enterprise) are built **after** the roadmap is complete.

---

## 1. Core Strategy: One Codebase, Two Views

Instead of writing throwaway toy exercises and rebuilding the project later, every roadmap exercise produces a **real AI Factory module**.

```text
PhuocDD4-L3-Learning/
├── ai-factory/                  # Actual AI Factory Core codebase (Python + MCP + Skills)
│   ├── skills/                  # Phase 1 (S03–S07): Digital worker skills & scripts
│   ├── mcp_servers/             # Phase 2 (T01–T03): Artifact/Ticket MCP server & policy
│   ├── rag/                     # Phase 3 (R01–R02): Ingestion, retrieval, groundedness evals
│   ├── harness/                 # Phase 4 (H01–H02, A01–A08): Loop, RunnerAdapter, hooks, traces, evals
│   ├── orchestrator/            # Phase 5 (M01–M03, O01–O03): Multi-agent contracts, router, retries, critic
│   ├── workflows/               # Phase 6 (W01–W03): End-to-end SDLC pipeline + CLI/API entrypoint
│   └── platform/                # Phase 7+ (Post-roadmap): FastAPI BFF, Next.js UI, Auth, Runner VM daemon
├── 1. Prompting/                # ✅ Done (P01–P03)
├── 2. Skill/                    # Submission dossiers (README + logs + eval tables linking into ai-factory/skills/)
├── 3. Tool-MCP/                 # Submission dossiers for T01–T03
├── 4. RAG/                      # Submission dossiers for R01–R02
├── 5. Harness-Agent/            # Submission dossiers for H01–H02, A01–A08
├── 6. MultiAgent-Orchestrator/  # Submission dossiers for M01–M03, O01–O03
└── 7. Workflow/                 # Submission dossiers for W01–W03
```

**Working rules:**
1. **Roadmap-first gating:** Do not start the next phase until every checkpoint deliverable ("Cần nộp") and acceptance criterion ("Tiêu chí") in the current phase is complete and logged in its submission folder.
2. **Backend abstraction early:** Wrap model/CLI execution behind `RunnerAdapter` (`GeminiCliRunner` for VM/local CLI, `ApiRunner` for API keys) so Phases 1–6 stay decoupled from deployment choices in Section 14 of `PROJECT_IDEA.md`.
3. **Document workflows first:** Phases 1–6 target the low-risk MVP pipeline (**Discovery → BA → QC**). Code execution sandboxes and Web UI wait until Phase 7+.

---

## 2. Roadmap ↔ AI Factory Traceability Matrix

| Phase | Roadmap Items | Checkpoints | AI Factory Component Built |
|---|---|---|---|
| **Done** | `P01`, `P02`, `P03` | 3/3 ✅ | Base structured prompting, few-shot classification, injection validation |
| **Phase 1** | `S04`, `S06`, `S05`, `S03`, `S07` | 2 (`S05`, `S07`) | Declarative Digital Worker Skills (`ba-story-factory`, `qc-test-case-gen`) + validation scripts + lifecycle |
| **Phase 2** | `T01`, `T02`, `T03` | 3 | MCP Tool Schemas, Artifact/Ticket MCP Server, Least-Privilege Policy Layer |
| **Phase 3** | `R01`, `R02` | 2 | Project Knowledge Base RAG Pipeline (citations) + Groundedness/Recall Eval Suite |
| **Phase 4A** | `H01`, `H02`, `A01`, `A02`, `A04` | 5 | Agent Harness, Skill Loader, `RunnerAdapter`, Bounded Loop, Checkpoint/Resume State |
| **Phase 4B** | `A05`, `A06`, `A07`, `A08`, `A03` | 5 | Context Compaction, Code Guardrails & HITL Hooks, Subagents, Trace/Failure Taxonomy, `pass^k` Evals |
| **Phase 5A** | `M01`, `M02`, `M03` | 3 | Parallel Isolated Workers, Delegation Contracts, Evidence-Based Conflict Reconciliation |
| **Phase 5B** | `O01`, `O02`, `O03` | 3 | Factory Orchestrator (Router → Workers), Retry/Budget Engine, Critic/Aggregator Loop |
| **Phase 6** | `W01`, `W02`, `W03` | 3 | Shipped AI Factory Core MVP (`Idea → PRD → Stories → Test Cases`) with SLOs, Runbook, Kill Switch |
| **Phase 7–9** | *(Post-roadmap)* | — | Web UI (Next.js), FastAPI BFF, Auth/RBAC, Postgres/pgvector, VM Runner Daemon, Dev/QA Sandboxes |

**Total roadmap coverage:** 3 done + 29 remaining = **32/32 items** (all 26 checkpoints covered).

---

## 3. Concurrent Roadmap + AI Factory Core Phases

```mermaid
flowchart LR
    P0["Done: P01-P03"] --> P1["Phase 1: Skills (S03-S07)"]
    P1 --> P2["Phase 2: Tool & MCP (T01-T03)"]
    P2 --> P3["Phase 3: RAG (R01-R02)"]
    P3 --> P4A["Phase 4A: Harness & Loop (H01-H02, A01-A02, A04)"]
    P4A --> P4B["Phase 4B: Safety, Subagents & Evals (A03, A05-A08)"]
    P4B --> P5A["Phase 5A: Multi-Agent (M01-M03)"]
    P5A --> P5B["Phase 5B: Orchestrator (O01-O03)"]
    P5B --> P6["Phase 6: Shipped Core MVP (W01-W03)"]
    P6 --> P7["Phase 7+: Platform Web UI, Auth, Sandboxes"]
```

---

### Phase 1: Digital Worker Skills & Lifecycle (`S03`–`S07`)

**AI Factory Goal:** Build the first two declarative Digital Worker skills (`ba-story-factory` and `qc-test-case-gen`) with deterministic validation scripts and versioned governance.

*Recommended execution order inside Phase 1: `S04` → `S06` → `S05` → `S03` → `S07` (author → script/permissions → test → release via PR).*

- [x] **S04 — Description & trigger engineering**
  - **Build:** Trigger descriptions for `ba-story-factory` (PRD → User Stories + Gherkin AC) and `qc-test-case-gen` (Stories → Test Cases), with explicit "when to use / when NOT to use" boundaries so they do not misfire on general SDLC theory questions.
  - **Deliverable (`2. Skill/S04...`):** `SKILL.md` frontmatter + trigger test log proving silence on irrelevant prompts.
- [ ] **S06 — Skill instructions: workflows & feedback loops**
  - **Build:** Step-by-step `SKILL.md` workflow for `qc-test-case-gen` (parse AC → generate positive/negative/boundary cases → validate schema & traceability → bounded self-fix loop, max 3 iterations).
  - **Deliverable (`2. Skill/S06...`):** `SKILL.md` + execution log showing at least one self-correction loop hitting a decision point and converging within limit.
- [ ] **S05 — Skill runtime: tools, scripts & permissions** *(Checkpoint — mentor review)*
  - **Build:** Deterministic Python scripts (`validate_artifact.py`, `export_test_cases.py`) invoked by the skill instead of letting the LLM improvise file writes/schema checks, plus an explicit permission table.
  - **Deliverable (`2. Skill/S05...`):** Link to skill + scripts + permission matrix (which tool/permission, why required, why destructive ops are locked in fixed scripts).
- [ ] **S03 — Skill testing & safety**
  - **Build:** Evaluation suite for the skills: baseline (no skill) vs with-skill quality comparison, should-trigger vs should-not-trigger cases, and invalid-input/invalid-target rejection tests (e.g., rejecting unknown stage/environment).
  - **Deliverable (`2. Skill/S03...`):** Test suite + before/after comparison table + script/dependency review notes.
- [ ] **S07 — Skill distribution & lifecycle** *(Checkpoint — mentor review)*
  - **Build:** Skill registry metadata (owner, semver version, deprecation policy, `CHANGELOG.md`) and a version-bump PR updating a skill with attached eval results.
  - **Deliverable (`2. Skill/S07...`):** PR link with changelog + before/after eval table.

---

### Phase 2: Tool Schemas, MCP Server & Permissions (`T01`–`T03`)

**AI Factory Goal:** Build the **Artifact & Ticket MCP Server** and the **MCP Policy/Permission Layer** so digital workers access project artifacts and tickets safely without credential leakage.

- [ ] **T01 — Tool schemas** *(Checkpoint — mentor review)*
  - **Build:** Strict Pydantic/JSON-Schema tool definitions for AI Factory (`get_artifact`, `list_stories`, `create_draft_ticket`) with host-side validation returning structured `is_error` + actionable correction messages on invalid args.
  - **Deliverable (`3. Tool-MCP/T01`):** Tool schema code + logs of one valid call and one `is_error` self-correctable failure.
- [ ] **T02 — MCP architecture** *(Checkpoint — mentor review)*
  - **Build:** Working **AI Factory Artifact/Issue MCP Server** exposing `tools` (search/read artifacts & issues), `resources` (versioned PRD/story URIs), and `prompts` (worker templates). Document stdio (local/sandbox) vs Streamable HTTP (remote gateway) trade-offs.
  - **Deliverable (`3. Tool-MCP/T02`):** MCP server repo code + screenshot/recording of an MCP client calling it + architecture notes.
- [ ] **T03 — MCP permissions** *(Checkpoint — mentor review)*
  - **Build:** Policy wrapper / MCP Gateway rules implementing least-privilege `allow / ask / deny` per worker role (e.g., BA Agent read-only on repo, denied `delete_artifact` / `shell`), with token/secret scrubbing in traces.
  - **Deliverable (`3. Tool-MCP/T03`):** Policy config + test log showing denied call + trace verification proving zero leaked credentials.
- [ ] **Module Gate (Tool & MCP):** Tool/parameter selection accuracy meets threshold on labeled set, permission-denial tests pass, zero credentials in traces.

---

### Phase 3: Project Knowledge Base & Grounded RAG (`R01`–`R02`)

**AI Factory Goal:** Build the **RAG Service** that feeds project docs (meeting notes, briefs, existing PRDs, org standards) as cited context packs to Discovery, BA, and QC workers.

- [ ] **R01 — Retrieval pipeline** *(Checkpoint — mentor review)*
  - **Build:** Ingestion pipeline (parse Markdown/PDF/DOCX → heading-aware chunking → source metadata `doc_id, section, version, acl` → hybrid/vector index → top-k retrieval) + cited answer generator.
  - **Deliverable (`4. RAG/R01`):** Pipeline code + 3 sample answers with exact source citations and bounded top-k context.
- [ ] **R02 — Groundedness evaluation** *(Checkpoint — mentor review)*
  - **Build:** Golden Q&A dataset over a sample project knowledge base, evaluating retrieval (`recall@k`) and generation (faithfulness/groundedness) separately, including unanswerable questions where the system must abstain ("không tìm thấy").
  - **Deliverable (`4. RAG/R02`):** Eval dataset + scoring script + `recall@k` & groundedness report including unanswerable test results.

---

### Phase 4: Agent Harness & Core Agent Runtime (`H01`–`H02`, `A01`–`A08`)

**AI Factory Goal:** Build the **Agent Harness Runtime**, `RunnerAdapter` abstraction (Section 14.5), checkpoint/resume engine, code-enforced guardrails, observability traces, and `pass^k` evals.

#### Phase 4A: Harness Basics, Runtime & Loop (`H01`, `H02`, `A04`, `A01`, `A02`)

- [ ] **H01 — Agent harness basics** *(Checkpoint — mentor review)*
  - **Build:** Architecture map of the AI Factory Harness (model proposals vs harness execution: loop, tools, context, permissions, limits, tracing) + permission/limit configuration tested on an existing CLI harness (validating the `GeminiCliRunner` path from Section 14).
  - **Deliverable (`5. Harness-Agent/H01`):** Harness diagram/notes + tested permission & limit config.
- [ ] **H02 — Running skills inside a harness** *(Checkpoint — mentor review)*
  - **Build:** Skill loader integration inside the harness with structured logging for the 3 loading levels (metadata discovery → trigger selection → full body/script load) to debug misfires.
  - **Deliverable (`5. Harness-Agent/H02`):** Explanation of 3 loading levels + execution log tracing discovery, selection, and loading of an AI Factory skill.
- [ ] **A04 — Agent runtime & tool belt** *(Checkpoint — mentor review)*
  - **Build:** `RunnerAdapter` interface (`GeminiCliRunner` vs custom Python `ApiRunner` loop) with rationale, minimal read-only default tool belt per worker, and strict **Plan Mode vs Execute Mode** split for risky actions.
  - **Deliverable (`5. Harness-Agent/A04`):** Runtime config + worker tool belts + build-vs-harness decision note.
- [ ] **A01 — Agent loop** *(Checkpoint — mentor review)*
  - **Build:** Core agent loop (`observe → plan → tool call → evaluate → stop`) with hard caps on turns, tokens, and wall-clock time, plus explicit `StopReason` enum (`COMPLETED`, `MAX_TURNS`, `TOKEN_BUDGET`, `TIMEOUT`, `GUARDRAIL_BLOCK`, `ERROR`) — zero silent failures.
  - **Deliverable (`5. Harness-Agent/A01`):** Agent loop code + log showing a clean stop at a configured limit.
- [ ] **A02 — Planning & state** *(Checkpoint — mentor review)*
  - **Build:** File-backed run state & step checklist (`run_state.json`, `plan.md`) persisted after every step so a worker run can pause (crash or Human Gate) and resume cleanly from the last checkpoint.
  - **Deliverable (`5. Harness-Agent/A02`):** Plan/state files + log demonstrating mid-run interruption and successful checkpoint resume.

#### Phase 4B: Context, Guardrails, Subagents, Observability & Evals (`A05`, `A06`, `A07`, `A08`, `A03`)

- [ ] **A05 — Context engineering & memory** *(Checkpoint — mentor review)*
  - **Build:** Context assembler that loads artifacts lazily by reference, prunes/summarizes stale tool outputs, and persists approved decisions into project artifact files rather than chat history.
  - **Deliverable (`5. Harness-Agent/A05`):** Before/after token count logs + compaction implementation.
- [ ] **A06 — Guardrails: hooks, permissions & HITL** *(Checkpoint — mentor review)*
  - **Build:** Code-enforced pre/post-tool hooks (independent of prompts): block destructive commands/path traversal, mark retrieved/uploaded content as untrusted (taint tracking from Section 6.3), and require explicit human approval for irreversible actions (e.g., publishing tickets/PRs).
  - **Deliverable (`5. Harness-Agent/A06`):** Hook/policy code + log of a blocked destructive/unauthorized action + HITL gate log.
- [ ] **A07 — Subagents** *(Checkpoint — mentor review)*
  - **Build:** Narrow, isolated subagent definitions (e.g., `doc-gap-analyzer`, `ac-validator`) with minimal read-only tools and strict JSON output schemas, executing in parallel only for independent inputs.
  - **Deliverable (`5. Harness-Agent/A07`):** Subagent specs + delegation log and structured outputs.
- [ ] **A08 — Observability & failure modes** *(Checkpoint — mentor review)*
  - **Build:** Structured trace logger assigning a `trace_id` to every run/stage/step (recording tools, tokens/quota units, latency, stop reason) + failure taxonomy where every observed failure becomes a regression test case.
  - **Deliverable (`5. Harness-Agent/A08`):** Multi-run trace logs + failure taxonomy table linked to regression eval cases.
- [ ] **A03 — Agent evaluation** *(Checkpoint — mentor review)*
  - **Build:** Worker evaluation suite (Discovery, BA, QC tasks) scoring **task outcome** and **safety/policy compliance** separately, reporting both `pass@k` and `pass^k`.
  - **Deliverable (`5. Harness-Agent/A03`):** Eval task suite + grader + results table with `pass@k` and `pass^k`.
- [ ] **Module Gate (Core Agent):** Target `pass^k` met, regression suite green, zero unapproved irreversible actions, cost/latency within budget.

---

### Phase 5: Multi-Agent Collaboration & Factory Orchestrator (`M01`–`M03`, `O01`–`O03`)

**AI Factory Goal:** Turn isolated digital workers into a coordinated **AI Factory Orchestrator** with formal delegation contracts, conflict resolution, retries/budgets, and critic loops.

#### Phase 5A: Multi-Agent Patterns (`M01`–`M03`)

- [ ] **M01 — Agent multiplexing** *(Checkpoint — mentor review)*
  - **Build:** Run 2–4 parallel agent sessions in isolated git worktrees/branches on non-overlapping files (e.g., BA generating PRD/Stories, QC generating Test Plan, Doc agent writing Glossary) and merge cleanly.
  - **Deliverable (`6. MultiAgent-Orchestrator/M01`):** Links to separate branches/worktrees + merged result passing shared checks.
- [ ] **M02 — Delegation contracts** *(Checkpoint — mentor review)*
  - **Build:** Typed `DelegationContract` schema (goal, scope, input artifact URIs, allowed tools, output schema, stop conditions) used by the Orchestrator when dispatching any Digital Worker, requiring evidence/citations in the worker's response.
  - **Deliverable (`6. MultiAgent-Orchestrator/M02`):** Delegation contract + worker output with evidence.
- [ ] **M03 — Result reconciliation** *(Checkpoint — mentor review)*
  - **Build:** Integrator pattern resolving conflicting parallel worker outputs (e.g., BA story AC vs QC edge-case/API contract mismatch) using deterministic tests/evidence and recording the decision rationale.
  - **Deliverable (`6. MultiAgent-Orchestrator/M03`):** Two conflicting outputs + final reconciled artifact + evidence/rationale log.
- [ ] **Module Gate (Multi-agent):** Merged output passes shared test suite; quality gain justifies token/review overhead.

#### Phase 5B: Factory Orchestrator (`O01`–`O03`)

- [ ] **O01 — Routing & worker orchestration** *(Checkpoint — mentor review)*
  - **Build:** Benchmark a simple rule/LLM router first, then build the **Factory Orchestrator** dispatching tasks to Discovery, BA, and QC workers with a hard concurrency/worker cap and synthesis step.
  - **Deliverable (`6. MultiAgent-Orchestrator/O01`):** Simple router baseline vs Orchestrator code + multi-worker dispatch log.
- [ ] **O02 — Retries & budgets** *(Checkpoint — mentor review)*
  - **Build:** Resilience layer classifying transient errors (rate limit, timeout → bounded exponential backoff retry, idempotent so side effects never duplicate) vs permanent errors (schema/auth → fail fast), plus per-run budget cap returning best-effort partial artifact + status on exhaustion.
  - **Deliverable (`6. MultiAgent-Orchestrator/O02`):** Retry/budget handler code + fault-injection log showing safe recovery and budget-exhaustion behavior.
- [ ] **O03 — Evaluator & aggregation** *(Checkpoint — mentor review)*
  - **Build:** Aggregator + Critic loop that combines worker outputs strictly grounded in worker evidence (no fabricated claims) and runs a bounded review-and-revise loop (max iterations).
  - **Deliverable (`6. MultiAgent-Orchestrator/O03`):** Aggregator + rubric code + before/after revision example.

---

### Phase 6: End-to-End AI Factory Core MVP (`W01`–`W03`)

**AI Factory Goal:** Ship the runnable **AI Factory Core MVP** ("Idea → PRD → User Stories + AC → Test Cases") end-to-end via CLI/API, completing 100% of `roadmap.md`.

- [ ] **W01 — Prompt chaining & routing** *(Checkpoint — mentor review)*
  - **Build:** Sequential SDLC pipeline (`Intake → PRD → User Stories → Test Cases`) with intermediate schema/quality gates that halt immediately on invalid stage output, plus a fallback intake branch for ambiguous user ideas.
  - **Deliverable (`7. Workflow/W01`):** Pipeline code + log showing an intentional halt at an intermediate stage on invalid output + fallback routing test.
- [ ] **W02 — Parallel & evaluator workflows** *(Checkpoint — mentor review)*
  - **Build:** Parallel post-PRD review workflow (e.g., QC Test Case Generation + Security/Gap Review running concurrently with per-branch timeouts), merged via rubric-based cross-checking rather than blind concatenation.
  - **Deliverable (`7. Workflow/W02`):** Parallel workflow + rubric + reconciled output artifact.
- [ ] **W03 — Shipped GenAI solution** *(Checkpoint — mentor review)*
  - **Build:** End-to-end runnable **AI Factory Core MVP** (CLI + minimal FastAPI endpoint) executing the 3 MVP templates (*Idea → PRD*, *Notes → User Stories + AC*, *Stories → Test Cases*) with pinned model/CLI versions, artifact export (MD/JSON/CSV), trace monitoring, runbook, kill switch, rollback procedure, and user feedback capture.
  - **Deliverable (`7. Workflow/W03`):** Live runnable solution + monitoring setup + runbook + rollback & kill-switch guide + feedback log.
- [ ] **Module Gate (Workflow — Production Readiness Review):** Eval suite green, latency & cost/quota SLOs documented, monitoring active, runbook + kill switch + pinned model + security review complete.

> 🎉 **Milestone:** `roadmap.md` is **100% complete** and the entire **AI Factory Core** (Skills, MCP, RAG, Harness, Guardrails, Orchestrator, Workflows, Evals) is built and verified.

---

## 4. Post-Roadmap Phases: Remaining AI Factory Platform Components

Only begin these phases after Phase 6 is signed off. Resolve the open decisions in Section 5 before starting Phase 7.

### Phase 7: Platform Shell & MVP Web App (Section 10 Phase 0–1 & Section 14.6)
- **Auth & RBAC:** OIDC login + Org / Workspace / Project model + roles (`Admin`, `Non-Tech`, `BA`, `Dev`, `QC`, `Viewer`).
- **Data & Storage:** Postgres (+pgvector, job queue, usage/quota tables, artifact lineage) + MinIO/S3 artifact storage.
- **Runner VM Daemon:** Pull-based worker polling the Postgres job queue, provisioning isolated per-job Docker workspaces, executing `GeminiCliRunner`, uploading versioned artifacts, and recording proxy usage metrics (quota units, wall time, tokens when available).
- **Web App (Next.js + Tailwind + shadcn/ui):**
  - Role-based Workflow Template picker & guided Intake chat.
  - Pre-run quota/cost estimate & approval screen.
  - **Human Gate UI:** diffable artifact viewer, approve / request-changes loop.
  - Artifact export (MD, DOCX, CSV) + Jira MCP sync.
  - Usage & Quota dashboards (User, Run detail, Admin).

### Phase 8: Developer Workflows (Section 10 Phase 2)
- Isolated execution sandboxes (Docker + gVisor / E2B) with egress allow-list.
- GitHub/GitLab MCP server + Code RAG (AST chunking + symbol/dependency graph).
- Architect, Coder, and Reviewer digital workers delivering feature branches, unit tests, SAST checks, and PRs.

### Phase 9: QA Automation, Prototypes & Production Scale (Section 10 Phases 3–4)
- Playwright QA agent + automated test execution reports + Non-Tech clickable prototype preview deployments.
- Production `ApiRunner` backend: re-introduce **LiteLLM Proxy** (exact token metering, multi-provider routing, hard dollar budgets) and **Temporal** (long-lived durable workflows) alongside **Langfuse**.
- Enterprise features: SAML, custom worker builder, platform-as-MCP-server, chargeback.

---

## 5. Open Decisions (Resolve Before Phase 7 — Do Not Block Phases 1–6)

From `PROJECT_IDEA.md` Sections 13 & 14.7:
1. **Deployment & Tenancy:** Internal single-org tool vs multi-tenant SaaS?
2. **Gemini Account ToS & Runner VM:** Confirm account type (personal Pro vs Workspace/business), VM specs, concurrency limit, and session re-login alert flow before multi-user rollout.
3. **Integrations Priority:** Jira vs Azure DevOps, GitHub vs GitLab, Confluence vs Notion?
4. **Non-Tech Output Depth:** Clickable HTML prototype only vs deployable apps?
