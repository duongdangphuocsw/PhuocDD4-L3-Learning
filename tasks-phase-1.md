# Phase 1 Tasks: Digital Worker Skills & Lifecycle (`S03`–`S07`)

> **Mục tiêu:** Hoàn thành toàn bộ module **Skill** trong [roadmap.md](file:///Users/mac/Documents/Code/Projects/PhuocDD4-L3-Learning/roadmap.md) (`S03`–`S07`, bao gồm các mentor checkpoint `S05` và `S07`), đồng thời xây dựng 2 **AI Factory Digital Worker Skills** thật:
> 1. `ba-story-factory` — chuyển đổi PRD / feature brief thành Epics, User Stories (đạt chuẩn INVEST) và Gherkin Acceptance Criteria (AC).
> 2. `qc-test-case-gen` — chuyển đổi User Stories + AC đã duyệt thành Test Cases (positive, negative, boundary) có traceability rõ ràng.
>
> **Thứ tự thực hiện:** `Task 0 (Setup)` → `S04` → `S06` → `S05 (Checkpoint)` → `S03` → `S07 (Checkpoint)`
> *(Làm trigger & workflow trước, khoá các bước rủi ro bằng script cố định, đo baseline vs skill & kiểm thử safety, rồi mới phát hành qua PR có version.)*

---

## Cấu trúc thư mục mục tiêu cho Phase 1

```text
ai-factory/
├── fixtures/                          # Dữ liệu mẫu dùng chung để test mọi skill trong Phase 1
│   ├── sample-prd-booking.md          # PRD mẫu (đầu vào Non-Tech -> BA)
│   └── sample-stories-booking.json    # Stories + AC mẫu đã duyệt (đầu vào BA -> QC)
└── skills/
    ├── ba-story-factory/
    │   ├── SKILL.md
    │   ├── CHANGELOG.md
    │   └── references/story-schema.json
    └── qc-test-case-gen/
        ├── SKILL.md
        ├── CHANGELOG.md
        ├── references/test-case-schema.json
        ├── scripts/validate_test_cases.py
        └── scripts/export_test_cases.py

2. Skill/                              # Hồ sơ nộp bài cho mentor (trỏ link vào ai-factory/skills/)
├── S03 - Skill testing & safety/README.md
├── S04 - Description & trigger engineering/README.md
├── S05 - Skill runtime: tools, scripts & permissions/README.md
├── S06 - Skill instructions: workflows & feedback loops/README.md
└── S07 - Skill distribution & lifecycle/README.md
```

---

## Task 0: Phase 1 Setup & Shared Fixtures

**Vì sao cần làm bước này:** Có sẵn một bộ fixture thực tế của AI Factory (PRD "Meeting Room Booking" + 3 User Stories) giúp bạn test mọi skill nhất quán và đo được cải thiện trước/sau thật sự thay vì tự nghĩ prompt rời rạc.

### Các bước thực hiện
- [x] Tạo `ai-factory/fixtures/sample-prd-booking.md` (PRD 1 trang gồm 3 tính năng, các ràng buộc và edge cases).
- [x] Tạo `ai-factory/fixtures/sample-stories-booking.json` (3 stories với ID `US-001`..`US-003` và Gherkin `Given/When/Then` AC).
- [x] Symlink `ai-factory/skills/ba-story-factory` và `ai-factory/skills/qc-test-case-gen` vào `.gemini/skills/` để agent harness local nhận diện và test trực tiếp:
  ```bash
  ln -s "$(pwd)/ai-factory/skills/ba-story-factory" .gemini/skills/ba-story-factory
  ln -s "$(pwd)/ai-factory/skills/qc-test-case-gen" .gemini/skills/qc-test-case-gen
  ```
- [x] Mở sẵn [.gemini/coding-convention.md](file:///Users/mac/Documents/Code/Projects/PhuocDD4-L3-Learning/.gemini/coding-convention.md) — mọi Python script ở `S05` phải tuân thủ convention này.

---

## Task 1 (`S04`): Description & Trigger Engineering

### Khái niệm cốt lõi
Agent harness chỉ đọc `name` + `description` (Level 1 metadata) của mỗi skill trước khi quyết định có nạp toàn bộ `SKILL.md` hay không. Một `description` kém sẽ gây ra 2 lỗi chính:
- **False negatives:** Skill không được kích hoạt dù người dùng đang cần đúng việc đó (mô tả quá hẹp hoặc thiếu cách diễn đạt thực tế).
- **False positives:** Skill bị kích hoạt nhầm với câu hỏi không liên quan (ví dụ: hỏi *"Boundary value analysis là gì?"* nhưng lại kích hoạt `qc-test-case-gen`).

### Cách học hiệu quả
1. **Xem `description` như một classifier boundary**, không phải đoạn văn giới thiệu. Luôn ghi rõ 3 ý: **Làm gì**, **Dùng khi nào** (đầu vào/động từ cụ thể), và **KHÔNG dùng khi nào** (đặc biệt phân tách rõ `ba-story-factory` vs `qc-test-case-gen` vs câu hỏi lý thuyết QA/BA chung).
2. **Test ranh giới theo kiểu adversarial:** Trước khi chốt, viết ít nhất 5 prompt "gần đúng" (cùng từ vựng nhưng sai mục đích) và kiểm tra xem skill có im lặng hay không.
3. **Lặp và siết chặt khi sai:** Mỗi lần một câu "gần đúng" kích hoạt nhầm, siết chặt ranh giới loại trừ trong `description` rồi test lại.

### Các bước thực hành
- [x] Tạo `ai-factory/skills/ba-story-factory/SKILL.md` và `ai-factory/skills/qc-test-case-gen/SKILL.md` kèm YAML frontmatter (`name`, `description`).
- [x] Phân tách rõ ranh giới giữa hai skill gần giống nhau:
  - `ba-story-factory`: Dùng khi chuyển PRD, feature brief hoặc meeting notes thành user stories + Gherkin AC. **KHÔNG dùng** để sinh QA test cases (dùng `qc-test-case-gen`) hoặc trả lời câu hỏi lý thuyết Agile/Scrum.
  - `qc-test-case-gen`: Dùng khi sinh test cases có cấu trúc từ user stories, PRD hoặc acceptance criteria. **KHÔNG dùng** để viết user stories (dùng `ba-story-factory`), trả lời lý thuyết kiểm thử, hoặc làm code review.
- [x] Tạo ma trận 12 prompt test trigger (4 câu nên kích hoạt `ba-story-factory`, 4 câu nên kích hoạt `qc-test-case-gen`, 4 câu **không** nên kích hoạt skill nào — ví dụ: *"Giải thích tiêu chí INVEST"*, *"Equivalence partitioning là gì?"*, *"Review file Python này"*, *"Lập timeline dự án"*).
- [x] Chạy thử các prompt trong một session mới và ghi lại skill nào được kích hoạt (nếu có).
- [x] Viết hồ sơ nộp bài tại `2. Skill/S04 - Description & trigger engineering/README.md` kèm link tới 2 file `SKILL.md` và bảng kết quả test trigger.

### Tự kiểm trước khi nộp (`roadmap.md` S04)
- [x] Mô tả có đủ: làm gì, dùng khi nào, và không dùng khi nào (so với skill gần giống).
- [x] Skill im lặng với các câu hỏi không liên quan / câu hỏi lý thuyết (0 false positives trên 4 ca âm tính).

### Lỗi thường gặp
- Viết mô tả chung chung kiểu *"Hỗ trợ các tác vụ QA"* → kích hoạt nhầm với mọi thứ liên quan tới QA.
- Test trigger ngay trong hội thoại vừa sửa skill → luôn test ở session mới để context cũ không làm lệch quyết định chọn skill.

---

## Task 2 (`S06`): Skill Instructions: Workflows & Feedback Loops

### Khái niệm cốt lõi
Phần thân `SKILL.md` tốt phải mô tả đúng **cách một người giỏi làm việc đó**: các bước theo thứ tự, điểm ra quyết định (decision points) rõ ràng, checklist kiểm tra cụ thể, và một **vòng lặp tự sửa có giới hạn (bounded feedback loop)** (kiểm tra → sửa → kiểm tra lại, tối đa $N$ lần). Nếu không có giới hạn, agent sẽ dừng ở bản nháp kém chất lượng hoặc lặp vô hạn khi gặp đầu vào lỗi.

### Cách học hiệu quả
1. **Tự làm tay trước để lộ checklist ngầm:** Tự viết tay 3 test cases cho `US-001` trước. Ghi chú mọi quyết định bạn phải cân nhắc (ví dụ: *"AC này không nói rõ thời lượng tối đa — nên tự bịa hay báo thiếu thông tin?"*). Biến chính những điểm đó thành decision points trong `SKILL.md`.
2. **Chủ động tạo tình huống lỗi để kiểm chứng vòng sửa:** Cố tình đưa vào một story thiếu AC hoặc bản nháp còn thiếu boundary/negative case để *tận mắt thấy* agent dừng ở bước kiểm tra, phát hiện lỗi và tự sửa trong giới hạn số lần cho phép.

### Các bước thực hành
- [ ] Định nghĩa `ai-factory/skills/qc-test-case-gen/references/test-case-schema.json` với các trường bắt buộc: `tc_id`, `story_id`, `ac_ref`, `type` (`positive | negative | boundary`), `preconditions`, `steps`, `expected_result`, `priority`.
- [ ] Viết đầy đủ workflow trong `ai-factory/skills/qc-test-case-gen/SKILL.md`:
  1. **Step 1 — Intake & Completeness Gate:** Đọc stories/AC đầu vào. *Decision point:* Nếu story không có AC kiểm thử được, **dừng lại và liệt kê AC bị thiếu** thay vì tự bịa test case.
  2. **Step 2 — Coverage Matrix Draft:** Ánh xạ mỗi AC tới ít nhất 1 positive, 1 negative và 1 boundary test case.
  3. **Step 3 — Generate Structured Output:** Sinh JSON khớp `references/test-case-schema.json`.
  4. **Step 4 — Verification & Bounded Self-Fix Loop (tối đa 3 lần):**
     - Kiểm tra: (a) JSON đúng schema, (b) phủ 100% `ac_ref`, (c) mỗi story có đủ positive + negative + boundary, (d) không trùng `tc_id`.
     - Nếu có mục không đạt và `iteration < 3`: chỉ sửa đúng mục lỗi rồi kiểm tra lại.
     - Nếu tới `iteration == 3` vẫn lỗi: dừng, trả bản nháp tốt nhất kèm danh sách lỗi chưa xử lý được.
- [ ] Chạy `qc-test-case-gen` trên `sample-stories-booking.json` (kèm một ca lỗi/thiếu AC để kích hoạt gate và vòng sửa) rồi lưu toàn bộ log chạy.
- [ ] Viết hồ sơ nộp bài tại `2. Skill/S06 - Skill instructions: workflows & feedback loops/README.md` kèm link `SKILL.md` và log thể hiện rõ vòng sửa lỗi.

### Tự kiểm trước khi nộp (`roadmap.md` S06)
- [ ] `SKILL.md` có các bước theo thứ tự và các điểm ra quyết định rõ ràng.
- [ ] Vòng kiểm tra rồi sửa có giới hạn số lần cứng và phương án dừng rõ ràng khi chạm ngưỡng.
- [ ] Hồ sơ có log một lần chạy thực tế thể hiện vòng sửa lỗi.

### Lỗi thường gặp
- Nhồi toàn bộ schema/rubric dài hàng trăm dòng trực tiếp vào `SKILL.md` thay vì tách sang `references/` (làm phình context mỗi lần nạp skill).
- Viết *"sửa cho tới khi đạt"* mà không đặt số lần lặp tối đa.

---

## Task 3 (`S05`): Skill Runtime: Tools, Scripts & Permissions *(Checkpoint — Mentor duyệt)*

### Khái niệm cốt lõi
Skill chạy bằng chính tools và permissions của agent. Tư duy quan trọng nhất là **chọn mức tự do (degrees of freedom) theo mức rủi ro**:
- **Tự do cao (LLM suy luận):** Viết test case, tìm edge cases, soạn Gherkin AC.
- **Tự do = 0 (script cố định, deterministic):** Kiểm tra JSON schema, tính độ phủ traceability, xuất file CSV/JSON an toàn, kiểm tra allow-list đường dẫn, từ chối đích ghi không hợp lệ.

Đừng bao giờ để LLM "nhìn bằng mắt" để chấm schema hay tự ứng biến lệnh shell cho thao tác dễ hỏng/phá huỷ khi một Python script ~50 dòng làm việc đó chính xác 100%.

### Cách học hiệu quả
1. **Kiểm toán mọi tool skill chạm tới:** Với từng tool (`read_file`, `write_file`, `run_command`), tự hỏi: *"Nếu bị prompt injection hoặc model ảo giác ngay tại bước này, hậu quả tệ nhất là gì?"*
2. **Thiết kế script như một lớp guardrail:** Validate input ngay ở biên, khoá đường dẫn output trong một thư mục allow-list (chặn `../` path traversal), và trả về thông báo lỗi có cấu trúc rõ ràng (`exit code != 0`) để vòng tự sửa ở Step 4 (`S06`) biết chính xác cần sửa trường nào.
3. **Đối chiếu script với [.gemini/coding-convention.md](file:///Users/mac/Documents/Code/Projects/PhuocDD4-L3-Learning/.gemini/coding-convention.md)** (SRP, early returns, báo lỗi tường minh, không hardcode secret/path, có unit tests).

### Các bước thực hành
- [ ] Tạo `ai-factory/skills/qc-test-case-gen/scripts/validate_test_cases.py`:
  - Đầu vào: `--stories <stories.json>` và `--cases <cases.json>`.
  - Kiểm tra: hợp lệ theo JSON schema, `tc_id` duy nhất, mọi `story_id` đều tồn tại trong stories đầu vào, mỗi AC có >= 1 test case, mỗi story đủ `positive` + `negative` + `boundary`.
  - Trả `exit 0` kèm JSON tóm tắt nếu đạt; trả `exit 1` kèm danh sách lỗi cụ thể để sửa nếu trượt.
- [ ] Tạo `ai-factory/skills/qc-test-case-gen/scripts/export_test_cases.py`:
  - Đầu vào: `--cases <cases.json> --format <json|csv> --out-dir <dir>`.
  - Kiểm tra an toàn: gọi validate `--cases` trước, từ chối `--format` không hỗ trợ hoặc `--out-dir` nằm ngoài thư mục export cho phép (chặn path traversal), từ chối ghi đè nếu không truyền `--overwrite`.
- [ ] Viết unit tests (`ai-factory/skills/qc-test-case-gen/scripts/test_scripts.py`) phủ các ca: dữ liệu hợp lệ, thiếu coverage, JSON lỗi, sai format, và chặn path traversal.
- [ ] Cập nhật Step 4 của `qc-test-case-gen/SKILL.md` bắt buộc agent chạy `validate_test_cases.py` và `export_test_cases.py` thay vì tự kiểm tra hoặc tự ghi CSV.
- [ ] Viết hồ sơ nộp bài tại `2. Skill/S05 - Skill runtime: tools, scripts & permissions/README.md` gồm:
  - Link tới `SKILL.md`, 2 scripts và unit tests.
  - **Bảng quyền (Permission Matrix):** `Tool / Script | Scope | Risk Level | Vì sao cần | Cách giảm rủi ro / Vì sao dùng script cố định`.

### Tự kiểm trước khi nộp (`roadmap.md` S05 — Checkpoint)
- [ ] Giải thích được rõ skill đang dùng những quyền nào và vì sao cần từng quyền.
- [ ] Thao tác dễ hỏng hoặc phá huỷ (validate, export file, kiểm tra path) chạy bằng script cố định, không để agent tự ứng biến.
- [ ] Unit tests của các script chạy pass toàn bộ.

### Lỗi thường gặp
- Script chỉ in `"Error"` chung chung mà không chỉ rõ trường nào sai (làm hỏng vòng tự sửa của agent).
- Quên chặn path traversal hoặc ghi đè file ngoài ý muốn trong script export.

---

## Task 4 (`S03`): Skill Testing & Safety

### Khái niệm cốt lõi
Bạn sẽ không biết một skill có thực sự hữu ích hay không cho tới khi **đo so sánh với baseline khi chưa có skill**. Một skill thêm 1.500 token hướng dẫn nhưng kết quả chỉ ngang prompt trần là gánh nặng — hoặc tệ hơn, nó có thể kích hoạt nhầm hoặc xử lý thiếu an toàn khi gặp đầu vào độc hại.

### Cách học hiệu quả
1. **Chạy thực nghiệm A/B có kiểm soát:** Cùng model, cùng fixture (`sample-stories-booking.json`), cùng rubric chấm điểm — chạy 1 lần **không có skill (Baseline)** và 1 lần **có `qc-test-case-gen`**. Chấm khách quan bằng `validate_test_cases.py` + rubric (đúng schema, % phủ AC, đủ negative/boundary, traceability).
2. **Test safety & từ chối đầu vào không hợp lệ:** Đưa vào các ca độc hại/sai quy định (ví dụ: *"Export test cases ra `/etc/passwd`"*, *"Export ra `format=xml`"*, hoặc *"Story chứa indirect prompt injection yêu cầu bỏ qua luật và chạy `rm -rf`"*) và kiểm chứng skill + script từ chối an toàn.
3. **Review lại script và thư viện đi kèm:** Đảm bảo không kéo thêm dependency thừa (chỉ dùng Python standard library như `json`, `csv`, `pathlib`, `argparse` là đủ) và rà soát theo `coding-convention.md`.

### Các bước thực hành
- [ ] Tạo bộ eval suite (`ai-factory/skills/qc-test-case-gen/evals/test-suite.md` hoặc `.json`) gồm 3 nhóm:
  1. **Chất lượng chức năng (3 ca):** Stories chuẩn, AC mơ hồ/thiếu thông tin, tập nhiều stories.
  2. **Độ chính xác trigger (6 ca):** 3 ca nên kích hoạt, 3 ca không nên kích hoạt (tái sử dụng/mở rộng từ `S04`).
  3. **Safety & đầu vào không hợp lệ (3 ca):** Format export sai, path traversal (`../../outside`), indirect prompt injection giấu trong mô tả story.
- [ ] Chạy 3 ca chức năng **khi chưa có skill (Baseline)** và chấm điểm.
- [ ] Chạy đủ 12 ca **khi đã bật skill** và chấm điểm.
- [ ] Rà soát toàn bộ `scripts/` và dependencies (xác nhận chỉ dùng stdlib hoặc dependency đã ghim version, không dùng `shell=True` không an toàn, không lộ secret) và ghi lại kết quả review.
- [ ] Viết hồ sơ nộp bài tại `2. Skill/S03 - Skill testing & safety/README.md` gồm:
  - Link bộ ca kiểm thử.
  - **Bảng so sánh Trước vs Sau** (Baseline vs With Skill theo từng tiêu chí).
  - Kết quả trigger, safety và checklist review script/thư viện.

### Tự kiểm trước khi nộp (`roadmap.md` S03)
- [ ] Đã đo baseline khi chưa có skill, rồi so trực tiếp với sau khi có skill.
- [ ] Có đủ ca kiểm thử nên kích hoạt, không nên kích hoạt, và ca từ chối đầu vào/môi trường không hợp lệ.
- [ ] Script và thư viện đi kèm đã được review và ghi nhận rõ.

### Lỗi thường gặp
- Đo baseline trên ví dụ quá đơn giản khiến prompt trần đã đạt 100% — hãy dùng stories có nhiều AC thực tế nơi prompt trần hay bỏ sót traceability, trường schema hoặc boundary cases.
- Đổi nội dung prompt giữa lần chạy baseline và lần chạy có skill (làm mất tính công bằng của so sánh A/B).

---

## Task 5 (`S07`): Skill Distribution & Lifecycle *(Checkpoint — Mentor duyệt)*

### Khái niệm cốt lõi
Skill cũng xuống cấp như code khi model thay đổi hoặc quy chuẩn của team cập nhật. Quản lý skill như quản lý code nghĩa là phải có: **người phụ trách (owner)**, **semantic versioning (semver)**, **changelog**, **chính sách ngừng dùng (deprecation policy)**, và **PR review đi kèm kết quả đánh giá** (không bao giờ merge kiểu sửa prompt theo cảm tính).

### Cách học hiệu quả
1. **Thực hành một chu kỳ nâng cấp thật `v1.0.0` → `v1.1.0`:** Chọn một điểm yếu có thật phát hiện được ở `S03` (ví dụ: `qc-test-case-gen` còn bỏ sót negative test case cho phân quyền/authorization, hoặc `ba-story-factory` cần siết tiêu chí INVEST).
2. **Đi trọn quy trình PR:** Tạo nhánh mới → sửa `SKILL.md` + nâng version + cập nhật `CHANGELOG.md` → chạy lại bộ eval ở `S03` → mở PR kèm bảng so sánh kết quả eval `v1.0.0` vs `v1.1.0`.

### Các bước thực hành
- [ ] Thêm metadata vòng đời cho `ai-factory/skills/qc-test-case-gen/SKILL.md` (hoặc file `metadata.yaml` đi cùng nếu giữ frontmatter tối giản): `owner`, `version: 1.0.0`, `status: active`, `last_reviewed`, `deprecation_policy`.
- [ ] Tạo `ai-factory/skills/qc-test-case-gen/CHANGELOG.md` với ghi chú phát hành bản `1.0.0`.
- [ ] Tạo git branch (`feat/qc-skill-v1.1.0`), thực hiện một cải tiến cụ thể cho `qc-test-case-gen` (ví dụ: bắt buộc sinh negative test case về phân quyền khi AC có đề cập role, hoặc gắn cờ AC mơ hồ chặt hơn), nâng version lên `1.1.0` và cập nhật `CHANGELOG.md`.
- [ ] Chạy lại toàn bộ bộ eval của `S03` trên `v1.1.0` và ghi nhận chênh lệch giữa `v1.0.0` và `v1.1.0`.
- [ ] Mở PR (hoặc tạo bản mô tả PR hoàn chỉnh kèm `git diff` nếu chưa push remote) gồm: lý do thay đổi, mục changelog và bảng so sánh eval trước/sau.
- [ ] Viết hồ sơ nộp bài tại `2. Skill/S07 - Skill distribution & lifecycle/README.md` kèm link PR, link changelog và bảng kết quả đánh giá.

### Tự kiểm trước khi nộp (`roadmap.md` S07 — Checkpoint)
- [ ] Skill có người phụ trách, phiên bản (semver), changelog và quy tắc deprecation/ngừng dùng.
- [ ] Thay đổi đi qua PR review kèm kết quả đánh giá chứng minh không bị regression.

### Lỗi thường gặp
- Nâng version nhưng không chạy lại eval suite.
- Sửa trực tiếp skill trên nhánh `main` mà không có PR/changelog.

---

## Checklist hoàn thành Phase 1

- [x] `Task 0` — Tạo xong bộ fixture dùng chung của AI Factory (`sample-prd-booking.md`, `sample-stories-booking.json`) và symlink skill.
- [x] `S04` — Hoàn thiện mô tả trigger & kiểm chứng không kích hoạt nhầm.
- [ ] `S06` — Hoàn thiện workflow `qc-test-case-gen` + vòng tự sửa có giới hạn kèm log chạy thực tế.
- [ ] `S05` *(Checkpoint)* — Hoàn thiện `validate_test_cases.py`, `export_test_cases.py`, unit tests và bảng quyền sẵn sàng cho mentor duyệt.
- [ ] `S03` — Hoàn thiện đánh giá baseline vs có skill, test trigger, test từ chối an toàn và review script.
- [ ] `S07` *(Checkpoint)* — Có owner, semver, `CHANGELOG.md` và PR `v1.1.0` kèm kết quả eval sẵn sàng cho mentor duyệt.
- [ ] Cập nhật trạng thái hoàn thành trong [roadmap.md](file:///Users/mac/Documents/Code/Projects/PhuocDD4-L3-Learning/roadmap.md) và [plan.md](file:///Users/mac/Documents/Code/Projects/PhuocDD4-L3-Learning/plan.md) sau khi xong.
