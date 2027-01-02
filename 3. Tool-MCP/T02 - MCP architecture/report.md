# T02: MCP architecture

Status: Done

## Submission
- MCP server (`stdio`): [server.py](../../ai-factory/mcp_servers/artifact_ticket/server.py)
- Tài liệu kiến trúc & so sánh transport: [README.md](../../ai-factory/mcp_servers/artifact_ticket/README.md)
- Integration test: [test_server.py](../../ai-factory/mcp_servers/artifact_ticket/tests/test_server.py)
- Cấu hình client: [settings.json](../../.gemini/settings.json)
- Ảnh minh chứng client gọi server: [image.png](./evidences/image.png)
- Log chạy client: [client-demo.log](./evidences/client-demo.log), [client-run.log](./evidences/client-run.log)

## Steps
1. Dựng `server.py` bằng `mcp` 2.4.1 (`Server` lowlevel) chạy qua `stdio`, log ra `stderr`, không `print()`.
2. Tái sử dụng `dispatch_tool` và `store` từ T01, map `CallToolResult(is_error=result.is_error)`.
3. Expose đủ 3 primitives:
   - Tools (6): `get_artifact`, `list_stories`, `get_issue`, `search_issues`, `create_draft_ticket`, `delete_artifact`.
   - Resources (3): `artifact://meeting-room-booking/{prd,stories,issues}/v1.0`.
   - Prompts (2): `review_story_readiness`, `draft_qa_checklist` (tham số `story_id`).
4. Khai báo server trong `.gemini/settings.json` bằng đường dẫn tương đối.
5. Viết `test_server.py` và chạy MCP Client thật qua `stdio`, lưu log và ảnh chụp kết quả.
6. Viết `README.md` gồm sơ đồ kiến trúc, bảng phân biệt 3 primitives và so sánh `stdio` vs `Streamable HTTP`.

## Result
- Phân biệt rõ 3 primitives trong code và tài liệu: Tools (model-controlled), Resources (application-controlled), Prompts (user-controlled).
- So sánh rõ `stdio` (local/sandbox, không mở port, độ trễ thấp) và `Streamable HTTP` (nhiều client, đặt sau auth/TLS/MCP Gateway từ Phase 7+).
- 22/22 test pass (gồm 6 integration test trong `test_server.py` phủ đủ `list_tools`, `call_tool` valid & `isError`, `list_resources`, `read_resource`, `list_prompts`, `get_prompt`).
- Client thật kết nối thành công và gọi đủ primitives; có ảnh chụp [image.png](./evidences/image.png).

## Evidence
Rút gọn từ [client-run.log](./evidences/client-run.log) và [client-demo.log](./evidences/client-demo.log):

```text
list_tools: ['get_artifact', 'list_stories', 'get_issue', 'search_issues', 'create_draft_ticket', 'delete_artifact']
list_resources: ['artifact://meeting-room-booking/prd/v1.0', 'artifact://meeting-room-booking/stories/v1.0', 'artifact://meeting-room-booking/issues/v1.0']
list_prompts: ['review_story_readiness', 'draft_qa_checklist']

call_tool search_issues(status=blocked) -> is_error = False
  ISS-105 blocked - Atomic rollback fails on conflicting recurring occurrence
  ISS-106 blocked - Clarify timezone DST handling for 8-week recurring series
call_tool get_issue(issue_id=101) -> is_error = True
  error_code: INVALID_ARGUMENTS (field 'issue_id': pattern '^ISS-\d{3,}$') + fix_hint

read_resource artifact://meeting-room-booking/issues/v1.0 -> 3260 chars
get_prompt review_story_readiness(story_id=US-001) -> OK
```
