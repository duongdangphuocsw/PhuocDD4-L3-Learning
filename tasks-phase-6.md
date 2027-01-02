# Phase 6 Tasks: End-to-End AI Factory Core MVP (`W01`–`W03`)

> **Mục tiêu:** Hoàn thành toàn bộ module **Workflow** trong [roadmap.md](./roadmap.md) (`W01`–`W03`, cả 3 đều là mentor checkpoint + vượt qua **Module Gate: Production Readiness Review**), chính thức hoàn tất **100% L3 Roadmap** và phát hành bản **AI Factory Core MVP** chạy được từ đầu tới cuối theo [plan.md](./plan.md) và [PROJECT_IDEA.md](./PROJECT_IDEA.md):
> 1. **Sequential SDLC Pipeline (`W01`):** Chuỗi xử lý `Intake → PRD → User Stories + AC → Test Cases` có quality/schema gate dừng ngay khi bước giữa sai, kèm nhánh dự phòng (fallback) cho yêu cầu mơ hồ.
> 2. **Parallel & Evaluator Workflow (`W02`):** Chạy song song các nhánh rà soát độc lập sau bước PRD (sinh Test Cases + Review bảo mật/lỗ hổng) có timeout riêng từng nhánh, sau đó đối chiếu theo rubric (không nối kết quả mù quáng).
> 3. **Shipped AI Factory Core MVP (`W03`):** Giải pháp chạy thật qua CLI + FastAPI endpoint tối giản phục vụ 3 template MVP (*Idea → PRD*, *Notes → User Stories + AC*, *Stories → Test Cases*), có ghim phiên bản model/CLI, export MD/JSON/CSV, monitoring trace, runbook, kill switch, quy trình rollback và kênh thu nhận feedback người dùng.
>
> **Thứ tự thực hiện:** `Task 0 (Setup)` → `W01 (Checkpoint)` → `W02 (Checkpoint)` → `W03 (Checkpoint)` → `Task 4 (Module Gate: Production Readiness Review)`
> *(Dựng đường ống tuần tự có gate kiểm soát chặt trước, bổ sung nhánh song song + đối chiếu rubric, đóng gói thành sản phẩm chạy thật kèm vận hành/rollback, rồi chốt Production Readiness Review.)*

---

## Cấu trúc thư mục mục tiêu cho Phase 6

```text
ai-factory/
└── workflows/
    ├── README.md                           # Tổng quan AI Factory Core MVP, kiến trúc pipeline & cách chạy
    ├── requirements.txt                    # Dependencies ghim version (fastapi, uvicorn, pydantic, ...)
    ├── config.py                           # W03: Ghim model/CLI version, timeout từng nhánh, feature flags & kill switch
    ├── gates.py                            # W01: Schema & quality gates giữa các bước (fail-fast khi output lỗi)
    ├── sdlc_chain.py                       # W01: Pipeline tuần tự Intake -> PRD -> Stories -> Test Cases + fallback route
    ├── parallel_review.py                  # W02: Nhánh song song (QC Test Cases || Security/Gap Review) + per-branch timeout
    ├── review_rubric.json                  # W02: Rubric đối chiếu & hợp nhất kết quả song song
    ├── exporter.py                         # W03: Xuất artifact chuẩn hoá ra MD / JSON / CSV (allow-list path)
    ├── feedback.py                         # W03: Ghi nhận góp ý người dùng gắn trace_id / artifact_version
    ├── cli.py                              # W03: CLI entrypoint chạy 3 MVP templates
    ├── api.py                              # W03: Minimal FastAPI service (/runs, /runs/{id}, /feedback, /health)
    ├── ops/
    │   ├── slo.md                          # Module Gate: SLO độ trễ, chi phí/quota & ngưỡng chất lượng
    │   ├── runbook.md                      # W03: Hướng dẫn vận hành, xử lý sự cố & cảnh báo
    │   ├── rollback-killswitch.md          # W03: Quy trình rollback phiên bản & bật/tắt kill switch khẩn cấp
    │   └── security-review.md              # Module Gate: Checklist review bảo mật tổng thể (Phase 1–6)
    ├── tests/
    │   ├── test_sdlc_chain.py              # Unit/integration tests W01 (halt bước giữa + fallback route)
    │   ├── test_parallel_review.py         # Tests W02 (per-branch timeout + rubric cross-check)
    │   └── test_mvp_api_cli.py             # End-to-end tests W03 (3 templates, export, kill switch, feedback)
    └── evals/
        └── e2e_eval.py                     # Module Gate: Bộ eval end-to-end đo chất lượng, latency & cost SLO

7. Workflow/                                # Hồ sơ nộp bài cho mentor (trỏ link vào ai-factory/workflows/)
├── W01 - Prompt chaining & routing/report.md
├── W02 - Parallel & evaluator workflows/report.md
├── W03 - Shipped GenAI solution/report.md
└── module-gate-report.md                   # Production Readiness Review (chốt 100% roadmap)
```

> **Yêu cầu cho file nộp bài (`report.md`):**
> - Tên file nộp bài thống nhất là `report.md`.
> - Viết ngắn gọn, tự nhiên như người viết, chỉ viết đúng những phần cần thiết.
> - Chỉ dùng **đường dẫn tương đối trong repo** (không commit đường dẫn tuyệt đối kiểu `/Users/...` hay secret thật).

---

## Task 0: Phase 6 Setup & MVP Configuration

**Vì sao cần làm bước này:** Phase 6 kết nối toàn bộ công sức từ Phase 1–5 (`skills`, `mcp_servers`, `rag`, `harness`, `orchestrator`) thành một sản phẩm chạy thật. Chốt sớm cấu hình phiên bản cố định (`config.py`) và bộ input mẫu cho 3 template MVP giúp kiểm thử end-to-end nhất quán và tái lập được.

### Các bước thực hiện
- [ ] Khởi tạo `ai-factory/workflows/config.py` quản lý cấu hình tập trung:
  - Ghim phiên bản model/CLI (`pinned_model_version`, `pinned_cli_version`, `skill_versions`).
  - Timeout mặc định cho từng bước/nhánh và cờ `KILL_SWITCH_ENABLED` (đọc từ env/config, mặc định `false`, khi bật sẽ chặn chạy mới ngay lập tức với thông báo bảo trì rõ ràng).
- [ ] Khai báo `ai-factory/workflows/requirements.txt` (ghim version chính xác cho `fastapi`, `uvicorn` nếu dùng cho API tối giản, tái sử dụng `.venv` hiện có).
- [ ] Chuẩn bị 3 đầu vào mẫu cho 3 template MVP trong `ai-factory/fixtures/` (tái sử dụng `sample-prd-booking.md`, `sample-stories-booking.json`, `kb/meeting-notes-kickoff.md` và thêm 1 brief ý tưởng thô + 1 ý tưởng mơ hồ thiếu thông tin để test nhánh fallback).

---

## Task 1 (`W01`): Prompt Chaining & Routing *(Checkpoint — Mentor duyệt)*

### Khái niệm cốt lõi
Workflow tuần tự (prompt chaining) chia bài toán lớn thành các bước nhỏ xác định trước (`Intake → PRD → User Stories + AC → Test Cases`) để giảm tải cho model ở mỗi bước. Hai cơ chế bắt buộc để chuỗi không lan truyền lỗi rác (garbage-in, garbage-out):
- **Intermediate Gates (fail-fast):** Sau mỗi bước phải có bước kiểm tra bằng code (schema + completeness). Nếu output bước giữa không đạt → **dừng ngay tại bước đó** kèm lý do cụ thể, tuyệt đối không đẩy output hỏng sang bước tiếp theo.
- **Fallback Routing:** Ở bước `Intake`, nếu yêu cầu người dùng quá mơ hồ hoặc thiếu ngữ cảnh tối thiểu (router không chắc chắn) → rẽ sang nhánh dự phòng (`clarification_intake`) trả về danh sách câu hỏi làm rõ thay vì cố sinh PRD bịa.

### Cách học hiệu quả
1. Tái sử dụng trực tiếp các validator đã có (`validate_test_cases.py` từ Phase 1, schema từ Phase 2, `RunnerAdapter` & `observability.py` từ Phase 4).
2. Chủ động chạy 2 ca lỗi thật để lấy log nộp bài:
   - Ca 1: Cố tình làm hỏng output ở bước `PRD` hoặc `User Stories` (thiếu AC/sai schema) → xác minh pipeline dừng ngay ở bước giữa, bước `Test Cases` không hề chạy.
   - Ca 2: Nhập ý tưởng mơ hồ kiểu *"Làm cho tôi một app quản lý gì đó tiện lợi"* → router rẽ đúng sang nhánh `clarification_intake`.

### Các bước thực hành
- [ ] Tạo `ai-factory/workflows/gates.py` định nghĩa các hàm kiểm tra đầu ra cho từng bước (`validate_intake`, `validate_prd`, `validate_stories`, `validate_test_cases`), trả `GateResult(passed: bool, errors: list[str])`.
- [ ] Tạo `ai-factory/workflows/sdlc_chain.py` cài đặt:
  - Router ở bước `Intake` phân loại 3 template MVP (`idea_to_prd`, `notes_to_stories`, `stories_to_tests`) + nhánh dự phòng `clarify_fallback` khi confidence thấp hoặc thiếu thông tin cốt lõi.
  - Chuỗi thực thi tuần tự gọi `gates.py` sau mỗi bước; nếu `not gate.passed` → dừng ngay với trạng thái `HALTED_AT_<STAGE>` và ghi trace.
- [ ] Viết `ai-factory/workflows/tests/test_sdlc_chain.py` kiểm chứng:
  - Luồng happy path chạy trọn chuỗi.
  - Luồng cố tình hỏng output bước giữa dừng ngay lập tức (không gọi bước sau).
  - Luồng input mơ hồ rẽ đúng nhánh `clarify_fallback`.
- [ ] Lưu log thực tế 1 lần dừng đúng ở bước giữa và 1 lần rẽ nhánh dự phòng.
- [ ] Viết hồ sơ nộp bài tại `7. Workflow/W01 - Prompt chaining & routing/report.md` kèm link code workflow, log dừng ở bước giữa và kết quả test nhánh dự phòng.

### Tự kiểm trước khi nộp (`roadmap.md` W01 — Checkpoint)
- [ ] Output sai ở bước giữa thì pipeline dừng ngay lập tức (không chạy tiếp bước sau).
- [ ] Router có nhánh dự phòng rõ ràng cho trường hợp không chắc chắn / yêu cầu mơ hồ.
- [ ] Có log thực tế chứng minh dừng đúng ở bước giữa và test nhánh dự phòng.

### Lỗi thường gặp
- Bắt lỗi ở bước giữa nhưng chỉ ghi `warning` rồi vẫn chạy tiếp bước sau → sinh ra cả loạt test cases vô nghĩa từ stories lỗi.
- Không có nhánh dự phòng khiến mọi input kỳ lạ đều bị ép vào một template cố định.

---

## Task 2 (`W02`): Parallel & Evaluator Workflows *(Checkpoint — Mentor duyệt)*

### Khái niệm cốt lõi
Sau khi đã có PRD/Stories đạt chuẩn, nhiều tác vụ kiểm tra độc lập có thể chạy song song để rút ngắn tổng độ trễ (ví dụ: nhánh 1 sinh **QC Test Cases**, nhánh 2 chạy **Security & Requirement Gap Review**). Tuy nhiên, chạy song song chỉ an toàn khi có đủ 2 cơ chế:
- **Timeout riêng cho từng nhánh (per-branch timeout):** Nếu nhánh Security Review bị treo hoặc chậm vượt ngưỡng, chỉ nhánh đó bị ngắt với trạng thái `BRANCH_TIMEOUT` chứ không làm treo toàn bộ workflow; kết quả nhánh còn lại vẫn được giữ và báo rõ trạng thái thiếu.
- **Đối chiếu theo rubric (cross-check merge):** Bước gộp tuyệt đối không chỉ nối 2 văn bản lại với nhau mà phải chấm và đối chiếu chéo theo `review_rubric.json` (ví dụ: mọi lỗ hổng bảo mật nhánh 2 phát hiện phải có negative test case tương ứng ở nhánh 1, nếu thiếu thì gắn cờ/bổ sung).

### Cách học hiệu quả
1. Thiết kế rõ tiêu chí đối chiếu trong `review_rubric.json` giữa 2 nhánh: *Security-to-Test Coverage*, *Requirement Consistency*, *Actionable Findings*, *Branch Completeness*.
2. Test kịch bản tiêm độ trễ (simulated slow branch vượt timeout) để xác nhận `asyncio.wait_for` / `ThreadPoolExecutor` ngắt đúng nhánh chậm mà không sập hệ thống.

### Các bước thực hành
- [ ] Tạo `ai-factory/workflows/review_rubric.json` định nghĩa các tiêu chí đối chiếu chéo giữa nhánh `qc_test_gen` và nhánh `security_gap_review`.
- [ ] Tạo `ai-factory/workflows/parallel_review.py` cài đặt:
  - Thực thi đồng thời 2 nhánh độc lập với **timeout riêng từng nhánh** (`qc_timeout_s`, `security_timeout_s`) và ghi trace riêng cho từng nhánh.
  - Bước hợp nhất đối chiếu theo `review_rubric.json` (tái sử dụng tinh thần `reconciler.py` / `aggregator.py` từ Phase 5): đối chiếu các lỗ hổng bảo mật với danh sách test cases, đánh dấu mục còn thiếu hoặc mâu thuẫn, xuất bản báo cáo hợp nhất có điểm rubric.
- [ ] Viết `ai-factory/workflows/tests/test_parallel_review.py` phủ 3 ca:
  - Cả 2 nhánh hoàn tất đúng hạn và đối chiếu chéo phát hiện thiếu security negative test.
  - Nhánh 2 vượt timeout → bị ngắt sạch, nhánh 1 vẫn hoàn tất và báo cáo cuối ghi rõ `degraded: true`.
  - Xác nhận đầu ra đã được đối chiếu chứ không phải nối chuỗi raw.
- [ ] Chạy thực tế trên `sample-prd-booking.md` + `sample-stories-booking.json` và lưu kết quả đã gộp kèm bảng điểm rubric.
- [ ] Viết hồ sơ nộp bài tại `7. Workflow/W02 - Parallel & evaluator workflows/report.md` kèm link code workflow song song, `review_rubric.json` và kết quả đã đối chiếu.

### Tự kiểm trước khi nộp (`roadmap.md` W02 — Checkpoint)
- [ ] Mỗi nhánh song song có timeout riêng được kiểm chứng bằng test.
- [ ] Bước gộp có đối chiếu theo rubric giữa các nhánh, không chỉ nối kết quả.
- [ ] Có kết quả hợp nhất thực tế kèm điểm/nhận xét đối chiếu.

### Lỗi thường gặp
- Đặt 1 timeout chung cho cả nhóm song song thay vì từng nhánh → một nhánh lỗi kéo chết toàn bộ kết quả của nhánh đã chạy xong.
- Merge kiểu `output_1 + "\n\n" + output_2` mà không kiểm tra xung đột hay độ phủ chéo giữa hai nhánh.

---

## Task 3 (`W03`): Shipped GenAI Solution *(Checkpoint — Mentor duyệt)*

### Khái niệm cốt lõi
Biến các mảnh ghép kỹ thuật thành một **giải pháp chạy được từ đầu tới cuối cho nhu cầu thật** đồng nghĩa với việc hoàn thiện cả **trải nghiệm sử dụng** lẫn **năng lực vận hành (operations)**:
- **Chạy được thực tế:** Người dùng chạy được 3 template MVP (*Idea → PRD*, *Notes → User Stories + AC*, *Stories → Test Cases*) qua CLI hoặc HTTP API tối giản và nhận file export dùng ngay (`MD`, `JSON`, `CSV`).
- **Kiểm soát phát hành:** Ghim rõ phiên bản model/CLI/skill trong `config.py` (không dùng tag `latest` trôi nổi).
- **Vận hành an toàn:** Có người phụ trách (owner), monitoring trace (latency, token/quota, tỷ lệ lỗi), **kill switch** tắt nhanh khi có sự cố, **runbook** xử lý lỗi, quy trình **rollback** phiên bản, và **kênh nhận góp ý (feedback loop)** gắn với `trace_id` để tiếp tục cải tiến.

### Cách học hiệu quả
1. Tự đóng vai người dùng thật (BA / QC) chạy trọn vẹn cả 3 template qua CLI và FastAPI `/runs`, mở file `.md` / `.csv` xuất ra kiểm tra trực tiếp.
2. Diễn tập thật 2 tình huống vận hành trước khi nộp:
   - Bật `KILL_SWITCH_ENABLED=true` → xác nhận hệ thống từ chối nhận run mới ngay lập tức và trả mã trạng thái bảo trì rõ ràng.
   - Gửi 1 góp ý người dùng (`thumbs_down` + lý do) qua `/feedback` hoặc CLI → xác nhận được lưu kèm `trace_id` và phiên bản model/skill để đưa vào backlog eval.

### Các bước thực hành
- [ ] Tạo `ai-factory/workflows/exporter.py` xuất kết quả run ra `MD`, `JSON`, `CSV` trong thư mục allow-list `ai-factory/exports/mvp/` (chặn path traversal bằng `Path.resolve()`).
- [ ] Tạo `ai-factory/workflows/feedback.py` lưu góp ý người dùng (`run_id`, `trace_id`, `template`, `rating`, `comment`, `pinned_model_version`, `timestamp`) vào `ai-factory/exports/logs/user-feedback.jsonl`.
- [ ] Tạo `ai-factory/workflows/cli.py` cho phép chạy 3 template MVP, chọn định dạng export, kiểm tra trạng thái kill switch, và gửi feedback từ dòng lệnh.
- [ ] Tạo `ai-factory/workflows/api.py` (FastAPI tối giản) với 4 endpoint:
  - `GET /health` (trả trạng thái hệ thống, `pinned_model_version`, `kill_switch_enabled`).
  - `POST /runs` (nhận template + input, kiểm tra kill switch, chạy pipeline + parallel review, trả `run_id`, `trace_id`, đường dẫn artifact export).
  - `GET /runs/{run_id}` (xem trạng thái, metrics trace và kết quả).
  - `POST /feedback` (ghi nhận góp ý của người dùng).
- [ ] Viết bộ tài liệu vận hành trong `ai-factory/workflows/ops/`:
  - `runbook.md`: Người phụ trách (owner), cách khởi chạy, cách theo dõi trace/metrics (monitoring), các lỗi thường gặp và bước xử lý.
  - `rollback-killswitch.md`: Cách bật/tắt kill switch trong < 1 phút và quy trình rollback phiên bản model/skill/code kèm bước kiểm chứng sau rollback.
- [ ] Viết end-to-end tests trong `ai-factory/workflows/tests/test_mvp_api_cli.py` phủ: 3 MVP templates, export MD/JSON/CSV, kill switch chặn run mới, và lưu user feedback.
- [ ] Viết hồ sơ nộp bài tại `7. Workflow/W03 - Shipped GenAI solution/report.md` gồm: link giải pháp chạy thật (CLI/API), chủ sở hữu & phiên bản model đã ghim, hướng dẫn monitoring, link runbook + rollback/kill-switch, và log chạy thực tế + feedback mẫu.

### Tự kiểm trước khi nộp (`roadmap.md` W03 — Checkpoint)
- [ ] Giải pháp chạy được từ đầu tới cuối cho nhu cầu thật (3 template MVP + export artifact).
- [ ] Có rõ người phụ trách (owner), cách theo dõi (monitoring) và quy trình rollback + kill switch.
- [ ] Đã ghim phiên bản model/CLI cố định và có kênh nhận góp ý của người dùng gắn với trace.

### Lỗi thường gặp
- Để tên model kiểu `latest` hoặc cấu hình rải rác nhiều file khiến không thể rollback chính xác khi chất lượng giảm.
- Viết runbook/kill switch chỉ trên giấy mà không cài đặt và test thử cơ chế bật tắt thật trong code.

---

## Task 4: Module Gate — Production Readiness Review (`roadmap.md`)

**Điều kiện qua module (và tốt nghiệp 100% `roadmap.md`):**
Qua đầy đủ 7 hạng mục của **Production Readiness Review**:
1. **Bộ đánh giá xanh (Eval suite green):** Toàn bộ unit/integration/e2e tests và `e2e_eval.py` đạt ngưỡng.
2. **SLO độ trễ & chi phí/quota (`ops/slo.md`):** Khai báo rõ và đo đạt thực tế (vd `p95 latency`, giới hạn token/quota mỗi run, tỷ lệ pass).
3. **Monitoring đang hoạt động:** Trace JSONL (`trace_id`, latency, tokens, stop_reason, error_rate) ghi đầy đủ và tổng hợp được báo cáo.
4. **Runbook đầy đủ (`ops/runbook.md`):** Có owner, quy trình vận hành và xử lý sự cố.
5. **Kill switch & Rollback (`ops/rollback-killswitch.md`):** Đã kiểm thử thực tế.
6. **Ghim phiên bản model (`config.py`):** Đã cố định version model/CLI/skill.
7. **Security review hoàn tất (`ops/security-review.md`):** Xác nhận xuyên suốt Phase 1–6 (0 secret trong trace, path allow-list, MCP least-privilege, taint tracking + HITL gate cho hành động không thể hoàn tác, prompt injection defense).

### Các bước thực hiện
- [ ] Tạo `ai-factory/workflows/ops/slo.md` định nghĩa SLO độ trễ, ngân sách token/quota và ngưỡng chất lượng cho 3 template MVP.
- [ ] Tạo `ai-factory/workflows/ops/security-review.md` tổng hợp kết quả kiểm tra bảo mật xuyên suốt AI Factory Core (Skills, MCP, RAG ACL, Harness Guardrails, Orchestrator, Workflows).
- [ ] Tạo và chạy `ai-factory/workflows/evals/e2e_eval.py` + chạy toàn bộ test suite toàn repo (`pytest ai-factory/`) để xác nhận 100% xanh và đạt SLO.
- [ ] Tổng hợp kết quả vào `7. Workflow/module-gate-report.md` (Production Readiness Review sign-off) kèm link tới toàn bộ bằng chứng `W01`–`W03` và `ops/`.

---

## Checklist hoàn thành Phase 6 (Chốt 100% Roadmap & AI Factory Core MVP)

- [ ] `Task 0` — Tạo `config.py` (ghim version + kill switch), `requirements.txt` và fixture đầy đủ cho 3 template MVP.
- [ ] `W01` *(Checkpoint)* — `sdlc_chain.py` + `gates.py` dừng ngay khi output bước giữa lỗi + nhánh `clarify_fallback` cho input mơ hồ.
- [ ] `W02` *(Checkpoint)* — `parallel_review.py` + `review_rubric.json` có timeout riêng từng nhánh và đối chiếu chéo theo rubric.
- [ ] `W03` *(Checkpoint)* — AI Factory Core MVP chạy thật qua CLI & FastAPI (3 templates, export MD/JSON/CSV, monitoring, runbook, rollback/kill switch, feedback log).
- [ ] `Module Gate (PRR)` — Vượt qua toàn bộ 7 tiêu chí Production Readiness Review trong `7. Workflow/module-gate-report.md`.
- [ ] Cập nhật trạng thái hoàn thành (`W01`–`W03` và Module Gate) trong [roadmap.md](./roadmap.md) và [plan.md](./plan.md) — **hoàn tất 32/32 mục roadmap** và sẵn sàng chuyển sang Phase 7+ (Platform Web UI, Auth, Sandboxes) sau khi chốt các Open Decisions ở Section 5 của [plan.md](./plan.md).
