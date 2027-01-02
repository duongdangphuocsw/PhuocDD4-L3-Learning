# T03: MCP permissions

Status: Done

## Submission
- Policy rules (default-deny, `allow / ask / deny` theo role): [policy_rules.json](../../ai-factory/mcp_servers/artifact_ticket/policy_rules.json)
- Policy engine & redacted JSONL audit logger: [policy.py](../../ai-factory/mcp_servers/artifact_ticket/policy.py)
- Recursive secret redactor: [redactor.py](../../ai-factory/mcp_servers/artifact_ticket/redactor.py)
- MCP server tích hợp policy gate: [server.py](../../ai-factory/mcp_servers/artifact_ticket/server.py)
- Security tests: [test_policy.py](../../ai-factory/mcp_servers/artifact_ticket/tests/test_policy.py)

## Steps
1. Tạo `policy_rules.json` áp dụng nguyên tắc default-deny (`default_decision: "deny"`) cho 4 role:
   - `readonly-connector`: `allow` 4 tool đọc (`get_artifact`, `list_stories`, `get_issue`, `search_issues`); `deny` `create_draft_ticket`, `delete_artifact`.
   - `ba-worker` & `qc-worker`: `allow` 4 tool đọc; `ask` `create_draft_ticket`; `deny` `delete_artifact`.
   - `admin`: `allow` 4 tool đọc; `ask` `create_draft_ticket`, `delete_artifact`.
2. Tạo `redactor.py` che đệ quy các field nhạy cảm (`token`, `api_key`, `authorization`, `secret`, `password`, `credential`) ở mọi độ sâu dict/list và quét regex các pattern (`Bearer ...`, `sk-...`, `ghp_...`, `AIza...`, key-value inline) thành `[REDACTED]`.
3. Tạo `policy.py` đánh giá `(role, tool_name, approved)` → `ALLOW | ASK | DENY`, trả `PERMISSION_DENIED` / `APPROVAL_REQUIRED` với `is_error=True` khi bị chặn, và ghi structured audit trace (JSONL) đã redact.
4. Tích hợp `PolicyEngine` vào `server.py` (lấy `role` từ `MCP_WORKER_ROLE` và approval từ `MCP_APPROVED_TOOLS` phía host, không tin tham số model gửi lên; gắn `_RedactingFilter` cho `stderr` logger).
5. Viết `test_policy.py` (10 test cases) kiểm thử đủ `allow / ask / deny`, default-deny, chống leo thang quyền qua args, zero secret leak trong trace/error/log, và end-to-end qua `stdio`.

## Result
- 32/32 tests pass (`test_policy.py`: 10/10, `test_server.py`: 6/6, `test_tools.py`: 16/16).
- `readonly-connector`, `ba-worker`, `qc-worker` bị từ chối cứng khi gọi `delete_artifact` (`PERMISSION_DENIED`), dữ liệu giữ nguyên.
- `ba-worker` gọi `create_draft_ticket` khi chưa duyệt trả `APPROVAL_REQUIRED` và không tạo file; sau khi duyệt tạo thành công.
- Toàn bộ secret giả (`Bearer ...`, `sk-...`, `ghp_...`, `AIza...`, nested keys) đều bị thay bằng `[REDACTED]` trong audit trace và không xuất hiện trong trace hay error response (`0` secret leak).

## Evidence

### 1. Lần gọi bị từ chối (`delete_artifact` dưới `readonly-connector`) & `ask` (`create_draft_ticket` chưa duyệt)
```json
// delete_artifact (role=readonly-connector)
{
  "is_error": true,
  "error_code": "PERMISSION_DENIED",
  "message": "Role 'readonly-connector' is not permitted to call tool 'delete_artifact'.",
  "fix_hint": "Use an allowed read-only tool or request a host role with the required permission."
}

// create_draft_ticket (role=ba-worker, approved=False)
{
  "is_error": true,
  "error_code": "APPROVAL_REQUIRED",
  "message": "Tool 'create_draft_ticket' requires explicit user approval for role 'ba-worker'.",
  "fix_hint": "Ask the user to confirm this action before retrying with host approval."
}
```

### 2. Audit trace (JSONL) đã redact — 0 secret leak
```json
{"ts": "2027-01-02T08:15:57.795409+00:00", "trace_id": "21e0205de31d", "role": "readonly-connector", "tool": "delete_artifact", "decision": "DENY", "args_redacted": {"draft_id": "DRAFT-001", "api_key": "[REDACTED]", "meta": {"Authorization": "[REDACTED]"}}, "is_error": true, "error_code": "PERMISSION_DENIED"}
{"ts": "2027-01-02T08:15:57.796366+00:00", "trace_id": "9b8c7585b1db", "role": "ba-worker", "tool": "create_draft_ticket", "decision": "ASK", "args_redacted": {"story_id": "US-001", "title": "Add booking lock", "description": "Prevent concurrent double booking"}, "is_error": true, "error_code": "APPROVAL_REQUIRED"}
```
Kết quả quét trace: `leaked_secrets=[]`, `redacted_present=True`.
