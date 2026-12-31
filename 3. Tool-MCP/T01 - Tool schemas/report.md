# T01: Tool schemas

Status: Done

## Submission
- Code định nghĩa tool: [schemas.py](../../ai-factory/mcp_servers/artifact_ticket/schemas.py), [tools.py](../../ai-factory/mcp_servers/artifact_ticket/tools.py), [store.py](../../ai-factory/mcp_servers/artifact_ticket/store.py)
- Unit test: [test_tools.py](../../ai-factory/mcp_servers/artifact_ticket/tests/test_tools.py)
- Log gọi đúng và gọi lỗi: [run-log.txt](./run-log.txt)

## Steps
1. Định nghĩa 6 tool theo mức rủi ro: read-only (`get_artifact`, `list_stories`, `get_issue`, `search_issues`), write (`create_draft_ticket`), destructive (`delete_artifact`, chỉ xoá draft).
2. Viết input model Pydantic trong `schemas.py`.
   - `extra="forbid"`, regex id (`ISS-###`, `US-###`, `DRAFT-###`), `Literal` cho enum, `limit` 1-50.
   - `ToolResult` chuẩn: `is_error`, `data`, `error_code`, `message`, `fix_hint`.
3. Tách I/O sang `store.py`, chặn path traversal bằng `Path.resolve()` + allow-list.
4. `dispatch_tool` trong `tools.py` validate ở host trước khi chạy handler, mọi lỗi đổi thành `ToolResult(is_error=True)`.
5. Viết `test_tools.py` và chạy log 2 lượt gọi.

## Result
- Mỗi tool có mô tả rõ mục đích và mức rủi ro, input được validate theo schema trước khi thực thi.
- Lỗi trả `is_error: true` kèm field sai và `fix_hint`; không có exception thô thoát ra ngoài.
- 16/16 test pass (gọi hợp lệ cho cả 6 tool, sai format, sai enum, thiếu field, field lạ, `limit` vượt biên, id không tồn tại).

## Evidence
Rút gọn từ [run-log.txt](./run-log.txt) (`get_issue`):

```text
1. {"issue_id": "ISS-101"}
   -> is_error: false, data.status = "done"
2. {"issue_id": "101", "assignee_email": "x@y.z"}
   -> is_error: true, error_code: INVALID_ARGUMENTS
      message: field 'issue_id': String should match pattern '^ISS-\d{3,}$';
               field 'assignee_email': Extra inputs are not permitted
3. {"issue_id": "ISS-101"}
   -> is_error: false
```
