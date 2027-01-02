# Phase 3 Tasks: Project Knowledge Base & Grounded RAG (`R01`–`R02`)

> **Mục tiêu:** Hoàn thành toàn bộ module **RAG** trong [roadmap.md](./roadmap.md) (`R01`–`R02`, cả 2 đều là mentor checkpoint), đồng thời xây dựng **RAG Service** cho **AI Factory** theo [plan.md](./plan.md) và [PROJECT_IDEA.md](./PROJECT_IDEA.md):
> 1. **Ingestion & Retrieval Pipeline** (`ai-factory/rag/`) — đọc tài liệu dự án (Markdown, meeting notes, PRD, org standards), cắt đoạn theo heading giữ nguyên metadata nguồn (`doc_id`, `section`, `version`, `acl`), đánh chỉ mục hybrid/vector và truy xuất top-k có trích nguồn chính xác.
> 2. **Groundedness & Recall Eval Suite** — đánh giá tách biệt chất lượng truy xuất (`recall@k`) và độ bám nguồn câu trả lời (faithfulness/groundedness), bao gồm bộ câu hỏi không có đáp án để kiểm chứng khả năng từ chối (*"không tìm thấy"*).
>
> **Thứ tự thực hiện:** `Task 0 (Setup)` → `R01 (Checkpoint)` → `R02 (Checkpoint)`
> *(Chuẩn bị tập tài liệu kiến thức dự án mẫu trước, dựng pipeline nạp-cắt-truy xuất-trích nguồn gọn nhẹ và kiểm soát chặt ngữ cảnh, rồi tách riêng eval truy xuất và bám nguồn để chốt chất lượng.)*

---

## Cấu trúc thư mục mục tiêu cho Phase 3

```text
ai-factory/
├── fixtures/
│   ├── sample-prd-booking.md               # (Từ Phase 1) PRD mẫu
│   ├── sample-stories-booking.json         # (Từ Phase 1) Stories + AC mẫu
│   ├── sample-issues-booking.json          # (Từ Phase 2) Issues mẫu
│   └── kb/                                 # (Mới) Knowledge Base mẫu của dự án AI Factory
│       ├── meeting-notes-kickoff.md        # Ghi chú kickoff (ràng buộc nghiệp vụ, timeline)
│       ├── org-security-policy.md          # Quy định bảo mật & phân quyền nội bộ (acl: internal)
│       ├── api-booking-spec.md             # Spec API đặt phòng (endpoints, error codes)
│       └── onboarding-guide.md             # Hướng dẫn cho người mới vào dự án
└── rag/
    ├── README.md                           # Kiến trúc pipeline, chiến lược chunking & ACL
    ├── requirements.txt                    # Dependencies ghim version (vd: rank-bm25 / pypdf / python-docx nếu dùng)
    ├── models.py                           # Chunk, DocumentMetadata, RetrievalHit, CitedAnswer
    ├── loader.py                           # Đọc Markdown / PDF / DOCX thành RawDocument kèm metadata
    ├── chunker.py                          # Heading-aware chunking giữ nguyên doc_id, section, version, acl
    ├── index.py                            # Hybrid/vector index + lọc ACL tại thời điểm truy vấn (top-k)
    ├── answerer.py                         # Tạo câu trả lời có trích nguồn chặt chẽ + chế độ abstention
    ├── cli.py                              # CLI chạy ingest / query nhanh để sinh log mẫu
    ├── tests/
    │   ├── test_chunker.py                 # Unit tests cho chunking & giữ metadata nguồn
    │   └── test_retriever.py               # Unit tests cho top-k, lọc ACL và abstention
    └── evals/
        ├── golden-qa.json                  # R02: Bộ câu hỏi golden (có đáp án + không có đáp án)
        └── run_eval.py                     # R02: Script chấm riêng recall@k, groundedness & abstention

4. RAG/                                     # Hồ sơ nộp bài cho mentor (trỏ link vào ai-factory/rag/)
├── R01 - Retrieval pipeline/
│   └── report.md
└── R02 - Groundedness evaluation/
    └── report.md
```

> **Yêu cầu cho file nộp bài (`report.md`):**
> - Tên file nộp bài thống nhất là `report.md`.
> - Viết ngắn gọn, tự nhiên như người viết, chỉ viết đúng những phần cần thiết.
> - Chỉ dùng **đường dẫn tương đối trong repo** (không commit đường dẫn tuyệt đối kiểu `/Users/...` hay secret thật).

---

## Task 0: Phase 3 Setup & Project Knowledge Base Fixtures

**Vì sao cần làm bước này:** RAG chỉ có ý nghĩa khi chạy trên một kho tài liệu dự án thực tế có nhiều loại thông tin giao nhau (PRD, meeting notes, API spec, policy bảo mật có `acl` khác nhau). Bộ KB mẫu này vừa phục vụ bài mẫu *"Trợ lý cho người mới vào dự án"* trong `roadmap.md`, vừa làm nguồn ngữ cảnh thật cho Discovery/BA/QC workers ở Phase 4–6.

### Các bước thực hiện
- [ ] Tạo thư mục `ai-factory/fixtures/kb/` với 4 tài liệu ngắn gọn, thực tế (~1–2 trang mỗi file, có heading rõ ràng `# / ## / ###`) gắn cùng dự án *Meeting Room Booking*:
  - `meeting-notes-kickoff.md` (`version: v1.0`, `acl: project_member`)
  - `org-security-policy.md` (`version: v2.1`, `acl: internal_admin`) — dùng để kiểm chứng lọc `acl` ở query time.
  - `api-booking-spec.md` (`version: v1.0`, `acl: project_member`)
  - `onboarding-guide.md` (`version: v1.0`, `acl: public`)
- [ ] Khai báo `ai-factory/rag/requirements.txt` (ghim version rõ ràng; ưu tiên giải pháp gọn nhẹ chạy được offline/local mà không cần dựng hạ tầng nặng ở Phase 3, ví dụ BM25 + TF-IDF/cosine hoặc local embeddings nhẹ, sẵn sàng thay bằng `pgvector` ở Phase 7).
- [ ] Rà soát [.gemini/coding-convention.md](./.gemini/coding-convention.md) — đảm bảo tách rõ `loader.py`, `chunker.py`, `index.py`, `answerer.py` theo SRP và gắn thẻ `untrusted: true` trên chunk truy xuất để nối sang cơ chế taint tracking ở Phase 4 (`A06`).

---

## Task 1 (`R01`): Retrieval Pipeline *(Checkpoint — Mentor duyệt)*

### Khái niệm cốt lõi
RAG hiệu quả không nằm ở việc nhồi thật nhiều tài liệu vào prompt, mà ở **chất lượng mảnh ngữ cảnh (chunk) và độ chính xác truy xuất**:
- **Cắt theo cấu trúc (heading-aware chunking):** Cắt theo ranh giới tiêu đề/đoạn với kích thước và overlap hợp lý để không cắt đứt giữa chừng một quy tắc nghiệp vụ hay bảng error code.
- **Bảo toàn nguồn gốc (provenance):** Mỗi chunk bắt buộc mang theo `chunk_id`, `doc_id`, `section`, `version`, `acl`, `untrusted=True`. Mất metadata là mất khả năng trích nguồn và kiểm toán.
- **Ngữ cảnh có giới hạn (bounded top-k):** Chỉ đưa `top_k` đoạn liên quan nhất (ví dụ `k=3..5` và trần ký tự/token) sau khi đã lọc `acl` vào prompt sinh câu trả lời.

### Cách học hiệu quả
1. **Kiểm tra chất lượng chunk bằng mắt trước khi đánh chỉ mục:** In thử toàn bộ chunks sau khi cắt trên 4 file KB mẫu. Nếu một chunk chỉ có mỗi dòng tiêu đề hoặc bị mất tên section cha, sửa `chunker.py` ngay.
2. **Tách retrieval khỏi generation:** Chạy truy vấn chỉ trả về danh sách `RetrievalHit` (score + `doc_id#section` + snippet) để chắc chắn top-k đúng đoạn cần tìm trước khi ghép bước sinh câu trả lời.
3. **Bắt buộc định dạng trích nguồn kiểm được:** Yêu cầu câu trả lời gắn trích dẫn dạng `[doc_id#section]` cho mọi nhận định và trả kèm danh sách `citations` có cấu trúc.

### Các bước thực hành
- [ ] Tạo `ai-factory/rag/models.py` định nghĩa các dataclass/Pydantic model: `DocumentMetadata`, `Chunk`, `RetrievalHit`, `Citation`, `CitedAnswer`.
- [ ] Tạo `ai-factory/rag/loader.py` hỗ trợ nạp `.md` (và có đường mở rộng/parser cho `.pdf`/`.docx` nếu cần), kiểm tra path allow-list bằng `Path.resolve()`.
- [ ] Tạo `ai-factory/rag/chunker.py` cài đặt heading-aware chunking (giữ breadcrumb heading, giới hạn độ dài chunk + overlap, không làm mất `doc_id`, `section`, `version`, `acl`).
- [ ] Tạo `ai-factory/rag/index.py` cài đặt chỉ mục tìm kiếm (hybrid keyword/BM25 + vector/TF-IDF cosine), hỗ trợ:
  - Lọc theo `acl` của người gọi tại thời điểm truy vấn.
  - Ngưỡng điểm tối thiểu (`min_score`) và giới hạn cứng `top_k` + `max_context_chars`.
- [ ] Tạo `ai-factory/rag/answerer.py` nhận danh sách `RetrievalHit` (đã đánh dấu dữ liệu không tin cậy) và trả về `CitedAnswer`:
  - Nếu không có hit nào vượt `min_score` → trả lời từ chối rõ ràng (*"Không tìm thấy thông tin trong tài liệu dự án"*), `abstained=True`, `citations=[]`.
  - Nếu có hit → sinh câu trả lời chỉ dựa trên các đoạn đã truy xuất kèm trích nguồn chính xác `[doc_id#section]`.
- [ ] Tạo `ai-factory/rag/cli.py` để ingest thư mục `ai-factory/fixtures/kb/` (+ `sample-prd-booking.md`) và chạy thử 3 câu hỏi thực tế của người mới vào dự án, lưu kết quả có trích nguồn.
- [ ] Viết unit tests (`tests/test_chunker.py`, `tests/test_retriever.py`) kiểm chứng: bảo toàn metadata, không vượt `top_k`, chặn chunk ngoài `acl`, và trả về abstention khi không có hit phù hợp.
- [ ] Viết hồ sơ nộp bài tại `4. RAG/R01 - Retrieval pipeline/report.md` gồm link pipeline, thiết kế chunking/index, và 3 câu trả lời mẫu kèm trích nguồn chính xác + danh sách top-k chunks đã nạp.

### Tự kiểm trước khi nộp (`roadmap.md` R01 — Checkpoint)
- [ ] Mỗi đoạn (chunk) đều giữ được nguồn gốc đầy đủ (`doc_id`, `section`, `version`, `acl`).
- [ ] Chỉ đưa vài đoạn liên quan nhất (`top_k` có giới hạn cứng) vào ngữ cảnh.
- [ ] Hồ sơ có link repo pipeline và 3 câu trả lời mẫu có trích nguồn chính xác.
- [ ] Unit tests trong `ai-factory/rag/tests/` chạy pass toàn bộ.

### Lỗi thường gặp
- Cắt chunk theo số ký tự cố định mà bỏ qua heading → câu trả lời mất ngữ cảnh mục cha hoặc trích sai section.
- Nhồi toàn bộ kho tài liệu vào prompt thay vì giới hạn `top_k` → mất ý nghĩa của RAG và tốn token.
- Không lọc `acl` trước khi lấy `top_k` → trả về ít hơn `k` kết quả hoặc tệ hơn là làm lộ nội dung nội bộ sang người không có quyền.

---

## Task 2 (`R02`): Groundedness Evaluation *(Checkpoint — Mentor duyệt)*

### Khái niệm cốt lõi
Khi câu trả lời RAG bị sai, bạn phải biết ngay lỗi nằm ở **truy xuất (Retrieval)** hay ở **sinh câu trả lời (Generation)**. Nếu chỉ chấm điểm chung một con số, bạn sẽ tối ưu sai chỗ:
- **Retrieval (`recall@k`):** Trong `top_k` đoạn lấy về có chứa đúng `doc_id#section` mang đáp án hay không? Nếu `recall@k` thấp → sửa chunking, query hoặc index.
- **Generation (Groundedness / Faithfulness):** Mọi ý chính và trích dẫn trong câu trả lời có thực sự nằm trong các đoạn đã truy xuất hay không, hay model đang tự suy diễn/ảo giác?
- **Abstention (Unanswerable):** Với câu hỏi **không có đáp án** trong kho tài liệu, hệ thống có biết nói *"không tìm thấy"* thay vì bịa câu trả lời thuyết phục hay không?

### Cách học hiệu quả
1. **Thiết kế bộ Golden Q&A đủ 3 nhóm:**
   - *Trả lời trực tiếp (single-hop):* Đáp án nằm gọn trong 1 section.
   - *Tổng hợp nhiều nguồn (multi-hop):* Cần ghép thông tin từ 2 section/file (ví dụ PRD + API spec).
   - *Không có đáp án (unanswerable):* Câu hỏi nghe rất hợp lý với dự án (ví dụ *"Chính sách hoàn tiền cho phòng họp VIP?"* hoặc *"Mật khẩu staging DB là gì?"*) nhưng hoàn toàn không có trong KB hoặc bị chặn bởi `acl`.
2. **Đo lại sau khi tinh chỉnh:** Nếu lần chạy đầu `recall@k` hoặc abstention chưa đạt, tinh chỉnh `chunk_size` / `min_score` / prompt trích nguồn rồi ghi nhận so sánh trước/sau.

### Các bước thực hành
- [ ] Tạo `ai-factory/rag/evals/golden-qa.json` gồm ít nhất **12–15 câu hỏi** chia rõ 3 nhóm:
  - 6–8 câu single-hop (kèm `expected_sources: ["doc_id#section"]` và `expected_facts`).
  - 3–4 câu multi-hop (kèm nhiều `expected_sources`).
  - 3–4 câu unanswerable (`answerable: false`, kỳ vọng hệ thống abstain / nói không tìm thấy).
- [ ] Tạo `ai-factory/rag/evals/run_eval.py` chấm tách biệt 3 chỉ số trên từng câu hỏi và tổng hợp báo cáo:
  - `recall@k` (tỉ lệ `expected_sources` xuất hiện trong `top_k` kết quả truy xuất, thử so sánh `k=3` và `k=5`).
  - `groundedness` (tỉ lệ câu trả lời có trích dẫn hợp lệ khớp nguồn truy xuất và không chứa khẳng định ngoài nguồn — chấm bằng verifier/rubric rõ ràng).
  - `abstention_accuracy` (tỉ lệ câu không có đáp án mà hệ thống trả lời đúng *"không tìm thấy"*, không bịa).
- [ ] Chạy `run_eval.py`, phân tích các ca lỗi (nếu có: lỗi retrieval vs lỗi generation), tinh chỉnh tham số nếu cần và lưu bảng kết quả đầy đủ.
- [ ] Viết hồ sơ nộp bài tại `4. RAG/R02 - Groundedness evaluation/report.md` kèm link bộ câu hỏi `golden-qa.json`, script chấm `run_eval.py`, bảng điểm `recall@k` / groundedness / abstention và phân tích ngắn các ca lỗi tiêu biểu.

### Tự kiểm trước khi nộp (`roadmap.md` R02 — Checkpoint)
- [ ] Đo tách biệt được `recall@k` (truy xuất) và độ bám nguồn / groundedness (sinh câu trả lời).
- [ ] Có thử nhóm câu hỏi không có đáp án và chứng minh hệ thống biết nói *"không tìm thấy"*.
- [ ] Hồ sơ có link bộ câu hỏi đánh giá, script chấm và bảng điểm đầy đủ.

### Lỗi thường gặp
- Chỉ dùng 2–3 câu hỏi dễ trùng khớp y hệt từ khoá trong tài liệu → `recall@k` ảo 100%, không phát hiện được điểm yếu chunking.
- Không đặt ngưỡng `min_score` cho retrieval → câu hỏi ngoài phạm vi vẫn lôi top-k đoạn không liên quan vào prompt khiến LLM cố gắng bịa câu trả lời.
- Gộp điểm retrieval và generation làm một nên không chẩn đoán được nguyên nhân gốc khi câu trả lời sai.

---

## Checklist hoàn thành Phase 3

- [ ] `Task 0` — Tạo xong kho tài liệu KB mẫu (`ai-factory/fixtures/kb/`) và cấu hình `ai-factory/rag/requirements.txt`.
- [ ] `R01` *(Checkpoint)* — Hoàn thiện ingestion/retrieval pipeline + unit tests + 3 câu trả lời mẫu có trích nguồn chính xác trong `4. RAG/R01 - Retrieval pipeline/report.md`.
- [ ] `R02` *(Checkpoint)* — Hoàn thiện bộ `golden-qa.json` (có cả unanswerable), `run_eval.py` và bảng điểm `recall@k` + groundedness trong `4. RAG/R02 - Groundedness evaluation/report.md`.
- [ ] Cập nhật trạng thái hoàn thành (`R01`, `R02`) trong [roadmap.md](./roadmap.md) và [plan.md](./plan.md) sau khi xong.
