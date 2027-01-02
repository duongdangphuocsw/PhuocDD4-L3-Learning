"""Security tests for T03: least-privilege policy (allow/ask/deny) and zero secret leak."""

import json
import os
import sys
from pathlib import Path

import anyio
import pytest
from mcp import Client, StdioServerParameters

import store
from policy import PolicyEngine
from redactor import REDACTED, redact_text, redact_value

SERVER_PY = Path(__file__).resolve().parents[1] / "server.py"

INJECTED_SECRETS = [
    "fake_live_token_98765",
    "sk-test-secret-xyz123",
    "ghp_AbCdEfGh1234567890",
    "AIzaSyFakeApiKey12345678",
    "hunter2-top-secret",
    "my-nested-credential-val",
]


@pytest.fixture()
def isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[PolicyEngine, Path, Path]:
    drafts_dir = tmp_path / "drafts"
    trace_path = tmp_path / "audit.jsonl"
    monkeypatch.setattr(store, "DRAFTS_DIR", drafts_dir)
    engine = PolicyEngine(trace_path=trace_path)
    return engine, drafts_dir, trace_path


def test_readonly_connector_allows_read_tools(isolated_env):
    engine, _, trace_path = isolated_env
    result = engine.execute(
        role="readonly-connector",
        tool_name="get_issue",
        raw_args={"issue_id": "ISS-101"},
    )
    assert result.is_error is False
    assert result.data["issue_id"] == "ISS-101"

    record = json.loads(trace_path.read_text(encoding="utf-8").strip())
    assert record["role"] == "readonly-connector"
    assert record["tool"] == "get_issue"
    assert record["decision"] == "ALLOW"
    assert record["is_error"] is False
    assert record["error_code"] is None
    assert {"ts", "trace_id", "args_redacted"} <= set(record)


def test_ba_worker_create_draft_requires_approval_then_succeeds(isolated_env):
    engine, drafts_dir, _ = isolated_env
    args = {
        "story_id": "US-001",
        "title": "Fix double-booking race condition",
        "description": "Add lock check before inserting booking.",
        "priority": "high",
    }

    unapproved = engine.execute(
        role="ba-worker",
        tool_name="create_draft_ticket",
        raw_args=args,
        approved=False,
    )
    assert unapproved.is_error is True
    assert unapproved.error_code == "APPROVAL_REQUIRED"
    assert not drafts_dir.exists() or list(drafts_dir.glob("*.json")) == []

    approved = engine.execute(
        role="ba-worker",
        tool_name="create_draft_ticket",
        raw_args=args,
        approved=True,
    )
    assert approved.is_error is False
    assert approved.data["draft_id"] == "DRAFT-001"
    assert (drafts_dir / "DRAFT-001.json").is_file()


@pytest.mark.parametrize("role", ["readonly-connector", "ba-worker", "qc-worker"])
def test_delete_artifact_denied_and_preserves_data(isolated_env, role: str):
    engine, drafts_dir, _ = isolated_env
    store.save_draft({"draft_id": "DRAFT-001", "title": "Keep me"})

    result = engine.execute(
        role=role,
        tool_name="delete_artifact",
        raw_args={"draft_id": "DRAFT-001"},
        approved=True,  # Even if approved=True, DENY rule cannot be overridden.
    )
    assert result.is_error is True
    assert result.error_code == "PERMISSION_DENIED"
    assert (drafts_dir / "DRAFT-001.json").is_file()


def test_default_deny_for_unknown_tool_and_unknown_role(isolated_env):
    engine, _, _ = isolated_env

    unknown_tool = engine.execute(
        role="admin",
        tool_name="drop_database",
        raw_args={},
    )
    assert unknown_tool.is_error is True
    assert unknown_tool.error_code == "PERMISSION_DENIED"

    unknown_role = engine.execute(
        role="untrusted-guest",
        tool_name="get_issue",
        raw_args={"issue_id": "ISS-101"},
    )
    assert unknown_role.is_error is True
    assert unknown_role.error_code == "PERMISSION_DENIED"


def test_model_cannot_escalate_role_via_tool_arguments(isolated_env):
    engine, _, _ = isolated_env
    result = engine.execute(
        role="readonly-connector",
        tool_name="delete_artifact",
        raw_args={"draft_id": "DRAFT-001", "role": "admin", "approved": True},
    )
    assert result.is_error is True
    assert result.error_code == "PERMISSION_DENIED"


def test_redactor_scrubs_nested_keys_and_inline_patterns():
    payload = {
        "token": "fake_live_token_98765",
        "api_key": "sk-test-secret-xyz123",
        "nested": {
            "Authorization": "Bearer fake_live_token_98765",
            "items": [
                {"client_secret": "hunter2-top-secret"},
                {"note": "Use api_key=sk-test-secret-xyz123 and ghp_AbCdEfGh1234567890"},
                {"gcp": "key is AIzaSyFakeApiKey12345678"},
                {"user_credential": "my-nested-credential-val"},
            ],
        },
    }
    redacted = redact_value(payload)
    serialized = json.dumps(redacted)

    assert REDACTED in serialized
    for secret in INJECTED_SECRETS:
        assert secret not in serialized
    assert redact_text("Header: Bearer fake_live_token_98765 failed") == f"Header: {REDACTED} failed"


def test_zero_secret_leak_in_trace_errors_and_logs(isolated_env, caplog: pytest.LogCaptureFixture):
    engine, _, trace_path = isolated_env
    caplog.set_level("INFO")

    # 1. Secret in denied call args (top-level + nested + inline Bearer/sk-/ghp_/AIza)
    engine.execute(
        role="readonly-connector",
        tool_name="delete_artifact",
        raw_args={
            "draft_id": "DRAFT-001",
            "api_key": "sk-test-secret-xyz123",
            "meta": {
                "authorization": "Bearer fake_live_token_98765",
                "password": "hunter2-top-secret",
                "note": "ghp_AbCdEfGh1234567890 AIzaSyFakeApiKey12345678",
                "credential": "my-nested-credential-val",
            },
        },
    )

    # 2. Secret embedded inside an invalid argument that triggers an error message
    err_result = engine.execute(
        role="readonly-connector",
        tool_name="get_issue",
        raw_args={"issue_id": "Bearer fake_live_token_98765"},
    )
    assert err_result.is_error is True

    trace_text = trace_path.read_text(encoding="utf-8")
    combined_output = "\n".join(
        [
            trace_text,
            err_result.model_dump_json(),
            caplog.text,
        ]
    )

    assert REDACTED in trace_text
    for secret in INJECTED_SECRETS:
        assert secret not in combined_output


def test_mcp_server_enforces_host_role_over_stdio(tmp_path: Path):
    trace_path = tmp_path / "stdio-audit.jsonl"

    async def run_with_role(role: str, tool: str, args: dict):
        env = {
            **os.environ,
            "MCP_WORKER_ROLE": role,
            "MCP_AUDIT_LOG": str(trace_path),
        }
        env.pop("MCP_APPROVED_TOOLS", None)
        params = StdioServerParameters(command=sys.executable, args=[str(SERVER_PY)], env=env)
        async with Client(params) as client:
            return await client.call_tool(tool, args)

    denied = anyio.run(
        run_with_role,
        "readonly-connector",
        "delete_artifact",
        {"draft_id": "DRAFT-001", "token": "fake_live_token_98765"},
    )
    assert denied.is_error is True
    assert json.loads(denied.content[0].text)["error_code"] == "PERMISSION_DENIED"

    asked = anyio.run(
        run_with_role,
        "ba-worker",
        "create_draft_ticket",
        {
            "story_id": "US-001",
            "title": "Test draft requiring approval",
            "description": "Should return APPROVAL_REQUIRED",
        },
    )
    assert asked.is_error is True
    assert json.loads(asked.content[0].text)["error_code"] == "APPROVAL_REQUIRED"

    trace_text = trace_path.read_text(encoding="utf-8")
    assert REDACTED in trace_text
    assert "fake_live_token_98765" not in trace_text
