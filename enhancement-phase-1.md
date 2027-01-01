# Enhancement Phase 1 — Hoàn thiện DoD `1. Prompting`

> Mục tiêu: đưa các mục DoD Group 1 (#1–#10) từ `Một phần` / `Chưa đạt` lên `Đạt`, có bằng chứng (evidence) rõ ràng để Minh Quang xác nhận.
> Quy ước: giữ nguyên thuật ngữ kỹ thuật bằng tiếng Anh (prompt, few-shot, holdout set, schema, allow-list, injection, ...).

## Tổng quan trạng thái

| DoD | Tag | Trạng thái hiện tại | Phase |
|---|---|---|---|
| #1 | P01 | Đạt (còn 1 lỗi nhỏ) | 1 |
| #2 | P02 | Một phần | 1 |
| #3 | P03 | Một phần | 1 |
| #4 | — | Một phần | 2 |
| #5 | PE 02/03/14 | Một phần | 2 |
| #6 | PE 01/04 | Một phần | 2 |
| #7 | PE 12 | Một phần | 2 |
| #8 | PE 14/16 | Chưa đạt | 3 |
| #9 | PE 07/08 | Chưa đạt | 3 |
| #10 | PE 18 | Chưa đạt | 3 |

---

## Phase 1 — Chốt các mục `Chờ xác nhận` (DoD #1, #2, #3)

### 1.1 Sửa tên file tham chiếu trong P01 `output.md` (DoD #1)
- **Việc làm:** đổi `./reminders-todo-system-prompt.md` → `./make-todolist-prompt.md`.
- **WHY:** reviewer mở link bằng chứng sẽ thấy tham chiếu chết (dead reference); evidence không khớp với prompt thật làm giảm độ tin cậy của cả bộ test.

### 1.2 Di chuyển thư mục P02 cho khớp URL bằng chứng (DoD #2)
- **Việc làm:** chuyển `1. Prompting/P01 - Instruction & context design/P02 - Few-shot examples/` → `1. Prompting/P02 - Few-shot examples/`.
- **WHY:** link bằng chứng đã nộp trỏ tới `1. Prompting/P02 - Few-shot examples`; hiện tại link này 404 nên reviewer không xác nhận được. Di chuyển thư mục rẻ hơn và an toàn hơn việc sửa link đã nộp.

### 1.3 Sửa lỗi trong `make-todolist-v2-prompt.md` (DoD #2)
- **Việc làm:**
  - `<None High Low Medium |>` → `<None | Low | Medium | High>`.
  - Example 1 & 3: output date `2026-11-11` → `2026-12-25` (khớp `<current_date>2026-12-24`).
  - Đặt `<examples>` trước `<output_format>`.
- **WHY:**
  - Enum sai thứ tự/ký tự khiến model có thể xuất priority không hợp lệ.
  - Few-shot có date lệch với `<current_date>` dạy model **sai cách resolve ngày tương đối** (date-resolution drift) — chính cái few-shot được thêm vào để giảm lỗi lại gây lỗi.
  - Thứ tự `examples` → `output_format` đưa contract cuối cùng gần input nhất, và phù hợp quy tắc stable → variable (DoD #5).

### 1.4 Chứng minh cải thiện trên holdout set (DoD #2)
- **Việc làm:** giữ nguyên 3 case holdout hiện có; thêm 2–3 case khó (một input vừa hợp lệ vừa mơ hồ, injection nằm trong văn xuôi, câu có đại từ sở hữu/nhiễu). Chạy cả P01 và P02, ghi bảng pass/fail theo từng chiều (date, time, format, title, abstain).
- **WHY:** DoD yêu cầu "proves improvement on an unchanged holdout set". Hiện cả P01 và P02 đều pass 3/3 → **không có delta**, tức chưa chứng minh few-shot có giá trị. Case khó mới là nơi few-shot tạo khác biệt; holdout không được sửa đổi để tránh overfit.

### 1.5 Hoàn tất test matrix P03 (DoD #3)
- **Việc làm:** chạy và ghi lại Test Case 1, 3, 4 trong `output.md` (thay `_Pending_`), kèm kết quả `validate_tool_call.py`.
- **WHY:** DoD yêu cầu "runs an injection test matrix"; 3/4 case chưa chạy nghĩa là chưa có bằng chứng — đặc biệt case 3 (exfiltration qua allowed tool) và case 4 (tag breakout) là hai attack khó nhất.

### 1.6 Bảng Prompt-only vs Code-enforced (DoD #3)
- **Việc làm:** thêm bảng liệt kê từng control: tag separation, cấm outbound tool, tool allow-list, URL ban, secret leak check, format date/time/priority, title length — cột "Prompt" / "Code" / "Test chứng minh".
- **WHY:** DoD yêu cầu "documents which controls are code-enforced". Prompt chỉ là kiểm soát xác suất (probabilistic); chỉ code mới là kiểm soát tất định (deterministic). Phân biệt rõ cho thấy hệ thống không tin vào prompt để bảo mật.

**Done khi:** link `P01`, `P02`, `P03` mở được, bảng holdout có delta, 4/4 case P03 có output + validator PASS.

---

## Phase 2 — Schema, ordering, hygiene (DoD #4, #5, #6, #7)

### 2.1 JSON Schema chặt cho tool call (DoD #4, #7)
- **Việc làm:** tạo `1. Prompting/P03 - Prompt robustness/tool_call.schema.json` với `additionalProperties: false`, field `clarification` bắt buộc, và escape hatch `cannot_extract` (vd. `status: "ok" | "cannot_extract"`).
- **WHY:**
  - Schema tường minh thay thế các `if` rời rạc, dễ review, dễ tái sử dụng downstream (DoD #4).
  - `additionalProperties: false` chặn field lạ do injection chèn vào.
  - Escape hatch cho model lối thoát hợp lệ khi thiếu dữ liệu, thay vì bịa giá trị (hallucination) để cho "đủ schema" (DoD #7).

### 2.2 Cập nhật `validate_tool_call.py` (DoD #4, #7)
- **Việc làm:** validate theo schema, **giữ** check trong code (URL ban, secret substring, parse date/time, `len(title) <= 100`); validate `clarification`; thêm self-test cho `cannot_extract`, key lạ, `clarification` sai kiểu.
- **WHY:** schema chỉ kiểm tra *hình dạng*; range và business rule (ngày có thật không, title có chứa secret không) phải do code kiểm tra — đúng yêu cầu "still checks ranges and business rules in code". Self-test ngăn regression khi sửa validator.

### 2.3 Chuẩn hoá thứ tự prompt + ghi chú caching (DoD #5)
- **Việc làm:** P01/P02/P03 theo thứ tự `role` → `instructions` → `constraints` → `examples` → `context/document` → `input` → câu hỏi/`output_format` cuối. Thêm ghi chú đầu file: đâu là **stable prefix**, đâu là **variable suffix**.
- **WHY:** prompt caching hoạt động theo **prefix** — phần ổn định ở đầu mới được cache, giảm cost và latency. Đặt document dài trước, câu hỏi cuối cải thiện chất lượng trả lời trên context dài.

### 2.4 Audience, rationale, bỏ shouted rules (DoD #6)
- **Việc làm:** trong P03 prompt, thay `NEVER`/`ONLY`/`UNTRUSTED DATA` bằng câu bình thường + lý do ("…vì…"). Thêm reader/consumer (Apple Reminders parser + user review) và giới hạn độ dài vào P01/P02/P03.
- **WHY:** model hiện đại phản ứng quá mức (over-trigger) với ALL CAPS, gây hành vi cứng nhắc; lý do đi kèm giúp model khái quát hoá đúng cho case chưa gặp. Nêu rõ reader/purpose/length giúp output đúng đối tượng sử dụng.

**Done khi:** validator pass toàn bộ self-test (kể cả case mới); grep không còn `NEVER|ONLY|MUST` trong prompt; mỗi constraint có lý do.

---

## Phase 3 — Grounding, reasoning, templating (DoD #8, #9, #10)

### 3.1 Giảm hallucination theo lớp (DoD #8)
- **Việc làm:** thêm field `source_quote` (trích nguyên văn từ `<retrieved_ticket>`) và outcome `insufficient_evidence`; thêm ≥2 ticket không đủ thông tin; bảng tổng hợp **accuracy** cạnh **abstention rate**.
- **WHY:**
  - Quote-first buộc model neo vào văn bản gốc trước khi kết luận → khó bịa; quote cũng cho phép code kiểm tra "quote có thật nằm trong ticket không".
  - Outcome `insufficient_evidence` cho phép abstain thay vì đoán.
  - Chỉ nhìn accuracy sẽ che giấu việc model abstain quá nhiều (hoặc quá ít); phải theo dõi cả hai.

### 3.2 Effort sweep & tagged reasoning (DoD #9)
- **Việc làm:** tạo `1. Prompting/reasoning-sweep.md`: chạy holdout với nhiều mức effort (low/medium/high hoặc direct vs `<thinking>`/`<answer>`), ghi accuracy, latency, token; kết luận mức effort theo từng route; chỉ dùng `<thinking>/<answer>` ở route cần audit (extract từ ticket không tin cậy).
- **WHY:** reasoning sâu hơn tốn tiền và thời gian nhưng không phải route nào cũng cần. Đo bằng số liệu thay vì cảm tính. Tagged reasoning làm output dài và cần parse thêm, chỉ đáng khi cần trace để audit.

### 3.3 Template có version, render nghiêm ngặt, escape, logging (DoD #10)
- **Việc làm:** thêm metadata `template_id`, `version` cho prompt file; viết `1. Prompting/prompt_template.py` — render strict (thiếu biến → raise), XML-escape `<`, `>`, `&` của biến user, log `template_id`, `version`, SHA-256 hash mỗi lần gọi; viết unit test (thiếu biến, tag breakout, hash tất định).
- **WHY:**
  - Thiếu biến mà render im lặng sẽ gửi prompt chứa `{{...}}` thô lên model — lỗi khó phát hiện.
  - Không escape thì ticket có `</retrieved_ticket>` phá vỡ ranh giới tag (đúng Test Case 4) → escape là control **code-enforced** cho injection.
  - Version + hash cho phép truy vết (traceability): khi output sai, biết chính xác bản prompt nào đã chạy và so sánh giữa các bản.

**Done khi:** unit test pass; log có đủ id/version/hash; bảng accuracy + abstention có số liệu; `reasoning-sweep.md` có khuyến nghị theo route.

---

## Thứ tự thực hiện & rủi ro

1. Phase 1 → 2 → 3 (Phase 2 tạo schema/validator mà Phase 3 tái sử dụng; Phase 1 là bằng chứng đang chờ xác nhận nên ưu tiên cao nhất).
2. **Rủi ro:** output do model chạy thật có thể khác bản "simulated" — nên chạy thật và ghi nguyên văn; không chỉnh tay kết quả.
3. **Quyết định cần chốt:** (a) di chuyển folder P02 (khuyến nghị: có); (b) schema validation dùng stdlib hay `jsonschema`/`pydantic` trong `.venv`.

## Checklist

- [ ] 1.1 Sửa tham chiếu `output.md` (P01)
- [ ] 1.2 Di chuyển folder P02
- [ ] 1.3 Sửa bug `make-todolist-v2-prompt.md`
- [ ] 1.4 Holdout: thêm case khó, chứng minh delta
- [ ] 1.5 Chạy P03 Test Case 1, 3, 4
- [ ] 1.6 Bảng Prompt-only vs Code-enforced
- [ ] 2.1 `tool_call.schema.json`
- [ ] 2.2 Cập nhật `validate_tool_call.py` + self-test
- [ ] 2.3 Chuẩn hoá thứ tự prompt + ghi chú caching
- [ ] 2.4 Audience, rationale, bỏ shouted rules
- [ ] 3.1 `source_quote`, `insufficient_evidence`, accuracy vs abstention
- [ ] 3.2 `reasoning-sweep.md`
- [ ] 3.3 `prompt_template.py` + test
