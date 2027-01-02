# Phase 5 Tasks: Multi-Agent Collaboration & Factory Orchestrator (`M01`–`M03`, `O01`–`O03`)

> **Mục tiêu:** Hoàn thành toàn bộ module **Multi-agent** (`M01`–`M03` + **Module Gate**) và **Orchestrator** (`O01`–`O03`) trong [roadmap.md](./roadmap.md) (cả 6 mục đều là mentor checkpoint), đồng thời xây dựng **AI Factory Orchestrator** theo [plan.md](./plan.md) và [PROJECT_IDEA.md](./PROJECT_IDEA.md):
> 1. **Phase 5A (`M01`–`M03` + Module Gate):** Chạy song song nhiều phiên worker cách ly bằng git worktree/branch, chuẩn hoá `DelegationContract` bắt buộc kèm bằng chứng, và cơ chế Integrator đối chiếu giải quyết mâu thuẫn giữa các worker bằng test/bằng chứng.
> 2. **Phase 5B (`O01`–`O03`):** So sánh Router đơn giản vs **Factory Orchestrator** (giới hạn cứng số worker), lớp Resilience xử lý Retry có backoff + ngân sách (trả best-effort khi cạn), và vòng lặp Aggregator + Critic bám sát bằng chứng worker.
>
> **Thứ tự thực hiện:** `Task 0 (Setup)` → **Phase 5A** (`M01` → `M02` → `M03` → `Module Gate: Multi-agent`) → **Phase 5B** (`O01` → `O02` → `O03`)
> *(Thực hành phân tách công việc song song an toàn, hợp đồng giao việc và hoà giải mâu thuẫn trước; sau đó tự động hoá điều phối bằng Orchestrator, bọc retry/budget và chốt chất lượng bằng Aggregator + Critic.)*

---

## Cấu trúc thư mục mục tiêu cho Phase 5

```text
ai-factory/
└── orchestrator/
    ├── README.md                           # Kiến trúc Multi-Agent & Factory Orchestrator
    ├── requirements.txt                    # Dependencies ghim version (tái sử dụng pydantic từ .venv)
    ├── contracts.py                        # M02: Typed DelegationContract & WorkerEvidenceResponse
    ├── reconciler.py                       # M03: Integrator phát hiện & hoà giải mâu thuẫn dựa trên bằng chứng
    ├── router.py                           # O01: Baseline simple rule/LLM router để so sánh
    ├── factory_orchestrator.py             # O01: Factory Orchestrator (dispatch Discovery/BA/QC, hard worker cap)
    ├── resilience.py                       # O02: Phân loại lỗi transient vs permanent, backoff retry, budget cap
    ├── aggregator.py                       # O03: Aggregator bám sát worker output + Critic loop giới hạn vòng
    ├── rubric.json                         # O03: Tiêu chí chấm điểm đầu ra tổng hợp (groundedness, completeness)
    ├── tests/
    │   ├── test_contracts.py               # Unit tests M02 (schema contract + bắt buộc evidence)
    │   ├── test_reconciler.py              # Unit tests M03 (phát hiện & hoà giải mâu thuẫn)
    │   ├── test_orchestrator.py            # Unit tests O01 (router baseline vs orchestrator, worker cap)
    │   ├── test_resilience.py              # Fault-injection tests O02 (transient retry, permanent fail-fast, budget)
    │   └── test_aggregator.py              # Unit tests O03 (chặn bịa thông tin ngoài worker, max iterations)
    └── evals/
        └── multi_agent_benchmark.py        # So sánh chất lượng vs chi phí token/review cho Module Gate & O01

6. MultiAgent-Orchestrator/                 # Hồ sơ nộp bài cho mentor (trỏ link vào ai-factory/orchestrator/)
├── M01 - Agent multiplexing/report.md
├── M02 - Delegation contracts/report.md
├── M03 - Result reconciliation/report.md
├── module-gate-report.md                   # Tổng hợp kết quả qua cổng Module Multi-agent
├── O01 - Routing & worker orchestration/report.md
├── O02 - Retries & budgets/report.md
└── O03 - Evaluator & aggregation/report.md
```

> **Yêu cầu cho file nộp bài (`report.md`):**
> - Tên file nộp bài thống nhất là `report.md`.
> - Viết ngắn gọn, tự nhiên như người viết, chỉ viết đúng những phần cần thiết.
> - Chỉ dùng **đường dẫn tương đối trong repo** (không commit đường dẫn tuyệt đối kiểu `/Users/...` hay secret thật).

---

## Task 0: Phase 5 Setup & Shared Workspace Plan

**Vì sao cần làm bước này:** Multi-agent dễ biến thành hỗn loạn nếu không chốt trước ranh giới file sở hữu (file ownership) và giao diện giao tiếp chuẩn giữa Orchestrator và các Digital Workers từ Phase 1–4.

### Các bước thực hiện
- [ ] Khởi tạo gói `ai-factory/orchestrator/` và `ai-factory/orchestrator/README.md` mô tả cách Orchestrator gọi lại các thành phần đã có (`ai-factory/skills/`, `ai-factory/mcp_servers/`, `ai-factory/rag/`, `ai-factory/harness/`).
- [ ] Lập ma trận phân chia file không chồng lấn (file ownership) cho 3 phiên song song của `M01` trên cùng bài toán *Meeting Room Booking* (ví dụ: phiên BA chỉ ghi `prd-stories/`, phiên QC chỉ ghi `test-plan/`, phiên Doc chỉ ghi `glossary/`).
- [ ] Rà soát [.gemini/coding-convention.md](./.gemini/coding-convention.md) để bảo đảm toàn bộ module trong `ai-factory/orchestrator/` tuân thủ SRP, type hints đầy đủ và tách bạch test.

---

## Phase 5A: Multi-Agent Patterns (`M01`–`M03` + Module Gate)

### Task 1 (`M01`): Agent Multiplexing *(Checkpoint — Mentor duyệt)*

#### Khái niệm cốt lõi
Chạy 2–4 phiên agent song song giúp tăng tốc rõ rệt khi các phần việc độc lập, nhưng **tuyệt đối không để hai phiên cùng chạy trên một thư mục làm việc hoặc cùng sửa một file**. Cách làm an toàn là tách mỗi phiên ra một **git worktree / branch riêng** với phạm vi file không giao nhau, rồi mới merge và chạy bộ kiểm tra chung.

#### Cách học hiệu quả
1. Dùng `git worktree add` để mở 3 thư mục độc lập cho 3 nhánh (ví dụ `feat/m01-ba-stories`, `feat/m01-qc-testplan`, `feat/m01-doc-glossary`).
2. Trước khi merge, chạy `git diff --name-only main...<branch>` trên từng nhánh để xác minh tập file sửa đổi của 3 nhánh hoàn toàn rời nhau (giao = rỗng).

#### Các bước thực hành
- [ ] Tạo 3 branch/worktree độc lập từ nhánh gốc cho 3 Digital Workers chạy song song trên dự án *Meeting Room Booking*:
  - Branch 1 (BA Worker): cập nhật/sinh bộ User Stories + AC mới vào thư mục riêng.
  - Branch 2 (QC Worker): sinh Test Plan & bộ Test Cases vào thư mục riêng.
  - Branch 3 (Doc/Glossary Worker): sinh bảng thuật ngữ & tóm tắt API contract vào thư mục riêng.
- [ ] Xác minh bằng lệnh git rằng **không có hai phiên nào cùng sửa một file**.
- [ ] Merge lần lượt 3 nhánh vào nhánh tích hợp (không xung đột merge), chạy bộ test chung (`pytest` + `validate_test_cases.py`) và lưu kết quả pass.
- [ ] Dọn dẹp git worktree tạm sau khi đã merge/push nhánh làm bằng chứng.
- [ ] Viết hồ sơ nộp bài tại `6. MultiAgent-Orchestrator/M01 - Agent multiplexing/report.md` kèm link các branch/commit của từng phiên, bảng file ownership và kết quả kiểm tra sau khi gộp.

#### Tự kiểm trước khi nộp (`roadmap.md` M01 — Checkpoint)
- [ ] Mỗi phiên song song chạy trên worktree hoặc branch riêng biệt.
- [ ] Không có hai phiên nào cùng sửa một file.
- [ ] Kết quả sau khi gộp chạy pass bộ kiểm tra chung.

#### Lỗi thường gặp
- Để cả 2 agent cùng sửa một file dùng chung (như `README.md` hoặc `index.json`) gây merge conflict không đáng có.
- Chạy nhiều agent trong cùng một thư mục working tree khiến file tạm/git index đè lên nhau.

---

### Task 2 (`M02`): Delegation Contracts *(Checkpoint — Mentor duyệt)*

#### Khái niệm cốt lõi
Giao việc cho agent con kiểu mơ hồ (*"Kiểm tra giúp phần đặt phòng nhé"*) sẽ dẫn đến việc agent đi lệch phạm vi, dùng sai tool hoặc trả kết quả không kiểm chứng được. Một **`DelegationContract`** đầy đủ phải định nghĩa bằng schema chặt 6 trường:
1. `goal` (mục tiêu cụ thể)
2. `scope` (phạm vi được làm và không được làm)
3. `inputs` (danh sách URI/file artifact đầu vào)
4. `allowed_tools` (danh sách tool tối thiểu được phép gọi)
5. `output_schema` (định dạng JSON/artifact đầu ra bắt buộc)
6. `stop_conditions` (khi nào coi là xong hoặc phải dừng báo lỗi)

Ở chiều ngược lại, **`WorkerEvidenceResponse`** bắt buộc agent con trả kết quả kèm **bằng chứng** (trích dẫn `doc_id#section`, kết quả chạy script/test, hoặc diff) — không chấp nhận kết luận suông.

#### Cách học hiệu quả
1. Áp dụng Pydantic với `extra="forbid"` cho cả `DelegationContract` và `WorkerEvidenceResponse` để phát hiện ngay thiếu trường hoặc thiếu bằng chứng.
2. Thử chạy một ca worker trả kết luận nhưng cố tình để `evidence=[]` → hợp đồng phải từ chối kết quả đó ngay.

#### Các bước thực hành
- [ ] Tạo `ai-factory/orchestrator/contracts.py` định nghĩa:
  - `DelegationContract`: `contract_id`, `worker_role`, `goal`, `scope_in`, `scope_out`, `input_uris`, `allowed_tools`, `output_schema_ref`, `stop_conditions`, `limits`.
  - `EvidenceItem`: `source_uri`, `excerpt_or_command`, `verified_by` (`citation | test_output | validator`).
  - `WorkerEvidenceResponse`: `contract_id`, `status`, `artifact_uri`, `summary`, `evidence: list[EvidenceItem]` (bắt buộc `min_length=1` khi `status == "completed"`).
- [ ] Viết `ai-factory/orchestrator/tests/test_contracts.py` kiểm chứng validation của contract và từ chối response thiếu bằng chứng.
- [ ] Chạy thực tế một lần Orchestrator tạo `DelegationContract` giao cho `qc-test-case-gen` (hoặc `ba-story-factory`), worker thực thi qua Harness Phase 4 và trả `WorkerEvidenceResponse` kèm bằng chứng từ `validate_test_cases.py` / RAG citation.
- [ ] Viết hồ sơ nộp bài tại `6. MultiAgent-Orchestrator/M02 - Delegation contracts/report.md` kèm link `contracts.py`, bản giao việc mẫu và kết quả trả về có bằng chứng.

#### Tự kiểm trước khi nộp (`roadmap.md` M02 — Checkpoint)
- [ ] Bản giao việc có đủ 6 phần: mục tiêu, phạm vi, input, tool, output và điều kiện dừng.
- [ ] Agent con trả kết quả bắt buộc kèm bằng chứng kiểm chứng được.

#### Lỗi thường gặp
- Viết hợp đồng dưới dạng đoạn văn tự do mà không validate bằng schema → dễ quên `stop_conditions` hoặc `allowed_tools`.
- Cho phép worker trả `summary` đẹp mắt nhưng không dẫn nguồn/kết quả kiểm tra.

---

### Task 3 (`M03`): Result Reconciliation *(Checkpoint — Mentor duyệt)*

#### Khái niệm cốt lõi
Khi hai worker chạy song song (ví dụ: BA Worker viết AC cho API đặt phòng còn QC/API Worker kiểm tra spec và đề xuất xử lý edge case), kết quả rất dễ **mâu thuẫn nhau** (ví dụ: BA cho phép đặt tối đa 4 giờ, còn `api-booking-spec.md` giới hạn 2 giờ; hoặc hai đề xuất mã lỗi HTTP `400` vs `409` khác nhau).
Nguyên tắc xử lý mâu thuẫn:
- **Có một vai trò Integrator chịu trách nhiệm duy nhất** tổng hợp và ra quyết định cuối.
- **Không tung đồng xu hay chọn theo văn phong hay hơn:** Giải quyết bằng **test tự động, validator, hoặc bằng chứng nguồn có độ ưu tiên cao hơn** (ví dụ: `api-booking-spec.md` / `org-security-policy.md` thắng giả định tự suy diễn).
- **Ghi lại quyết định + lý do (`reconciliation_log`)** để truy vết sau này.

#### Cách học hiệu quả
1. Tạo một tình huống mâu thuẫn thực tế giữa 2 output song song (BA story AC vs QC/API review output) dựa trên `fixtures/kb/api-booking-spec.md` và `sample-prd-booking.md`.
2. Cài đặt quy tắc ưu tiên bằng chứng trong `reconciler.py`: *Executable test / schema validator* > *Official spec / security policy* > *Meeting notes* > *Unverified assumption*.

#### Các bước thực hành
- [ ] Tạo `ai-factory/orchestrator/reconciler.py` đóng vai trò **Integrator**:
  - Nhận 2 (hoặc nhiều) `WorkerEvidenceResponse` cùng tập bằng chứng/test.
  - Phát hiện các điểm xung đột (conflict fields/rules), kiểm tra bằng chứng hoặc chạy validator/test để phân định bên đúng.
  - Xuất bản artifact hợp nhất cuối cùng kèm `ReconciliationDecision` (`conflict_id`, `worker_a_claim`, `worker_b_claim`, `winner`, `evidence_used`, `rationale`).
- [ ] Viết `ai-factory/orchestrator/tests/test_reconciler.py` test các ca: không xung đột, xung đột giải được bằng spec/test, và xung đột không đủ bằng chứng (bắt buộc gắn cờ escalates tới Human Gate).
- [ ] Chạy thực tế trên cặp kết quả mâu thuẫn mẫu và lưu đầy đủ: output Worker A, output Worker B, artifact cuối sau khi hoà giải và log lý do + bằng chứng.
- [ ] Viết hồ sơ nộp bài tại `6. MultiAgent-Orchestrator/M03 - Result reconciliation/report.md` kèm link code, hai kết quả mâu thuẫn, quyết định cuối và bằng chứng.

#### Tự kiểm trước khi nộp (`roadmap.md` M03 — Checkpoint)
- [ ] Xác định rõ một vai trò Integrator chịu trách nhiệm tích hợp cuối cùng.
- [ ] Mâu thuẫn được giải quyết bằng test hoặc bằng chứng cụ thể, có ghi nhận lý do rõ ràng.

#### Lỗi thường gặp
- Gộp hai kết quả mâu thuẫn bằng cách nối văn bản lại với nhau (giữ cả hai ý trái ngược trong cùng một tài liệu).
- Chọn một phương án nhưng không ghi lại bằng chứng tại sao loại phương án kia.

---

### Task 4: Module Gate — Multi-Agent (`roadmap.md`)

**Điều kiện qua module theo `roadmap.md` và `plan.md`:**
- Kết quả sau khi gộp vượt qua toàn bộ bộ test chung.
- Chứng minh phần chất lượng tăng thêm từ chạy đa tác nhân **xứng đáng** với chi phí token và công review phát sinh (đo so sánh 1 agent đơn lẻ vs Multi-agent trên cùng nhiệm vụ).

#### Các bước thực hiện
- [ ] Chạy `ai-factory/orchestrator/evals/multi_agent_benchmark.py` so sánh **Single-agent baseline** vs **Multi-agent (M01–M03)** về: điểm chất lượng đầu ra (độ phủ AC/test case, số lỗi phát hiện được), tổng token tiêu thụ, và thời gian/công review.
- [ ] Chạy toàn bộ test `pytest ai-factory/orchestrator/tests/test_contracts.py ai-factory/orchestrator/tests/test_reconciler.py`.
- [ ] Tổng hợp báo cáo vào `6. MultiAgent-Orchestrator/module-gate-report.md` nêu rõ khi nào nên dùng Multi-agent và khi nào 1 agent là đủ.

---

## Phase 5B: Factory Orchestrator (`O01`–`O03`)

### Task 5 (`O01`): Routing & Worker Orchestration *(Checkpoint — Mentor duyệt)*

#### Khái niệm cốt lõi
Đừng vội xây Orchestrator phức tạp nếu một bộ định tuyến (router) đơn giản đã đủ. Quy trình chuẩn là:
1. **Thử Simple Router trước (baseline):** Dựa trên rule/từ khoá hoặc 1 lần phân loại nhẹ để chuyển yêu cầu tới đúng 1 worker (Discovery / BA / QC).
2. **Chỉ nâng lên Factory Orchestrator khi tác vụ cần chia nhiều bước/nhiều worker:** Orchestrator phân rã nhiệm vụ thành các `DelegationContract`, điều phối tới từng worker với **giới hạn cứng số lượng worker tối đa (`max_workers`)**, rồi tổng hợp kết quả.

#### Cách học hiệu quả
1. Đo benchmark `router.py` (đơn giản) vs `factory_orchestrator.py` trên 2 nhóm yêu cầu:
   - *Yêu cầu đơn (single-worker):* Ví dụ *"Chỉ sinh test cases cho US-001"* → Simple Router nhanh hơn, rẻ hơn.
   - *Yêu cầu tổng hợp (multi-worker):* Ví dụ *"Từ meeting notes mới, cập nhật PRD/Stories, sinh Test Cases và rà soát lỗ hổng bảo mật"* → Cần Orchestrator chia việc.
2. Kiểm chứng **hard worker cap**: thử gửi một yêu cầu làm phát sinh 10 subtasks khi `max_workers=3` → Orchestrator phải giới hạn cứng không mở quá 3 worker (xếp hàng hoặc từ chối phần vượt trần, ghi rõ trong log).

#### Các bước thực hành
- [ ] Tạo `ai-factory/orchestrator/router.py` cài đặt Simple Router baseline (chọn 1 worker phù hợp + nhánh `unknown/clarify`).
- [ ] Tạo `ai-factory/orchestrator/factory_orchestrator.py` cài đặt **Factory Orchestrator**:
  - Phân tích yêu cầu → lập danh sách `DelegationContract` cho Discovery, BA, QC workers.
  - Áp đặt giới hạn cứng `max_workers` (ví dụ `max_workers=3`) và `max_total_dispatches`.
  - Ghi log rõ từng lần dispatch (worker nào, contract nào, trạng thái) và tổng hợp kết quả.
- [ ] Viết `ai-factory/orchestrator/tests/test_orchestrator.py` kiểm chứng cả Simple Router và Orchestrator (đặc biệt test chạm trần `max_workers`).
- [ ] Lưu log một lần chia việc thực tế cho nhiều worker và bảng so sánh Simple Router vs Orchestrator.
- [ ] Viết hồ sơ nộp bài tại `6. MultiAgent-Orchestrator/O01 - Routing & worker orchestration/report.md` kèm link code router/orchestrator, so sánh baseline và log chia việc.

#### Tự kiểm trước khi nộp (`roadmap.md` O01 — Checkpoint)
- [ ] Đã thử và ghi nhận kết quả của routing đơn giản trước khi dựng orchestrator.
- [ ] Số worker có giới hạn cứng được kiểm soát bằng code.
- [ ] Có log thực tế một lần điều phối chia việc cho nhiều worker.

#### Lỗi thường gặp
- Cho phép Orchestrator đẻ worker không giới hạn theo danh sách model tự sinh ra → bùng nổ token/chi phí.
- Dùng Orchestrator nặng nề cho cả câu hỏi đơn giản mà không có nhánh route thẳng.

---

### Task 6 (`O02`): Retries & Budgets *(Checkpoint — Mentor duyệt)*

#### Khái niệm cốt lõi
Trong hệ thống thực, tool/API sẽ timeout, bị rate-limit, hoặc ngân sách chạy sẽ cạn giữa chừng. Lớp resilience phải đảm bảo hệ thống **dừng hoặc phục hồi an toàn** với 3 quy tắc bắt buộc:
1. **Phân loại lỗi rõ ràng:**
   - *Transient (tạm thời):* HTTP 429 rate limit, timeout, lỗi mạng tạm → **Retry có giới hạn** (`max_retries`) với **exponential backoff + jitter**.
   - *Permanent (vĩnh viễn):* Lỗi auth 401/403, sai schema, vi phạm policy/guardrail → **Fail fast ngay**, không retry vô ích.
2. **Idempotency (không lặp tác dụng phụ):** Mọi thao tác ghi (ví dụ `create_draft_ticket`) phải gắn `idempotency_key` để nếu retry sau timeout không tạo ra 2 ticket trùng nhau.
3. **Budget exhaustion graceful degradation:** Khi cạn ngân sách (token/cost/time budget), không vứt bỏ kết quả đã làm — trả về **best-effort partial artifact** kèm trạng thái `PARTIAL_BUDGET_EXHAUSTED` và danh sách bước chưa hoàn tất.

#### Cách học hiệu quả
1. Xây dựng bộ **Fault Injection** (giả lập tool fail 2 lần vì `429 RateLimit` rồi thành công ở lần 3; giả lập `403 AuthError`; giả lập cạn budget ở bước 2/3) để kiểm chứng hành vi chính xác từng mili-giây và từng trạng thái.

#### Các bước thực hành
- [ ] Tạo `ai-factory/orchestrator/resilience.py` gồm:
  - Phân loại `TransientError` vs `PermanentError`.
  - `retry_with_backoff(fn, max_retries, base_delay, idempotency_key)` có backoff tăng dần + kiểm tra idempotency store để chống trùng side-effect.
  - `BudgetTracker` theo dõi tổng token/chi phí/thời gian xuyên suốt mọi worker của một run; khi chạm trần, dừng gọi thêm worker và trả `PartialResult(status="PARTIAL_BUDGET_EXHAUSTED", artifacts=completed_artifacts, pending_tasks=...)`.
- [ ] Tích hợp `resilience.py` vào `factory_orchestrator.py`.
- [ ] Viết fault-injection tests trong `ai-factory/orchestrator/tests/test_resilience.py` phủ đủ 4 ca:
  - Transient error phục hồi sau retry (có backoff).
  - Permanent error dừng ngay sau lần thử đầu (0 retry).
  - Retry trên tool tạo ticket với cùng `idempotency_key` chỉ tạo đúng 1 ticket.
  - Cạn budget trả best-effort partial artifact + trạng thái tường minh.
- [ ] Lưu log chạy fault injection minh hoạ các ca trên.
- [ ] Viết hồ sơ nộp bài tại `6. MultiAgent-Orchestrator/O02 - Retries & budgets/report.md` kèm link code và log fault injection.

#### Tự kiểm trước khi nộp (`roadmap.md` O02 — Checkpoint)
- [ ] Phân biệt rõ lỗi tạm thời (transient) và lỗi vĩnh viễn (permanent).
- [ ] Retry có giới hạn, có backoff và không lặp tác dụng phụ (idempotent).
- [ ] Hết ngân sách vẫn trả kết quả tốt nhất đã có kèm trạng thái rõ ràng.

#### Lỗi thường gặp
- Retry cả lỗi `400 Bad Request` / `403 Forbidden` gây tốn thời gian và làm nhiễu log.
- Quên `idempotency_key` khiến retry tạo ra hàng loạt bản ghi/ticket trùng lặp.
- Khi hết ngân sách lại ném exception trắng khiến người dùng mất toàn bộ kết quả các bước trước đã làm xong.

---

### Task 7 (`O03`): Evaluator & Aggregation *(Checkpoint — Mentor duyệt)*

#### Khái niệm cốt lõi
Tổng hợp kết quả từ nhiều worker là nơi rất dễ phát sinh **ảo giác mới (synthesis hallucination)** — Aggregator tự thêm yêu cầu hoặc khẳng định không hề có trong output của bất kỳ worker nào. Giải pháp là ghép **Grounded Aggregator** với **Critic Loop có giới hạn vòng**:
- **Strict Grounding:** Mỗi mục trong bản tổng hợp cuối bắt buộc tham chiếu ngược về `worker_id` + `evidence_id` cụ thể.
- **Bounded Critic Loop:** Critic chấm bản tổng hợp theo rubric (`rubric.json`: bám nguồn worker, đầy đủ yêu cầu, không mâu thuẫn, đúng schema). Nếu chưa đạt và `iteration < max_iterations` (vd tối đa 2–3 vòng) → trả feedback cụ thể để Aggregator sửa rồi chấm lại; chạm trần thì dừng kèm cảnh báo.

#### Cách học hiệu quả
1. Cố tình tiêm một chi tiết *"tự bịa không có trong worker output"* vào bản nháp vòng 1 của Aggregator để thấy Critic bắt đúng lỗi theo rubric và bản vòng 2 sau khi sửa đã loại bỏ chi tiết bịa đó.

#### Các bước thực hành
- [ ] Tạo `ai-factory/orchestrator/rubric.json` định nghĩa các tiêu chí chấm định lượng (weight + điều kiện pass/fail): `worker_grounding` (bắt buộc 100%, không bịa ngoài worker output), `completeness`, `consistency`, `schema_validity`.
- [ ] Tạo `ai-factory/orchestrator/aggregator.py` cài đặt:
  - `aggregate(worker_responses)` tổng hợp sản phẩm cuối (ví dụ: gói bàn giao PRD + Stories + Test Cases) có gắn nguồn `worker_id` cho từng mục.
  - `CriticEvaluator.evaluate(draft, worker_responses, rubric)` chấm điểm và chỉ ra lỗi cụ thể cần sửa.
  - Vòng lặp `aggregate_and_refine(..., max_iterations=3)` lưu lịch sử từng vòng để so sánh trước/sau.
- [ ] Viết `ai-factory/orchestrator/tests/test_aggregator.py` kiểm chứng: phát hiện thông tin bịa ngoài worker output, cải thiện điểm qua vòng sửa, và dừng cứng khi chạm `max_iterations`.
- [ ] Chạy thực tế và lưu ví dụ **trước khi sửa (Draft v1)** vs **sau khi Critic chấm & sửa (Final v2)** kèm điểm rubric từng vòng.
- [ ] Viết hồ sơ nộp bài tại `6. MultiAgent-Orchestrator/O03 - Evaluator & aggregation/report.md` kèm link `aggregator.py`, `rubric.json` và ví dụ trước/sau khi sửa.

#### Tự kiểm trước khi nộp (`roadmap.md` O03 — Checkpoint)
- [ ] Bản tổng hợp chỉ sử dụng ý và bằng chứng có trong output của các worker (không tự bịa).
- [ ] Vòng chấm và sửa (Critic loop) có số lần lặp tối đa rõ ràng.
- [ ] Có ví dụ kết quả thực tế trước và sau khi sửa theo rubric.

#### Lỗi thường gặp
- Không kiểm tra ngược từng mục tổng hợp với output của worker → Aggregator tự thêm thông tin nghe hợp lý nhưng sai sự thật.
- Để vòng Critic sửa qua sửa lại không giới hạn số vòng khi rubric quá khắt khe.

---

## Checklist hoàn thành Phase 5

- [ ] `Task 0` — Khởi tạo `ai-factory/orchestrator/` và ma trận phân chia file không chồng lấn.
- [ ] `M01` *(Checkpoint)* — Chạy 2–4 phiên song song trên worktree/branch riêng, không trùng file, merge pass test chung.
- [ ] `M02` *(Checkpoint)* — `DelegationContract` đầy đủ 6 phần + `WorkerEvidenceResponse` bắt buộc bằng chứng.
- [ ] `M03` *(Checkpoint)* — `reconciler.py` (Integrator) hoà giải mâu thuẫn bằng test/bằng chứng kèm rationale log.
- [ ] `Module Gate (Multi-agent)` — Hoàn tất `6. MultiAgent-Orchestrator/module-gate-report.md` (pass test chung + phân tích chất lượng vs chi phí token/review).
- [ ] `O01` *(Checkpoint)* — So sánh Simple Router baseline vs `FactoryOrchestrator` (có hard worker cap) + log chia việc.
- [ ] `O02` *(Checkpoint)* — `resilience.py` phân loại transient/permanent, backoff retry idempotent, trả best-effort khi hết budget + log fault injection.
- [ ] `O03` *(Checkpoint)* — `aggregator.py` + `rubric.json` bám sát output worker + Critic loop giới hạn vòng + ví dụ trước/sau.
- [ ] Cập nhật trạng thái hoàn thành (`M01`–`M03`, `O01`–`O03`) trong [roadmap.md](./roadmap.md) và [plan.md](./plan.md) sau khi xong.
