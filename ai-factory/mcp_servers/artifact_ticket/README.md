# Artifact & Ticket MCP Server

MCP server (stdio) cho AI Factory: tra cứu PRD, stories, issues và tạo draft ticket.

## Kiến trúc

```mermaid
flowchart LR
    Host["Host<br/>(Gemini CLI / AI Factory Harness)"] --> Client["MCP Client<br/>(1:1 với server)"]
    Client -- "JSON-RPC qua stdio" --> Server["server.py<br/>(lớp giao thức mỏng)"]
    Server --> Tools["tools.py<br/>(validate + dispatch)"]
    Server --> Store["store.py"]
    Tools --> Store
    Store --> Fixtures[("ai-factory/fixtures/<br/>exports/draft_tickets/")]
```

- [server.py](./server.py): chỉ làm việc giao thức, không chứa nghiệp vụ.
- [tools.py](./tools.py) + [schemas.py](./schemas.py): validate ở host, trả `ToolResult` (`is_error`).
- [store.py](./store.py): I/O an toàn (chặn path traversal).

## Tools vs Resources vs Prompts

| Primitive | Ai kiểm soát | Mục đích | Ví dụ trong server này |
|---|---|---|---|
| Tools | Model | Hành động / truy vấn có tham số | `search_issues`, `get_issue`, `create_draft_ticket` |
| Resources | Application (host/user) | Dữ liệu chỉ đọc theo URI, đính kèm vào context | `artifact://meeting-room-booking/prd/v1.0` |
| Prompts | User | Mẫu chỉ dẫn tái sử dụng có tham số | `review_story_readiness(story_id)`, `draft_qa_checklist(story_id)` |

## stdio vs Streamable HTTP

| | stdio | Streamable HTTP |
|---|---|---|
| Cách chạy | Host spawn server như tiến trình con | Server là dịch vụ mạng độc lập |
| Mạng | Không mở port | Mở port, cần auth/TLS |
| Độ trễ | Rất thấp | Cao hơn (qua mạng) |
| Số client | 1 host / 1 tiến trình | Nhiều client dùng chung |
| Phù hợp | Local CLI, per-job sandbox | Team/production, sau MCP Gateway / load balancer |

**Lựa chọn:** dùng `stdio` hiện tại vì chạy local/sandbox, không cần mở port, cô lập tốt.
Chuyển sang Streamable HTTP khi dựng MCP Gateway tập trung ở Phase 7+.

> `stdout` dành riêng cho JSON-RPC. Không `print()`; log ghi ra `stderr`.

## Chạy

```bash
.venv/bin/pip install -r ai-factory/mcp_servers/artifact_ticket/requirements.txt
.venv/bin/python ai-factory/mcp_servers/artifact_ticket/server.py   # stdio
.venv/bin/python -m pytest ai-factory/mcp_servers/artifact_ticket/tests
```

Đã khai báo trong [.gemini/settings.json](../../../.gemini/settings.json) (đường dẫn tương đối, chạy từ root repo).

## Hồ sơ nộp & bằng chứng (T02)
- Báo cáo: [report.md](../../../3.%20Tool-MCP/T02%20-%20MCP%20architecture/report.md)
- Ảnh client gọi server: [image.png](../../../3.%20Tool-MCP/T02%20-%20MCP%20architecture/evidences/image.png)
- Log chạy client: [client-demo.log](../../../3.%20Tool-MCP/T02%20-%20MCP%20architecture/evidences/client-demo.log), [client-run.log](../../../3.%20Tool-MCP/T02%20-%20MCP%20architecture/evidences/client-run.log)
