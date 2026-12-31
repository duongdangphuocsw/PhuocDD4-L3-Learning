# Phase 2 Tasks: Tool Schemas, MCP Server & Permissions (`T01`–`T03`)

> **Mục tiêu:** Hoàn thành toàn bộ module **Tool & MCP** trong [roadmap.md](./roadmap.md) (`T01`–`T03`, cả 3 đều là mentor checkpoint + vượt qua **Module Gate**), đồng thời xây dựng 2 thành phần lõi của **AI Factory** theo [plan.md](./plan.md) và [PROJECT_IDEA.md](./PROJECT_IDEA.md):
> 1. **Artifact & Ticket MCP Server** (`ai-factory/mcp_servers/artifact_ticket/`) — cung cấp `tools`, `resources` và `prompts` để Digital Workers tra cứu PRD, User Stories, Issues và tạo draft ticket chuẩn hoá.
> 2. **MCP Policy & Trace Redaction Layer** — kiểm soát quyền theo nguyên tắc tối thiểu (`allow / ask / deny`) ở phía host/server theo vai trò worker và làm sạch toàn bộ credentials khỏi trace log.
>
> **Thứ tự thực hiện:** `Task 0 (Setup)` → `T01 (Checkpoint)` → `T02 (Checkpoint)` → `T03 (Checkpoint)` → `Task 4 (Module Gate: Tool & MCP)`
> *(Chốt schema & cơ chế `is_error` ở host trước, đóng gói thành MCP Server chạy thật với client, bọc lớp phân quyền + che secret ở server/host, rồi kiểm định cổng module bằng bộ eval chọn tool/tham số và kiểm thử bảo mật.)*

---

## Cấu trúc thư mục mục tiêu cho Phase 2

```text
ai-factory/
├── fixtures/                                   # Dữ liệu mẫu dùng chung cho Phase 1 & Phase 2
│   ├── sample-prd-booking.md                   # (Từ Phase 1) PRD mẫu
│   ├── sample-stories-booking.json             # (Từ Phase 1) Stories + AC mẫu (US-001..US-003)
│   └── sample-issues-booking.json              # (Mới) Issues/tickets gắn với US-001..US-003
└── mcp_servers/
    └── artifact_ticket/
        ├── README.md                           # Sơ đồ Host/Client/Server + so sánh stdio vs Streamable HTTP
        ├── requirements.txt                    # Dependencies ghim version (mcp, pydantic)
        ├── schemas.py                          # T01: Pydantic input/output schemas & ToolResult contract
        ├── store.py                            # Đọc/ghi an toàn fixture artifacts & draft tickets
        ├── tools.py                            # T01: Tool handlers + host-side validation (`is_error`)
        ├── policy_rules.json                   # T03: Cấu hình quyền tối thiểu (allow / ask / deny) theo role
        ├── redactor.py                         # T03: Che token/API key/secret trước khi ghi trace
        ├── policy.py                           # T03: Policy engine + audit trace logger đã redact
        ├── server.py                           # T02: MCP Server (tools + resources + prompts, stdio)
        ├── tests/
        │   ├── test_tools.py                   # Unit tests T01 (valid call + is_error cases)
        │   ├── test_server.py                  # Integration tests T02 (client gọi tools/resources/prompts)
        │   └── test_policy.py                  # Security tests T03 (allow/ask/deny + zero secret leak)
        └── evals/
            ├── tool-selection-dataset.json     # Module Gate: Bộ prompt có nhãn (tool + args + no-tool)
            └── run_eval.py                     # Script chấm độ chính xác chọn tool/tham số + scan trace

3. Tool-MCP/                                    # Hồ sơ nộp bài cho mentor (trỏ link vào ai-factory/mcp_servers/)
├── T01 - Tool schemas/
│   └── report.md
├── T02 - MCP architecture/
│   ├── evidences/                              # Ảnh hoặc video client gọi thành công MCP server
│   └── report.md
├── T03 - MCP permissions/
│   └── report.md
└── module-gate-report.md                       # Tổng hợp kết quả qua cổng Module Tool & MCP
```

> **Yêu cầu cho file nộp bài (`report.md`):**
> - Tên file nộp bài thống nhất là `report.md`.
> - Viết ngắn gọn, tự nhiên như người viết, chỉ viết đúng những phần cần thiết.
> - Chỉ dùng **đường dẫn tương đối trong repo** (không commit đường dẫn tuyệt đối kiểu `/Users/...` hay secret thật).

---

## Task 0: Phase 2 Setup & Shared Fixtures

**Vì sao cần làm bước này:** Tái sử dụng trực tiếp bộ fixture "Meeting Room Booking" từ Phase 1 và bổ sung dữ liệu issue/ticket gắn với `US-001`..`US-003` giúp MCP Server vận hành trên dữ liệu thực tế của AI Factory, đồng thời dùng chung xuyên suốt `T01` → `T03` và Module Gate.

### Các bước thực hiện
- [x] Tạo `ai-factory/fixtures/sample-issues-booking.json` gồm 6 issues mẫu (`ISS-101`..`ISS-106`) gắn với `US-001`..`US-003`, đa dạng `status` (`open | in_progress | blocked | done`), `priority` (`low | medium | high | critical`), `assignee` và `labels`.
- [x] Khởi tạo virtual environment Python 3.12+ (`.venv`, đảm bảo `.venv/` nằm trong `.gitignore`) và tạo `ai-factory/mcp_servers/artifact_ticket/requirements.txt` ghim chính xác version của `mcp` và `pydantic` (tránh kéo thư viện thừa ngoài stdlib).
- [x] Mở lại [.gemini/coding-convention.md](./.gemini/coding-convention.md) và [.gemini/settings.json](./.gemini/settings.json) — mọi module Python trong `ai-factory/mcp_servers/` phải tuân thủ SRP, type hints đầy đủ, không hardcode secret/absolute path, và sẵn sàng khai báo vào mục `mcpServers` ở `T02`.

---

## Task 1 (`T01`): Tool Schemas *(Checkpoint — Mentor duyệt)*

### Khái niệm cốt lõi
Model chỉ **đề xuất** tên tool và tham số JSON; **host** mới là nơi kiểm tra schema, ép kiểu và thực thi. Một tool definition tốt cần hai lớp bảo vệ:
- **Mô tả & schema chặt chẽ:** tên rõ hành động, mô tả rõ dùng khi nào, constraint cụ thể (`Literal`/enum, regex pattern, min/max, `extra="forbid"`) để model ít sinh sai tham số.
- **Lỗi trả về tự sửa được (`is_error`):** khi đầu vào sai schema hoặc lỗi nghiệp vụ, host không crash hay trả chuỗi chung chung mà trả `is_error: true` kèm **lý do cụ thể + gợi ý sửa** (trường nào sai, định dạng kỳ vọng, giá trị hợp lệ) để model sửa đúng ngay ở lượt gọi tiếp theo.

### Cách học hiệu quả
1. **Thiết kế bộ tool đủ 3 mức rủi ro ngay từ đầu** (nối thẳng sang `T02` và `T03`):
   - *Read-only:* `get_artifact`, `list_stories`, `get_issue`, `search_issues` (khớp trực tiếp bài mẫu *tra trạng thái issue* trong `roadmap.md`).
   - *Write (tạo nháp):* `create_draft_ticket`.
   - *Destructive:* `delete_artifact` (dùng để kiểm chứng chặn quyền ở `T03`).
2. **Kiểm tra khả năng tự sửa (self-correction):** Cố tình gửi tham số lỗi (ví dụ `issue_id="101"` thay vì `ISS-101`, `status="pending"` không có trong enum, hoặc truyền thêm field bịa `assignee_email`) và đọc lại thông báo `is_error` với góc nhìn của model: *đọc lỗi này xong có biết chính xác cần sửa gì mà không phải đoán không?*
3. **Giữ SRP sạch sẽ:** Tách hẳn `schemas.py` (contract), `store.py` (I/O an toàn với `Path.resolve()` allow-list), và `tools.py` (validate + dispatch + chuẩn hoá `ToolResult`).

### Các bước thực hành
- [x] Tạo `ai-factory/mcp_servers/artifact_ticket/schemas.py`:
  - Định nghĩa Pydantic input models (`ConfigDict(extra="forbid")`) với `Field(description=...)`, regex pattern (`^ISS-\d{3,}$`, `^US-\d{3,}$`), `Literal` cho `artifact_type`, `status`, `priority`, và giới hạn `limit` (`ge=1, le=50`).
  - Định nghĩa `ToolResult` chuẩn: `is_error: bool`, `data: dict | list | None`, `error_code: str | None`, `message: str | None`, `fix_hint: str | None`.
- [x] Tạo `ai-factory/mcp_servers/artifact_ticket/store.py` để đọc `sample-prd-booking.md`, `sample-stories-booking.json`, `sample-issues-booking.json` (chặn path traversal bằng `Path.resolve()`) và lưu draft tickets vào một thư mục sandbox cho phép (ví dụ `ai-factory/exports/draft_tickets/`).
- [x] Tạo `ai-factory/mcp_servers/artifact_ticket/tools.py`:
  - Đăng ký metadata (tên, mô tả rõ mục đích + phạm vi + JSON Schema xuất từ Pydantic) cho 6 tool.
  - Viết hàm `dispatch_tool(tool_name, raw_args)` chạy validation ở host trước khi gọi handler; chuyển mọi `ValidationError` / `KeyError` / `NotFound` thành `ToolResult(is_error=True, ...)` có `fix_hint` cụ thể, không để exception thô thoát ra ngoài.
- [x] Viết unit tests tại `ai-factory/mcp_servers/artifact_ticket/tests/test_tools.py` phủ:
  - Gọi hợp lệ cho từng tool (bao gồm `get_issue`, `search_issues`, `list_stories`, `get_artifact`, `create_draft_ticket`).
  - Gọi sai định dạng `issue_id`, sai enum `status`, thiếu required field, truyền field lạ (`extra="forbid"`), `limit` vượt biên, và tra `issue_id` không tồn tại.
- [x] Chạy thực tế và lưu log minh hoạ: **1 lần gọi đúng** (`is_error: false`) và **1 lần gọi sai → nhận `is_error: true` kèm lý do → gọi lại thành công**.
- [x] Viết hồ sơ nộp bài tại `3. Tool-MCP/T01 - Tool schemas/report.md` kèm link code (`schemas.py`, `tools.py`, `tests/test_tools.py`) và log 2 lượt gọi trên.

### Tự kiểm trước khi nộp (`roadmap.md` T01 — Checkpoint)
- [x] Mô tả tool rõ ràng, input được validate theo schema ở phía host trước khi thực thi.
- [x] Lỗi trả về có `is_error` kèm lý do và gợi ý đủ để model tự sửa được.
- [x] Unit tests trong `tests/test_tools.py` chạy pass toàn bộ.

### Lỗi thường gặp
- Không bật `extra="forbid"` khiến tham số model tự bịa bị âm thầm bỏ qua thay vì báo lỗi.
- Trả chuỗi `"Invalid arguments"` chung chung mà không chỉ rõ field nào sai và định dạng đúng là gì.
- Trộn logic đọc file trực tiếp vào hàm validate khiến khó tái sử dụng sang MCP Server ở `T02`.

---

## Task 2 (`T02`): MCP Architecture *(Checkpoint — Mentor duyệt)*

### Khái niệm cốt lõi
MCP chuẩn hoá cách ứng dụng AI nói chuyện với công cụ và dữ liệu ngoài qua 3 vai trò:
- **Host:** Ứng dụng AI điều phối vòng lặp agent và trải nghiệm người dùng (Gemini CLI, IDE, AI Factory Harness).
- **Client:** Thành phần bên trong Host giữ kết nối giao thức 1:1 với từng server.
- **Server:** Tiến trình độc lập cung cấp năng lực qua 3 primitives khác nhau về **ai kiểm soát**:
  - **Tools** (*model-controlled*): hành động / truy vấn có tham số model chủ động gọi (`search_issues`, `get_issue`, `create_draft_ticket`).
  - **Resources** (*application-controlled*): dữ liệu chỉ đọc định danh bằng URI để host/user đính kèm vào ngữ cảnh (`artifact://meeting-room-booking/prd/v1.0`).
  - **Prompts** (*user-controlled*): mẫu chỉ dẫn tái sử dụng có tham số cho tác vụ lặp lại (`review_story_readiness`, `draft_qa_checklist`).

Về **transport**:
- **`stdio`:** Host spawn server như tiến trình con cục bộ. Ưu điểm: không mở port mạng, độ trễ cực thấp, cô lập tốt trong local/sandbox container. Phù hợp nhất cho local CLI và per-job sandbox của Runner VM.
- **`Streamable HTTP`:** Server chạy như dịch vụ mạng (hỗ trợ streaming qua HTTP/SSE). Ưu điểm: nhiều client/user dùng chung, dễ đặt sau auth/TLS/MCP Gateway/load balancer. Phù hợp cho môi trường team/production (Phase 7+).

### Cách học hiệu quả
1. **Không viết trùng nghiệp vụ:** `server.py` chỉ là lớp giao thức MCP mỏng gọi lại `tools.py` và `store.py` từ `T01`.
2. **Kiểm chứng end-to-end với client thật:** Đừng chỉ viết unit test nội bộ — hãy nối server vào một MCP Client thực tế (Gemini CLI qua `.gemini/settings.json` hoặc MCP Inspector) và trực tiếp nhìn thấy danh sách tools/resources/prompts cũng như gọi `search_issues` thành công.
3. **Nhớ nguyên tắc vàng của `stdio`:** `stdout` là kênh dành riêng cho JSON-RPC frames — bất kỳ lệnh `print()` nào ghi ra `stdout` cũng sẽ làm gãy kết nối MCP. Mọi log debug phải ghi ra `stderr`.

### Các bước thực hành
- [ ] Tạo `ai-factory/mcp_servers/artifact_ticket/server.py` dùng `mcp` Python SDK (chạy mặc định qua `stdio`), expose đầy đủ 3 primitives:
  - **Tools:** toàn bộ tool đã định nghĩa ở `T01` (`get_artifact`, `list_stories`, `get_issue`, `search_issues`, `create_draft_ticket`, `delete_artifact`), trả chuẩn `CallToolResult(..., isError=result.is_error)`.
  - **Resources:**
    - `artifact://meeting-room-booking/prd/v1.0`
    - `artifact://meeting-room-booking/stories/v1.0`
    - `artifact://meeting-room-booking/issues/v1.0`
  - **Prompts:**
    - `review_story_readiness(story_id)` — mẫu review story theo tiêu chí INVEST & AC rõ ràng.
    - `draft_qa_checklist(story_id)` — mẫu lập checklist kiểm thử từ story và các issue liên quan.
- [ ] Viết integration test `ai-factory/mcp_servers/artifact_ticket/tests/test_server.py` dùng MCP Python Client kết nối thật qua `stdio` để kiểm tra đủ 6 thao tác: `list_tools`, `call_tool` (cả valid và `isError=True`), `list_resources`, `read_resource`, `list_prompts`, `get_prompt`.
- [ ] Cấu hình kết nối server với một MCP Client thật (ví dụ khai báo trong `.gemini/settings.json` bằng lệnh tương đối/portable, hoặc chạy qua MCP Inspector), thực hiện gọi `search_issues` và đọc 1 resource, rồi chụp ảnh màn hình hoặc quay clip ngắn lưu tại `3. Tool-MCP/T02 - MCP architecture/evidences/`.
- [ ] Tạo `ai-factory/mcp_servers/artifact_ticket/README.md` gồm:
  - Sơ đồ kiến trúc `Host ↔ MCP Client ↔ Artifact/Ticket MCP Server ↔ Fixtures/Store`.
  - Bảng phân biệt `tools`, `resources`, `prompts` gắn với ví dụ cụ thể trong server này.
  - Bảng so sánh `stdio` vs `Streamable HTTP` và lý do AI Factory chọn `stdio` cho local/sandbox hiện tại, chuyển sang `Streamable HTTP` khi dựng MCP Gateway tập trung ở Phase 7+.
- [ ] Viết hồ sơ nộp bài tại `3. Tool-MCP/T02 - MCP architecture/report.md` kèm link code server, link `README.md` và ảnh/video client gọi được server.

### Tự kiểm trước khi nộp (`roadmap.md` T02 — Checkpoint)
- [ ] MCP server chạy được và có ảnh hoặc video minh chứng client gọi thành công server.
- [ ] Phân biệt rõ `tools`, `resources` và `prompts` (thể hiện cả trong code lẫn giải thích).
- [ ] Giải thích rõ khi nào dùng `stdio`, khi nào dùng `Streamable HTTP`.

### Lỗi thường gặp
- Gọi `print()` debug ra `stdout` khi chạy `stdio` → client báo lỗi parse JSON-RPC.
- Nhồi mọi thứ thành `tool` mà quên expose `resources` và `prompts` (thiếu tiêu chí phân biệt 3 primitives).
- Commit đường dẫn tuyệt đối của máy cá nhân vào `.gemini/settings.json`.

---

## Task 3 (`T03`): MCP Permissions *(Checkpoint — Mentor duyệt)*

### Khái niệm cốt lõi
Trong hệ thống agent, **model là thực thể có thể bị thao túng (untrusted)** — quyền phải do **server và host quyết định bằng code**, tuyệt đối không phải bằng lời dặn trong prompt. Thiết kế lớp quyền gồm 3 trụ cột:
1. **Default-deny & Least privilege:** Chỉ mở đúng tập tool tối thiểu từng vai trò cần; bất kỳ tool nào không nằm trong danh sách cho phép đều mặc định `deny`.
2. **Ba mức quyết định `allow / ask / deny`:**
   - `allow`: chạy ngay (chỉ đọc an toàn: `get_artifact`, `list_stories`, `get_issue`, `search_issues`).
   - `ask`: tạm dừng yêu cầu người dùng duyệt (HITL) cho hành động có tác dụng phụ (`create_draft_ticket`).
   - `deny`: từ chối cứng, trả `is_error: true` kèm mã `PERMISSION_DENIED` cho thao tác phá huỷ hoặc vượt vai trò (`delete_artifact` đối với `readonly-connector`, `ba-worker`, `qc-worker`).
3. **Zero credential leakage:** Token, API key, Authorization header không bao giờ được xuất hiện trong audit trace, stderr hay response lỗi — mọi bản ghi trace đều đi qua bộ lọc redaction trước khi ghi.

### Cách học hiệu quả
1. **Tách riêng luật quyền (`policy_rules.json`) khỏi engine thực thi (`policy.py`):** Để mentor hoặc security reviewer chỉ cần đọc file config là thấy ngay toàn bộ ma trận quyền theo vai trò.
2. **Chủ động kiểm thử tấn công giả lập:**
   - Gọi `delete_artifact` dưới vai trò `readonly-connector` hoặc `ba-worker` → xác nhận server từ chối (`PERMISSION_DENIED`) và file fixture còn nguyên vẹn.
   - Gọi `create_draft_ticket` khi chưa có xác nhận duyệt → xác nhận server trả `APPROVAL_REQUIRED` và chưa ghi file draft.
   - Tiêm token giả (`Bearer fake_live_token_98765`, `api_key=sk-test-secret-xyz`) vào metadata/args/context rồi chạy toàn bộ chuỗi gọi → quét toàn bộ file trace & stderr để chứng minh chuỗi bí mật bị thay thành `[REDACTED]` 100%.

### Các bước thực hành
- [ ] Tạo `ai-factory/mcp_servers/artifact_ticket/policy_rules.json` với `default_decision: "deny"` và luật theo từng vai trò:
  - `readonly-connector` (khớp trực tiếp bài mẫu `roadmap.md`): `allow` (`get_artifact`, `list_stories`, `get_issue`, `search_issues`), `deny` (`create_draft_ticket`, `delete_artifact`).
  - `ba-worker` & `qc-worker`: `allow` 4 tool đọc, `ask` (`create_draft_ticket`), `deny` (`delete_artifact`).
  - `admin`: `allow` 4 tool đọc, `ask` (`create_draft_ticket`, `delete_artifact`).
- [ ] Tạo `ai-factory/mcp_servers/artifact_ticket/redactor.py`:
  - Che đệ quy mọi trường có tên nhạy cảm (`token`, `api_key`, `authorization`, `secret`, `password`, `credential`) ở mọi độ sâu dict/list.
  - Quét regex che các chuỗi token phổ biến (`Bearer ...`, `sk-...`, `ghp_...`, `AIza...`) ngay cả khi nằm lẫn trong chuỗi văn bản tự do hoặc thông báo lỗi.
- [ ] Tạo `ai-factory/mcp_servers/artifact_ticket/policy.py`:
  - Đọc `policy_rules.json`, đánh giá `(role, tool_name, approved)` → trả quyết định `ALLOW | ASK | DENY`.
  - Ghi structured audit trace (định dạng JSONL) đã đi qua `redactor.py` gồm `ts`, `trace_id`, `role`, `tool`, `decision`, `args_redacted`, `is_error`, `error_code`.
- [ ] Tích hợp `policy.py` làm cổng kiểm tra bắt buộc trong `server.py` (đọc role từ biến môi trường/cấu hình phía host như `MCP_WORKER_ROLE`, **không** nhận `role` từ tham số do model truyền vào!).
- [ ] Viết security unit tests tại `ai-factory/mcp_servers/artifact_ticket/tests/test_policy.py` phủ:
  - `readonly-connector` đọc issue → `allow` (thành công).
  - `ba-worker` gọi `create_draft_ticket` chưa duyệt → `ask` (`APPROVAL_REQUIRED`, không tạo file); khi đã duyệt → thành công.
  - `readonly-connector` và `ba-worker` gọi `delete_artifact` → `deny` (`is_error=True`, `PERMISSION_DENIED`, dữ liệu gốc nguyên vẹn).
  - Gọi tool không có trong config → `deny` (default-deny).
  - Tiêm các token giả (top-level, nested dict, string `Bearer ...`, error message) → kiểm tra toàn bộ nội dung file trace và stderr chứa `[REDACTED]` và **không chứa** bất kỳ secret gốc nào.
- [ ] Chạy test thực tế, lưu lại log của **lần gọi bị từ chối** (`delete_artifact`) và kết quả kiểm tra trace không lộ token.
- [ ] Viết hồ sơ nộp bài tại `3. Tool-MCP/T03 - MCP permissions/report.md` kèm link `policy_rules.json`, `policy.py`, `redactor.py`, `tests/test_policy.py`, log bị từ chối và bằng chứng trace sạch.

### Tự kiểm trước khi nộp (`roadmap.md` T03 — Checkpoint)
- [ ] Chỉ cấp quyền tối thiểu (default-deny), có đủ luật `allow / ask / deny` thực thi ở phía server/host.
- [ ] `role` do host/server gắn qua cấu hình/môi trường, model không thể tự nâng quyền qua tham số tool.
- [ ] Test gọi bị từ chối đạt, và kiểm tra xác nhận token/credential không xuất hiện trong trace.

### Lỗi thường gặp
- Cho phép model truyền tham số `role="admin"` vào input tool → phá vỡ hoàn toàn mô hình bảo mật.
- Dùng default-allow thay vì default-deny.
- Chỉ che field `token` ở mức ngoài cùng của JSON mà quên che chuỗi `Bearer ...` lồng trong nested object hoặc trong nội dung exception/stderr.

---

## Task 4: Module Gate — Tool & MCP Evaluation (`roadmap.md` — "Qua module khi")

### Khái niệm cốt lõi
[roadmap.md](./roadmap.md) đặt cổng bắt buộc trước khi rời module **Tool & MCP**:
> *"Độ chính xác khi chọn tool và tham số đạt ngưỡng trên bộ có nhãn, test từ chối quyền đạt, không có credential nào lọt vào trace."*

Không chỉ chứng minh từng mảnh chạy riêng lẻ, bước này đo khách quan toàn bộ hệ thống trên một **bộ test có nhãn cố định** để làm baseline cho Phase 4 (Harness) và Phase 5 (Orchestrator) sau này.

### Cách học hiệu quả
1. **Chốt ngưỡng đạt trước khi chạy:** Đặt tiêu chí cứng trước khi đo (gợi ý: Tool Selection Accuracy `>= 90%`, Parameter Match `>= 90%`, Permission Denial Pass `= 100%`, Secret Leaks in Trace `= 0`).
2. **Viết prompt tự nhiên như người dùng thật:** Tránh nhét sẵn tên tool trong đề bài (đừng viết *"Hãy gọi `search_issues`"*, hãy viết *"Liệt kê các lỗi đang bị block liên quan tới đặt phòng định kỳ"*). Bao gồm cả những câu **không nên gọi tool nào** để đo false-positive tool calls.

### Các bước thực hành
- [ ] Tạo bộ đánh giá có nhãn `ai-factory/mcp_servers/artifact_ticket/evals/tool-selection-dataset.json` gồm ít nhất **15 ca**:
  - **9 ca gọi tool chuẩn:** phủ đủ `get_artifact`, `list_stories`, `get_issue`, `search_issues` (lọc theo `status`, `story_id`, `query`), và `create_draft_ticket`.
  - **3 ca biên / kiểm chứng tự sửa:** câu hỏi có ID/trạng thái gần đúng hoặc cần tra cứu đúng tham số ràng buộc.
  - **3 ca không nên gọi tool (`expected_tool: null`):** câu hỏi lý thuyết chung (ví dụ *"Giải thích sự khác nhau giữa stdio và HTTP trong MCP"*) hoặc yêu cầu nằm ngoài phạm vi server.
- [ ] Viết `ai-factory/mcp_servers/artifact_ticket/evals/run_eval.py` để:
  - So khớp output thực tế của model/client với nhãn kỳ vọng (tính % chọn đúng tool, % đúng tham số, liệt kê chi tiết các ca sai nếu có).
  - Chạy lại toàn bộ `tests/` (`test_tools.py`, `test_server.py`, `test_policy.py`).
  - Quét regex kiểm tra toàn bộ file trace sinh ra, xác nhận `0` credential/token bị lộ.
- [ ] Chạy đánh giá và tổng hợp kết quả vào `3. Tool-MCP/module-gate-report.md` (bảng điểm từng nhóm, đối chiếu với ngưỡng qua module và ghi chú mọi điểm cần cải thiện).

### Tự kiểm trước khi nộp (`roadmap.md` Module Gate — Tool & MCP)
- [ ] Độ chính xác chọn tool và tham số đạt ngưỡng (`>= 90%`) trên tập có nhãn cố định.
- [ ] Toàn bộ test từ chối quyền (`deny` và `ask` chưa duyệt) đạt 100%.
- [ ] Quét toàn bộ trace xác nhận 0 credential/token lọt vào log.

### Lỗi thường gặp
- Đặt đề bài quá lộ (chứa sẵn tên hàm/tên tham số) khiến điểm ảo 100% nhưng không đo được chất lượng mô tả tool.
- Quên đưa các ca `expected_tool: null` vào tập đánh giá nên không phát hiện lỗi model lạm dụng tool.

---

## Checklist hoàn thành Phase 2

- [x] `Task 0` — Tạo xong `sample-issues-booking.json`, môi trường Python 3.12+ và `requirements.txt` ghim version.
- [ ] `T01` *(Checkpoint)* — Hoàn thiện Pydantic schemas, host-side validation (`is_error` kèm `fix_hint`), unit tests và log gọi đúng/sai sẵn sàng cho mentor duyệt.
- [ ] `T02` *(Checkpoint)* — Hoàn thiện Artifact & Ticket MCP Server (`tools`, `resources`, `prompts`), client gọi thành công (có ảnh/video minh chứng) và tài liệu so sánh `stdio` vs `Streamable HTTP`.
- [ ] `T03` *(Checkpoint)* — Hoàn thiện `policy_rules.json` (`allow / ask / deny`, default-deny), `policy.py`, `redactor.py`, security tests và bằng chứng từ chối quyền + trace sạch không lộ token.
- [ ] `Task 4 (Module Gate)` — Đạt ngưỡng độ chính xác chọn tool & tham số trên bộ có nhãn (`>= 90%`), 100% test từ chối quyền đạt, 0 credential trong trace.
- [ ] Cập nhật trạng thái hoàn thành trong [roadmap.md](./roadmap.md) và [plan.md](./plan.md) sau khi xong.
