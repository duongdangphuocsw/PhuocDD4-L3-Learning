# AI Factory — Digital Workers Platform

> A web platform where non-technical users, Business Analysts (BAs), Developers, and QC engineers build software projects by running **role-based SDLC workflows** with a team of **AI digital workers**. Every run is governed, traceable, budgeted, and ends in **downloadable artifacts** (documents, code, tests, deployments).

---

## 1. Problem & Vision

| Problem | Today | AI Factory |
|---|---|---|
| Non-tech users can't turn ideas into software | They depend on BA/Dev time | Chat-guided intake → spec → working prototype |
| BAs spend most time writing docs | Manual BRD/user stories | Workers draft; BA reviews and approves |
| Devs repeat boilerplate | Manual scaffolding, CRUD, docs | Workers code inside a sandbox; Dev reviews PRs |
| QC writes tests by hand from vague specs | Manual test cases | Workers generate test cases and E2E scripts from the approved spec |
| AI usage cost is invisible | No per-user attribution | Per-user / per-project / per-run token and cost tracking with budgets |

**Vision:** an "assembly line" where **AI does the work and humans approve each stage**. It is not one chatbot. It is a set of specialized workers linked by artifacts.

---

## 2. Workflow Analysis

### 2.1 Original workflow
```
User → Login → Web → System → AI Factory → Output (artifacts delivery)
```

### 2.2 Problems with it (to fix)
1. **Linear, single-shot.** Real SDLC work is iterative. There's no clarify, review, or rework loop.
2. **No intake / scoping step.** Vague prompts produce poor output and waste tokens. Non-tech users especially need guided questions.
3. **No human gates.** Fully autonomous output with no approval is risky (wrong requirements, insecure code).
4. **No project context.** Without a knowledge base (RAG over docs, repo, past artifacts), every run starts from zero.
5. **No cost control before running.** Token cost is tracked *after* the run but never estimated or capped *before* it.
6. **"System" is a black box.** It needs to be split into auth, orchestration, harness, LLM gateway, tools (MCP), and storage.
7. **Output is a dead end.** Artifacts should feed the next stage (spec → code → tests) and get versioned.

### 2.3 Improved workflow

```mermaid
flowchart TD
    A["User"] --> B["Login (SSO / OAuth, RBAC)"]
    B --> C["Workspace & Project selection"]
    C --> D["Choose Workflow Template by role"]
    D --> E["Intake Agent: guided Q&A + upload docs"]
    E --> F["Context Build: RAG index of project knowledge"]
    F --> G["Plan + Cost Estimate"]
    G --> H{"User approves plan & budget?"}
    H -- No --> E
    H -- Yes --> I["Orchestrator runs Digital Workers"]
    I --> J["Harness: tools via MCP, sandbox, guardrails"]
    J --> K["Stage Artifact produced"]
    K --> L{"Human Gate: approve / request changes"}
    L -- Changes --> I
    L -- Approve --> M{"More stages?"}
    M -- Yes --> I
    M -- No --> N["Artifact Delivery: download, Git PR, Jira, Confluence, deploy preview"]
    N --> O["Feedback + Evals + Usage/Cost report"]
    O --> F
```

**Key improvements:** guided intake, RAG context, cost estimate before running, human-in-the-loop gates, artifacts that chain between stages, and a feedback loop back into the knowledge base.

---

## 3. Personas & Their SDLC Workflows

Each role gets **Workflow Templates** ("recipes"). A template is a DAG of stages. Each stage has an assigned worker, an input artifact, an output artifact, and a gate.

### 3.1 Non-Tech User (Business owner, PM, Ops staff)
**Goal:** idea → working prototype without writing code.

| # | Stage | Worker | Output artifact | Gate |
|---|---|---|---|---|
| 1 | Idea intake (guided chat, voice, sketches) | Discovery Agent | Idea Brief | User |
| 2 | Requirements | BA Agent | Lightweight PRD + user stories | User |
| 3 | UX | Designer Agent | Wireframes / clickable mockup (HTML) | User |
| 4 | Build | Fullstack Agent | Prototype app (template stack) | Auto (tests) |
| 5 | Verify | QA Agent | Smoke test report | Auto |
| 6 | Deliver | Release Agent | Live preview URL + ZIP + user guide | User |

UX rules: no jargon, use templates ("Booking app", "Internal dashboard", "Landing page"), and show progress and cost in plain language.

### 3.2 Business Analyst
**Goal:** faster, higher-quality requirements.

| Template | Input | Output |
|---|---|---|
| BRD/SRS generation | Meeting notes, transcripts, existing docs | BRD, SRS, glossary |
| User story factory | Feature brief | Epics → stories with INVEST check + Gherkin acceptance criteria |
| Process modeling | Process description | BPMN / Mermaid flow, As-Is / To-Be |
| Gap & impact analysis | New requirement + RAG over current system | Impact matrix, risks, affected modules |
| Requirement traceability | Stories + tests + code | Requirements Traceability Matrix (RTM) |
| Sync | Approved stories | Jira/Azure DevOps tickets via MCP |

### 3.3 Developer
**Goal:** go from approved spec to reviewed code.

| Template | Output |
|---|---|
| Architecture design | ADRs, C4 diagrams, OpenAPI contract, DB schema |
| Scaffold project | Repo from approved stack template + CI config |
| Story → code | Feature branch + PR with diff, unit tests, changelog |
| Code review | Review comments (security, performance, style) |
| Refactor / migrate | Refactor plan + PRs (e.g., framework upgrade) |
| Bug fix | Root-cause analysis + fix PR from issue/log |
| Docs | README, API docs, onboarding guide |

### 3.4 QC / QA Engineer
**Goal:** test coverage driven by requirements.

| Template | Output |
|---|---|
| Test plan | Test strategy, scope, risk-based priorities |
| Test case generation | Test cases from acceptance criteria (positive, negative, boundary) |
| Test automation | Playwright / API test scripts committed to the repo |
| Exploratory run | Browser agent walkthrough report with screenshots |
| Test data | Synthetic, PII-free datasets |
| Bug report | Reproducible bug tickets (steps, expected/actual, evidence) |
| Regression analysis | Impacted test set from code diff |

### 3.5 Admin / Org Owner
User and role management, model allow-list, budgets per team/user, MCP connector approval, audit log, usage and cost dashboards.

### 3.6 Cross-role "Full SDLC" pipeline
```mermaid
flowchart LR
    NT["Non-Tech: Idea Brief"] --> BA["BA: PRD + Stories + AC"]
    BA --> DEV["Dev: Architecture + Code PR"]
    BA --> QC["QC: Test Cases"]
    DEV --> QC2["QC: Automated tests run on PR"]
    QC --> QC2
    QC2 --> REL["Release: Preview deploy + Release notes"]
```
Artifacts are linked: **Story ID ↔ Test case ID ↔ Commit/PR**, which gives traceability for free.

---

## 4. Digital Workers Catalog

| Worker | Responsibility | Typical tools (MCP) |
|---|---|---|
| Discovery Agent | Clarifying Q&A, scope, constraints | RAG search, file reader |
| BA Agent | PRD, stories, AC, process diagrams | RAG, Jira, Confluence |
| Architect Agent | ADR, C4, API contract, schema | RAG over repo, diagram renderer |
| Designer Agent | Wireframes, UI mockups | Figma (read), HTML renderer |
| Coder Agent(s) | Frontend/backend code, unit tests | Git, filesystem (sandbox), shell (sandbox) |
| Reviewer Agent | Code review, security review | Git diff, SAST scanner |
| QA Agent | Test cases, automation, execution | Playwright, test runner |
| Release Agent | Build, preview deploy, release notes | CI/CD, container registry |
| Doc Agent | User guide, API docs | Filesystem, renderer |

Each worker is defined **declaratively** (versioned YAML/JSON): system prompt, allowed tools, model tier, max tokens/cost, output schema, eval suite. Workers are configured, not hard-coded.

---

## 5. System Architecture

```mermaid
flowchart TB
    subgraph Client
        UI["Web App (Next.js)"]
    end
    subgraph Edge
        AUTH["Auth (OIDC/SSO) + RBAC"]
        API["API Gateway / BFF"]
    end
    subgraph Core
        PROJ["Project & Artifact Service"]
        ORCH["Workflow Orchestrator (durable)"]
        HARN["Agent Harness Runtime"]
        GUARD["Guardrails / Policy Engine"]
    end
    subgraph AI
        LLMGW["LLM Gateway (routing, budgets, metering)"]
        RAG["RAG Service (ingest, hybrid search, rerank)"]
        MCPGW["MCP Gateway (tool registry, authz, audit)"]
    end
    subgraph Execution
        SBX["Sandboxes (container / microVM)"]
        MCPS["MCP Servers: Git, Jira, Confluence, Figma, Playwright, FS"]
    end
    subgraph Data
        PG["Postgres + pgvector"]
        OBJ["Object Storage (artifacts)"]
        REDIS["Redis (queues, cache)"]
        OBS["Observability (traces, cost, evals)"]
    end
    UI --> AUTH --> API
    API --> PROJ
    API --> ORCH
    ORCH --> HARN
    HARN --> GUARD
    HARN --> LLMGW
    HARN --> RAG
    HARN --> MCPGW --> MCPS
    MCPS --> SBX
    LLMGW --> OBS
    HARN --> OBS
    PROJ --> PG
    PROJ --> OBJ
    RAG --> PG
    ORCH --> REDIS
```

### Component responsibilities (one per service)
- **Auth/RBAC:** identity, roles (Non-Tech, BA, Dev, QC, Admin), workspace membership.
- **Project & Artifact Service:** projects, artifact versioning, lineage (which run produced which artifact from which inputs).
- **Orchestrator:** executes template DAGs and persists state, so runs survive crashes and can pause for human gates for hours or days.
- **Agent Harness:** the agent loop (plan → act → observe), context assembly, tool dispatch, retries, step/token limits, checkpoints.
- **Guardrails/Policy:** input/output filtering, injection detection, PII redaction, tool-call authorization.
- **LLM Gateway:** single egress to all model providers. Handles model routing, fallback, caching, rate limits, **token metering and budget enforcement**.
- **RAG Service:** document ingestion, chunking, embeddings, hybrid retrieval, reranking, ACL filtering.
- **MCP Gateway:** registry of approved MCP servers, per-user OAuth scoping, per-call authorization, audit.
- **Sandboxes:** isolated execution for code/shell/browser with no host access and an egress allow-list.

---

## 6. AI Engineering Technicalities

### 6.1 RAG (Retrieval-Augmented Generation)
- **Sources:** uploaded docs (PDF, DOCX, XLSX), meeting transcripts, Confluence/Notion, Git repos, past approved artifacts, org standards (coding conventions, templates).
- **Ingestion pipeline:** parse → clean → **structure-aware chunking** (headings for docs, AST/function-level for code) → metadata (project, source, ACL, version) → embeddings → pgvector.
- **Retrieval:** hybrid search (BM25 + vector) → reranker → top-k with **citations** shown in artifacts.
- **Code RAG:** symbol index + dependency graph, so the Coder Agent pulls related files instead of only similar text.
- **Security:** ACL filtering at query time (a user only retrieves what they can access); retrieved content is tagged **untrusted** (see 6.3).
- **Quality:** retrieval evals (recall@k, faithfulness, citation accuracy) on a golden question set per project.

### 6.2 Prompt & Context Engineering
- Versioned prompt templates per worker (stored in the DB, A/B testable, rolled back like code).
- **Structured outputs:** JSON Schema / Pydantic validation for every artifact, with an auto-repair retry on schema failure.
- Context budget management: summarization/compaction of long histories, artifact references instead of full text, prompt caching for static system prompts (big cost saver).
- Model tiering: cheap/fast model for classification, routing, and summaries; strong model for architecture and code.

### 6.3 Prompt Injection Defense (defense-in-depth)
Assume **the model can be manipulated**. Enforce security outside the LLM.

| Layer | Control |
|---|---|
| Input | Injection classifier on user input and on **retrieved/tool content** (indirect injection via docs, web pages, tickets, code comments) |
| Context separation | Untrusted content wrapped in tagged delimiters, never merged into system instructions; spotlighting/data-marking |
| Taint tracking | Content from untrusted sources marks the run as tainted. Tainted runs cannot call high-risk tools (push, deploy, send, delete) without human approval |
| Tool authorization | Every tool call is checked by the policy engine against **user permissions** (not agent permissions), with argument validation (path traversal, URL allow-list, SQL patterns) |
| Least privilege | Short-lived, task-scoped credentials per run; read-only by default |
| Sandbox | Code and browser run in isolated containers/microVMs with egress allow-list and no secrets mounted |
| Output | Secret/PII scanners, SAST on generated code, markdown/link sanitization (blocks data exfiltration via image URLs) |
| HITL | High-blast-radius actions require explicit approval |
| Red-team | Continuous injection test suite in CI (OWASP LLM Top 10 scenarios) |

### 6.4 MCP (Model Context Protocol)
- All external tools are exposed as **MCP servers** behind an **MCP Gateway**:
  - **Registry:** only admin-approved servers, with pinned versions and tool schemas (prevents tool poisoning or schema changes at runtime).
  - **Per-user OAuth:** tool calls run with the *requesting user's* scopes, which prevents confused-deputy problems.
  - **Per-worker tool allow-list:** e.g., the BA Agent cannot use the shell.
  - **Audit log** of every call (who, which worker, args, result hash).
- Starter connectors: GitHub/GitLab, Jira, Confluence, Figma (read), Playwright, filesystem (sandbox-scoped), Postgres (read-only), Slack (notify).
- The platform can also **expose itself as an MCP server**, so Devs can trigger factory workflows from their IDE agent.

### 6.5 Agent Harness
The runtime that makes agents reliable:
- **Loop control:** max steps, max tokens, max cost, wall-clock timeout per run and per stage.
- **Checkpointing:** state persisted after every step. Runs can resume after failure or after human approval.
- **Tool dispatch:** validated against schema → policy check → execute → truncate/summarize result → feed back.
- **Self-verification:** workers run their own checks (compile, lint, unit tests, schema validation) before declaring a stage done.
- **Multi-agent patterns:** supervisor → workers for pipelines, and reviewer/critic loops for quality (bounded iterations).
- **Determinism aids:** temperature control, seeded retries, recorded tool I/O so runs can be replayed for debugging.
- **Evals harness:** golden datasets per worker (e.g., "given this brief, the PRD must contain X"), with LLM-as-judge plus deterministic checks, run in CI on every prompt or model change to catch regressions.

### 6.6 Guardrails & Governance
PII redaction before LLM calls (configurable per org), content policy, data residency/model allow-list per org, immutable audit trail, and an artifact provenance label ("AI-generated, approved by X on date").

### 6.7 Observability
OpenTelemetry traces covering run → stage → agent step → LLM call / tool call, with tokens, latency, cost, and errors attached to each span. Dashboards for success rate, gate rejection rate (a quality signal), cost per artifact, and P95 latency.

---

## 7. Login, Token Usage & Cost Tracking (Requirement)

### 7.1 Authentication & Authorization
- OIDC: email/password + Google/Microsoft SSO. Enterprise SAML later.
- RBAC: `org → workspace → project`, with roles `Admin`, `Non-Tech`, `BA`, `Dev`, `QC`, `Viewer`. A role determines which templates and tools are visible.
- MFA for Admins; session management; API keys for IDE/CLI access.

### 7.2 Metering (how every token is counted)
- **All** LLM calls go through the LLM Gateway. Nothing calls providers directly.
- Each call is tagged with `org_id, user_id, project_id, run_id, stage_id, worker, model`.
- Recorded: input tokens, cached input tokens, output tokens, reasoning tokens (if any), embedding tokens, tool/sandbox minutes.
- Cost = tokens × **versioned price table** per model (prices change, so the price used is stored with each record).

### 7.3 Budgets & controls
- **Pre-run estimate:** the planner estimates a token/cost range from template history and shows it before the user approves.
- **Budgets:** per user, team, and project; daily/monthly. Soft limit (warning at 80%) and hard limit (gateway rejects).
- **Per-run cap:** the harness stops a run that exceeds its cap and asks the user to extend or abort.
- Optional internal credits/chargeback per department.

### 7.4 Usage dashboards
| View | Metrics |
|---|---|
| User | Tokens & cost today/month, by project, by workflow, remaining budget |
| Run detail | Cost per stage/worker/model, timeline, tool calls |
| Admin | Spend by team/user/model, top costly workflows, cost per approved artifact, forecast |
| Export | CSV + API for finance |

### 7.5 Core data model (simplified)
```
users(id, email, name, auth_provider, created_at)
orgs(id, name, settings)
memberships(user_id, org_id, workspace_id, role)
projects(id, workspace_id, name, kb_index_id)
workflow_templates(id, name, role, version, dag_json)
runs(id, project_id, user_id, template_id, status, budget_cap, est_cost, actual_cost)
stages(id, run_id, worker, status, input_artifact_ids, output_artifact_id, gate_status, approved_by)
artifacts(id, project_id, type, version, uri, parent_ids, created_by_run, approved_by)
llm_calls(id, run_id, stage_id, user_id, model, input_tokens, cached_tokens, output_tokens, cost, price_version, latency_ms, ts)
tool_calls(id, run_id, stage_id, mcp_server, tool, args_hash, decision, ts)
budgets(id, scope_type, scope_id, period, limit, soft_pct)
price_table(model, input_price, output_price, cached_price, valid_from)
audit_log(id, actor, action, target, ts, payload_hash)
```

---

## 8. Artifact Delivery

| Artifact type | Formats | Delivery channels |
|---|---|---|
| Documents (PRD, BRD, SRS, test plan, ADR) | Markdown, DOCX, PDF | Download, Confluence/Notion, Google Docs |
| Diagrams | Mermaid, PNG/SVG, BPMN | Embedded + download |
| Stories / test cases / bugs | JSON, CSV, XLSX | Jira / Azure DevOps sync |
| Code | Git branch / PR, ZIP | GitHub/GitLab PR |
| Tests | Playwright/pytest scripts + reports (HTML) | PR + report link |
| Prototypes | Running app | Ephemeral preview URL |

Every artifact is **versioned**, **diffable**, **linked to its sources** (lineage graph), and carries approval metadata.

---

## 9. Recommended Tech Stack

| Layer | Recommendation | Alternative | Why |
|---|---|---|---|
| Frontend | Next.js + TypeScript + Tailwind + shadcn/ui | React + Vite | SSR, auth integration, fast UI building |
| Backend API | Python FastAPI | NestJS | Best AI/agent ecosystem in Python |
| Orchestration | **Temporal** (durable workflows) + LangGraph (agent graphs inside stages) | LangGraph only | Human gates last hours or days, so durable execution is required |
| LLM Gateway | **LiteLLM Proxy** | Portkey, Kong AI Gateway | Multi-provider, per-key/user budgets, cost tracking built in |
| Observability | **Langfuse** (self-host) + OpenTelemetry | LangSmith, Arize Phoenix | Trace-level cost, prompt versioning, evals |
| Vector / DB | Postgres + pgvector | Qdrant | One DB to operate at MVP scale |
| Reranker | Cohere Rerank / bge-reranker | — | Retrieval quality |
| Queue/cache | Redis | — | — |
| Object storage | S3 / MinIO | — | Artifacts |
| Auth | Keycloak (self-host) or Clerk/Auth0 | Auth.js | OIDC/SSO/RBAC |
| Policy | OPA / Cerbos | Custom | Tool-call authorization |
| Sandbox | E2B or Docker + gVisor / Firecracker | Daytona | Safe code/browser execution |
| Guardrails | LLM Guard / Llama Guard / NeMo Guardrails + custom rules | Lakera | Injection and PII detection |
| Deploy | Docker Compose (MVP) → Kubernetes | — | — |

---

## 10. MVP Scope & Roadmap

### Phase 0: Foundations (2–3 weeks)
Auth + RBAC, org/project model, LLM Gateway with metering, basic usage dashboard, Langfuse tracing.

### Phase 1: MVP, "Idea → PRD → Stories → Test Cases" (4–6 weeks)
- Roles: **Non-Tech, BA, QC** (document artifacts only, so lower risk with no code execution).
- RAG over uploaded docs with citations.
- 3 templates: *Idea → PRD*, *Notes → User Stories + AC*, *Stories → Test Cases*.
- Human gates, artifact versioning, DOCX/MD/CSV export, Jira sync via MCP.
- Pre-run cost estimate, per-user budgets, injection guardrails on uploads.

### Phase 2: Developer workflows (6–8 weeks)
Sandboxes, Git MCP, Architect + Coder + Reviewer agents, PR delivery, SAST, code RAG.

### Phase 3: QA automation & prototypes (4–6 weeks)
Playwright agent, test execution reports, preview deployments, prototype builder for Non-Tech users.

### Phase 4: Enterprise
SAML, data residency, custom worker builder (no-code), template marketplace, platform-as-MCP-server, chargeback.

> [!NOTE]
> The MVP deliberately excludes code execution. Document workflows prove value with roughly 20% of the security surface.

---

## 11. Success Metrics
- Time from idea to approved PRD (target: under 1 hour vs. days).
- Gate approval rate on first pass (quality proxy, target above 70%).
- Cost per approved artifact, trending down.
- Story → test → code traceability coverage.
- Weekly active users per role; template reuse rate.
- Security: zero successful injection-driven tool actions in red-team suite.

---

## 12. Risks & Mitigations
| Risk | Mitigation |
|---|---|
| Hallucinated requirements/code | RAG + citations, self-verification, human gates, evals |
| Prompt injection via uploaded docs/repos | Layered defenses (6.3), taint tracking, HITL |
| Runaway cost from agent loops | Per-run caps, step limits, gateway hard budgets |
| Non-tech users produce unmaintainable apps | Opinionated stack templates, Dev review gate before production |
| Vendor/model lock-in | LLM Gateway abstraction, eval-gated model switching |
| Data leakage to model providers | PII redaction, model allow-list, zero-retention agreements / self-hosted models option |
| Scope creep (building "everything") | Phase gating; doc workflows first |

---

## 13. Open Questions (need your decision)
1. **Deployment model:** internal tool for one company, or multi-tenant SaaS? This changes tenancy, billing, and compliance.
2. **Model providers:** cloud APIs only (OpenAI/Anthropic/Google), or must self-hosted models be supported (data sensitivity)?
3. **Cost model:** only *track* cost, or also *charge* users/departments (credits/chargeback)?
4. **Non-tech output depth:** clickable prototype only, or deployable production apps?
5. **Integrations priority:** Jira vs Azure DevOps, GitHub vs GitLab, Confluence vs Notion?
6. **MVP role focus:** confirm starting with Non-Tech + BA + QC (docs) before Dev (code).

---

## 14. UPDATE: VM Runner Architecture (logged-in Gemini account)

> This section **overrides** earlier assumptions in sections 5, 7 and 9 where they conflict (LLM Gateway as the only LLM path, token-exact metering).

### 14.1 Decision
The system runs on a **VM (VDI) acting as a runner**. The VM is logged into a **Gemini (Pro) account** and executes digital workers through a headless agent CLI (e.g., Gemini CLI) instead of calling a pay-per-token API.

```mermaid
flowchart LR
    U["User (Web)"] --> W["Web + API + Auth"]
    W --> Q["Job Queue (Postgres/Redis)"]
    Q --> R["Runner VM (logged-in Gemini account)"]
    R --> CLI["Agent CLI headless (worker = prompt + tools/MCP)"]
    CLI --> SBX["Per-job workspace (container/dir)"]
    CLI --> RAGS["RAG service (context pack)"]
    R --> ART["Artifact store"]
    R --> M["Usage recorder"]
    M --> DB["Usage DB"]
    ART --> W
```

### 14.2 How it works
- Web app enqueues a **job** (template, stage, input artifacts, context pack from RAG, budget).
- Runner VM polls the queue (pull model, so the VM needs outbound access only), creates an **isolated per-job workspace**, runs the CLI headless with the worker's prompt, allowed tools and output schema, then uploads artifacts and reports status.
- Human gates and orchestration stay in the web/API side; the runner is stateless per job.
- Worker definitions (prompt, tools, schema) are unchanged. Only the execution backend changes.

### 14.3 Impact on requirements
| Area | Change |
|---|---|
| Token/cost tracking | LiteLLM can't meter a logged-in account. Use **proxy metrics instead**: record per job from CLI output/session stats (tokens if available), else request count, wall time, and prompt/output size. Cost shown as **quota units**, not exact money. |
| Budgets | Enforce per-user/per-project **job quotas and concurrency limits** in our queue (hard limit), since the provider quota is shared. |
| Capacity | One account = shared rate limits. Throughput is bounded; queue with priorities, 1-N concurrent jobs per VM. Scale by adding VMs only if ToS allows. |
| Model choice | Limited to what the account/CLI offers. No router/fallback unless a second backend (API key) is added. |
| Security | Account credentials live only on the VM (not in the app). Per-job workspace, no secrets mounted into jobs, egress allow-list, MCP allow-list per worker. Prompt injection controls (sec. 6.3) still apply, and are more critical because the CLI can run tools on the VM. |
| Auth | Users still log in to the web app (OIDC/RBAC). Users never touch the Gemini account. |

### 14.4 Risks (must be accepted or resolved)
1. **ToS / licensing:** a consumer Gemini Pro subscription is for an individual. Serving multiple users or automated workloads through it may violate terms and risk **account suspension**. Verify the current terms, or use a business/Workspace plan or API key for production.
2. **No exact cost data:** can't do true per-user billing or chargeback.
3. **Single point of failure:** account lock, quota exhaustion, or session expiry halts the factory. Need an alert and re-login procedure.
4. **Unattended login:** interactive OAuth login on a VM needs a one-time manual step and periodic refresh.
5. **Data privacy:** consumer-account prompts may be retained or used for training depending on settings. Don't process confidential customer data without confirming data-use terms.
6. **CLI stability:** headless/automation behavior and output format may change. Pin versions and wrap the CLI behind a `RunnerAdapter` interface.

### 14.5 Mitigation: backend abstraction
Define one `RunnerAdapter` interface (`run(job) -> artifacts + usage`) with two implementations:
- `GeminiCliRunner` (VM + logged-in account): **dev / MVP / internal use**.
- `ApiRunner` (LiteLLM + API key): **production**, exact metering, multi-user safe.
Switching is a config change, so the CLI-account choice does not lock the design in.

### 14.6 Updated MVP stack (simplified)
Next.js, FastAPI, Postgres (+pgvector, job queue, usage), Redis (optional), MinIO or local disk for artifacts, Keycloak or simple OIDC, Gemini CLI on the runner VM, Docker for per-job isolation, Langfuse optional. **Drop for MVP:** Temporal, LiteLLM (re-add with `ApiRunner`).

### 14.7 Open items
- Confirm ToS for the account type (personal Pro vs Workspace/business) before any multi-user use.
- Runner VM specs (OS, Docker, outbound internet, concurrency).
- Max users and jobs/day to size against account quota.
- Re-login/alert procedure when the session expires.
