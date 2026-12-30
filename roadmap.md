# L3 Learning Roadmap

## Mục lục

- [Prompt & Skill](#prompt--skill)
  - [Prompting](#prompting) (P01–P03)
  - [Skill](#skill) (S03–S07)
  - [Tool & MCP](#tool--mcp) (T01–T03)
- [Agent](#agent)
  - [Core Agent](#core-agent) (A01–A08)
  - [Multi-agent](#multi-agent) (M01–M03)
  - [Orchestrator](#orchestrator) (O01–O03)
- [Workflow & RAG](#workflow--rag)
  - [Workflow](#workflow) (W01–W03)
  - [Harness](#harness) (H01–H02)
  - [RAG](#rag) (R01–R02)

---

# Prompt & Skill

## Prompting

### P01: Instruction & context design
> **Trạng thái:** ✅ Đã xong | **Loại:** Checkpoint (mentor duyệt)

Ghép nhiệm vụ, bối cảnh, ràng buộc và định dạng output thành một prompt kiểm được.
**Bài mẫu:** Trích acceptance criteria ra JSON.

**Cần nộp:** Link repo hoặc tài liệu có prompt, kèm 5 output mẫu đúng schema.

**Tiêu chí:**
- [x] Tách rõ system prompt, chỉ dẫn và dữ liệu, ví dụ bằng thẻ XML
- [x] Chỉ dẫn cụ thể, kiểm được và có nêu lý do của từng ràng buộc

### P02: Few-shot examples
> **Trạng thái:** ✅ Đã xong | **Loại:** Checkpoint (mentor duyệt)

Dùng ví dụ để output ổn định.
**Bài mẫu:** Phân loại bug report.

**Cần nộp:** Link prompt có ví dụ, tập holdout và bảng so sánh ít nhất hai phiên bản.

**Tiêu chí:**
- [x] Có 3 đến 5 ví dụ đa dạng, đúng hệt định dạng output cần nhận
- [x] Có tập holdout cố định để so các phiên bản prompt

### P03: Prompt robustness
> **Trạng thái:** ✅ Đã xong | **Loại:** Checkpoint (mentor duyệt)

Nội dung không tin cậy không được ghi đè chỉ dẫn tin cậy.
**Bài mẫu:** Lệnh độc nằm trong ticket được truy xuất.

**Cần nộp:** Link bộ ca tấn công đã thử, kèm kết quả từng ca và validator đang dùng.

**Tiêu chí:**
- [x] Phân biệt được prompt injection trực tiếp và gián tiếp
- [x] Đã thử tấn công, output vẫn được kiểm bằng validator

> **Qua module khi:** Ít nhất 90% output đúng schema trên bộ đánh giá (ngưỡng do team đặt) và tốt hơn rõ so với phiên bản prompt trước trên tập holdout.

---

## Skill

### S03: Skill testing & safety
> **Trạng thái:** ✅ Đã xong

Kiểm thử skill trước khi chia sẻ cho team.
**Bài mẫu:** Skill deploy từ chối môi trường không hợp lệ.

**Cần nộp:** Link bộ ca kiểm thử và bảng kết quả trước, sau khi có skill.

**Tự kiểm trước khi nộp:**
- [x] Đo baseline khi chưa có skill, rồi so sau khi có
- [x] Có ca kiểm thử nên kích hoạt và không nên kích hoạt
- [x] Script và thư viện đi kèm đã được review

### S04: Description & trigger engineering
> **Trạng thái:** ✅ Đã xong

Viết mô tả để agent chọn đúng skill cho đúng việc.
**Bài mẫu:** Skill review file `.jmx` im lặng khi được hỏi lý thuyết load testing.

**Tự kiểm trước khi nộp:**
- [x] Mô tả có: làm gì, dùng khi nào, không dùng khi nào nếu có skill gần giống
- [x] Skill im lặng với các câu hỏi không liên quan

### S05: Skill runtime: tools, scripts & permissions
> **Trạng thái:** ✅ Đã xong | **Loại:** Checkpoint (mentor duyệt)

Skill chạy bằng công cụ và quyền của agent. Chọn mức tự do phù hợp với rủi ro của việc.

**Cần nộp:** Link skill có script, kèm bảng quyền: dùng quyền nào, vì sao cần.

**Tự kiểm trước khi nộp:**
- [x] Giải thích được skill đang dùng quyền nào và vì sao
- [x] Thao tác dễ hỏng hoặc phá huỷ chạy bằng script cố định, không để agent tự ứng biến

### S06: Skill instructions: workflows & feedback loops
> **Trạng thái:** ✅ Đã xong

Viết phần thân skill như cách một người giỏi làm việc đó.
**Bài mẫu:** Skill sinh test case.

**Cần nộp:** Link `SKILL.md` có đủ các bước, kèm log một lần chạy có vòng sửa lỗi.

**Tự kiểm trước khi nộp:**
- [x] Có các bước theo thứ tự và điểm ra quyết định
- [x] Vòng kiểm tra rồi sửa có giới hạn số lần

### S07: Skill distribution & lifecycle
> **Trạng thái:** ✅ Đã xong | **Loại:** Checkpoint (mentor duyệt)

Quản lý skill như quản lý code: có chủ, có phiên bản, có ngày ngừng dùng.

**Cần nộp:** Link PR thay đổi skill, có changelog và kết quả đánh giá.

**Tự kiểm trước khi nộp:**
- [x] Skill có người phụ trách, phiên bản và changelog
- [x] Thay đổi đi qua PR review kèm kết quả đánh giá

---

## Tool & MCP

### T01: Tool schemas
> **Loại:** Checkpoint (mentor duyệt)

Model đề xuất tool và tham số, host kiểm tra rồi mới chạy.
**Bài mẫu:** Tra trạng thái issue.

**Cần nộp:** Link code định nghĩa tool, kèm log một lần gọi đúng và một lần trả lỗi.

**Tiêu chí:**
- [ ] Mô tả tool rõ ràng, input được validate theo schema
- [ ] Lỗi trả về là `is_error` kèm lý do để model sửa được

### T02: MCP architecture
> **Loại:** Checkpoint (mentor duyệt)

Hiểu vai trò host, client, server và dựng được một MCP server đơn giản.
**Bài mẫu:** Server tìm kiếm issue.

**Cần nộp:** Link repo MCP server, kèm ảnh hoặc video client gọi được server.

**Tiêu chí:**
- [ ] Phân biệt được tools, resources và prompts
- [ ] Giải thích được khi nào dùng stdio, khi nào dùng Streamable HTTP

### T03: MCP permissions
> **Loại:** Checkpoint (mentor duyệt)

Quyền do server và host quyết định, không phải do model.
**Bài mẫu:** Connector chỉ đọc từ chối lệnh xoá.

**Cần nộp:** Link cấu hình quyền, kèm log lần gọi bị từ chối.

**Tiêu chí:**
- [ ] Chỉ cấp quyền tối thiểu, có luật allow / ask / deny
- [ ] Test gọi bị từ chối đạt, token không xuất hiện trong trace

> **Qua module khi:** Độ chính xác khi chọn tool và tham số đạt ngưỡng trên bộ có nhãn, test từ chối quyền đạt, không có credential nào lọt vào trace.

---

# Agent

## Core Agent

### A01: Agent loop
> **Loại:** Checkpoint (mentor duyệt)

Vòng lặp quan sát, gọi tool, đánh giá và dừng.
**Bài mẫu:** Gỡ lỗi CI.

**Cần nộp:** Link code vòng lặp agent, kèm log một lần dừng đúng giới hạn.

**Tiêu chí:**
- [ ] Có giới hạn số lượt, token và thời gian
- [ ] Xử lý rõ từng stop reason, không lỗi âm thầm

### A02: Planning & state
> **Loại:** Checkpoint (mentor duyệt)

Giữ mục tiêu và trạng thái qua nhiều bước.
**Bài mẫu:** Refactor nhiều file.

**Cần nộp:** Link file kế hoạch và trạng thái, kèm log chạy tiếp sau khi dừng giữa chừng.

**Tiêu chí:**
- [ ] Kế hoạch và tiến độ được lưu ra file
- [ ] Dừng giữa chừng vẫn tiếp tục được từ checkpoint

### A03: Agent evaluation
> **Loại:** Checkpoint (mentor duyệt)

Đánh giá kết quả và độ an toàn tách riêng trước khi triển khai.

**Cần nộp:** Link bộ nhiệm vụ đánh giá, cách chấm và bảng kết quả.

**Tiêu chí:**
- [ ] Có bộ nhiệm vụ đại diện và cách chấm rõ ràng
- [ ] Phân biệt được `pass@k` và `pass^k`

### A04: Agent runtime & tool belt
> **Loại:** Checkpoint (mentor duyệt)

Chọn giữa tự viết vòng lặp và dùng harness có sẵn.

**Cần nộp:** Link cấu hình runtime và danh sách tool, kèm lý do chọn.

**Tiêu chí:**
- [ ] Bộ tool nhỏ nhất đủ giải quyết việc, mặc định chỉ đọc
- [ ] Tách chế độ lập kế hoạch và chế độ thực thi cho việc rủi ro

### A05: Context engineering & memory
> **Loại:** Checkpoint (mentor duyệt)

Chọn phần thông tin ít nhất mà đủ cho mỗi bước.

**Cần nộp:** Link bản ghi số token trước và sau khi dọn ngữ cảnh.

**Tiêu chí:**
- [ ] Chỉ nạp nội dung khi cần, bỏ kết quả tool đã cũ
- [ ] Quyết định quan trọng nằm trong file, không chỉ trong hội thoại

### A06: Guardrails: hooks, permissions & human-in-the-loop
> **Loại:** Checkpoint (mentor duyệt)

Chốt chặn bằng code, chạy bất kể model quyết định gì.
**Bài mẫu:** Hook chặn `rm -rf`.

**Cần nộp:** Link hook hoặc cấu hình quyền, kèm log một hành động bị chặn.

**Tiêu chí:**
- [ ] Luật bắt buộc nằm trong hook hoặc quyền, không nằm trong prompt
- [ ] Hành động không thể hoàn tác cần người duyệt

### A07: Subagents
> **Loại:** Checkpoint (mentor duyệt)

Giao việc phụ cho agent con có ngữ cảnh riêng.
**Bài mẫu:** Agent đọc log rồi trả về tóm tắt nguyên nhân.

**Cần nộp:** Link mô tả các subagent, kèm log một lần giao việc và kết quả trả về.

**Tiêu chí:**
- [ ] Mỗi subagent có mô tả hẹp, ít tool và định dạng output rõ
- [ ] Chỉ chạy song song các việc độc lập

### A08: Observability & failure modes
> **Loại:** Checkpoint (mentor duyệt)

Ghi vết từng lượt gọi và phân loại lỗi của agent.

**Cần nộp:** Link trace của vài lần chạy, kèm bảng phân loại lỗi đã gặp.

**Tiêu chí:**
- [ ] Mỗi lần chạy có trace ID, ghi tool, token, độ trễ và lý do dừng
- [ ] Mỗi loại lỗi gặp phải trở thành một ca đánh giá

> **Qua module khi:** Đạt `pass^k` ở mức đã thống nhất, bộ regression xanh, không có hành động không thể hoàn tác nào chạy khi chưa được duyệt, chi phí và độ trễ trong ngân sách.

---

## Multi-agent
> _Đọc tài liệu_

### M01: Agent multiplexing
> **Loại:** Checkpoint (mentor duyệt)

Chạy 2 đến 4 phiên agent song song với ngữ cảnh tách biệt.
**Bài mẫu:** Test, tài liệu và review API cùng lúc.

**Cần nộp:** Link các branch của từng phiên, kèm kết quả sau khi gộp.

**Tiêu chí:**
- [ ] Mỗi phiên có worktree hoặc branch riêng
- [ ] Không có hai phiên cùng sửa một file

### M02: Delegation contracts
> **Loại:** Checkpoint (mentor duyệt)

Giao việc bằng một bản mô tả đủ để agent con tự làm.

**Cần nộp:** Link bản giao việc và kết quả agent con trả về.

**Tiêu chí:**
- [ ] Bản giao việc có mục tiêu, phạm vi, input, tool, output và điều kiện dừng
- [ ] Agent con trả kết quả kèm bằng chứng

### M03: Result reconciliation
> **Loại:** Checkpoint (mentor duyệt)

Gộp kết quả song song khi chúng mâu thuẫn.
**Bài mẫu:** Hai đề xuất API không khớp nhau.

**Cần nộp:** Link hai kết quả mâu thuẫn, quyết định cuối và bằng chứng.

**Tiêu chí:**
- [ ] Có một người chịu trách nhiệm tích hợp
- [ ] Mâu thuẫn được xử lý bằng test hoặc bằng chứng, có ghi lý do

> **Qua module khi:** Kết quả gộp qua được bộ test chung, và phần chất lượng tăng thêm xứng với chi phí token và công review.

---

## Orchestrator

### O01: Routing & worker orchestration
> **Loại:** Checkpoint (mentor duyệt)

Điều phối viên chọn worker, chia việc và tổng hợp.
**Bài mẫu:** Phân loại sự cố trên nhiều hệ thống.

**Cần nộp:** Link code điều phối, kèm log một lần chia việc cho nhiều worker.

**Tiêu chí:**
- [ ] Đã thử routing đơn giản trước khi dùng orchestrator
- [ ] Số worker có giới hạn cứng

### O02: Retries & budgets
> **Loại:** Checkpoint (mentor duyệt)

Việc phải dừng hoặc phục hồi an toàn khi tool lỗi hoặc tốn quá nhiều.

**Cần nộp:** Link phần xử lý retry và ngân sách, kèm log lúc tool lỗi.

**Tiêu chí:**
- [ ] Phân biệt lỗi tạm thời và lỗi vĩnh viễn
- [ ] Retry có giới hạn, có backoff và không lặp tác dụng phụ
- [ ] Hết ngân sách thì trả kết quả tốt nhất kèm trạng thái

### O03: Evaluator & aggregation
> **Loại:** Checkpoint (mentor duyệt)

Tổng hợp kết quả của các worker và chấm lại trước khi trả ra.

**Cần nộp:** Link bước tổng hợp và tiêu chí chấm, kèm một kết quả trước và sau khi sửa.

**Tiêu chí:**
- [ ] Bản tổng hợp chỉ dùng ý có trong output của worker
- [ ] Vòng chấm và sửa có số lần tối đa

---

# Workflow & RAG

## Workflow

### W01: Prompt chaining & routing
> **Loại:** Checkpoint (mentor duyệt)

Quy trình đi theo các bước định sẵn, có kiểm tra giữa bước.
**Bài mẫu:** Phân loại ticket rồi sinh test.

**Cần nộp:** Link workflow, kèm log một lần dừng đúng ở bước giữa.

**Tiêu chí:**
- [ ] Output sai ở bước giữa thì dừng ngay
- [ ] Router có nhánh dự phòng cho trường hợp không chắc

### W02: Parallel & evaluator workflows
> **Loại:** Checkpoint (mentor duyệt)

Chạy các nhánh độc lập rồi gộp và chấm theo rubric.
**Bài mẫu:** Review test và bảo mật song song.

**Cần nộp:** Link workflow song song và rubric, kèm kết quả đã gộp.

**Tiêu chí:**
- [ ] Mỗi nhánh có timeout riêng
- [ ] Bước gộp có đối chiếu, không chỉ nối kết quả

### W03: Shipped GenAI solution
> **Loại:** Checkpoint (mentor duyệt)

Một giải pháp chạy được từ đầu tới cuối cho nhu cầu thật.
**Bài mẫu:** Trợ lý viết release notes.

**Cần nộp:** Link giải pháp đang chạy, kèm cách theo dõi và cách rollback.

**Tiêu chí:**
- [ ] Có người phụ trách, cách theo dõi và cách rollback
- [ ] Ghim phiên bản model và có kênh nhận góp ý của người dùng

> **Qua module khi:** Qua production readiness review: bộ đánh giá, SLO về độ trễ và chi phí, monitoring, runbook, kill switch, ghim phiên bản model, security review.

---

## Harness

### H01: Agent harness basics
> **Loại:** Checkpoint (mentor duyệt)

Hiểu chương trình bao quanh model: vòng lặp, tool, ngữ cảnh, quyền, giới hạn và ghi vết.

**Cần nộp:** Link sơ đồ hoặc ghi chú các phần của harness, kèm cấu hình quyền đã thử.

**Tiêu chí:**
- [ ] Chỉ ra được phần nào do model đề xuất, phần nào do harness thực thi
- [ ] Cấu hình được quyền và giới hạn trong một harness có sẵn

### H02: Running skills inside a harness
> **Loại:** Checkpoint (mentor duyệt)

Harness tìm, chọn và nạp skill như thế nào.

**Cần nộp:** Link log cho thấy skill được tìm thấy, được chọn và được nạp.

**Tiêu chí:**
- [ ] Giải thích được 3 mức nạp của skill
- [ ] Skill chạy sai thì lần được trong log: có được tìm thấy, được chọn, được nạp không

---

## RAG

### R01: Retrieval pipeline
> **Loại:** Checkpoint (mentor duyệt)

Cắt tài liệu, đánh chỉ mục, truy xuất và trả lời có trích nguồn.
**Bài mẫu:** Trợ lý cho người mới vào dự án.

**Cần nộp:** Link repo pipeline, kèm 3 câu trả lời có trích nguồn.

**Tiêu chí:**
- [ ] Mỗi đoạn giữ được nguồn gốc của nó
- [ ] Chỉ đưa vài đoạn liên quan nhất vào ngữ cảnh

### R02: Groundedness evaluation
> **Loại:** Checkpoint (mentor duyệt)

Đánh giá riêng phần truy xuất và phần trả lời.

**Cần nộp:** Link bộ câu hỏi đánh giá và bảng điểm `recall@k`, độ bám nguồn.

**Tiêu chí:**
- [ ] Đo được `recall@k` và độ bám nguồn của câu trả lời
- [ ] Có thử câu hỏi không có đáp án, hệ thống biết nói không tìm thấy
