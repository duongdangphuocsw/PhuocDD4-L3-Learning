"""Integration tests: a real MCP Client spawns server.py over stdio."""

import json
import sys
from pathlib import Path

import anyio
import pytest
from mcp import Client, StdioServerParameters

SERVER_PY = Path(__file__).resolve().parents[1] / "server.py"
PARAMS = StdioServerParameters(command=sys.executable, args=[str(SERVER_PY)])


def run(coro_fn):
    async def wrapper():
        async with Client(PARAMS) as client:
            return await coro_fn(client)

    return anyio.run(wrapper)


def test_list_tools():
    result = run(lambda c: c.list_tools())
    assert {t.name for t in result.tools} == {
        "get_artifact", "list_stories", "get_issue",
        "search_issues", "create_draft_ticket", "delete_artifact",
    }


def test_call_tool_valid():
    result = run(lambda c: c.call_tool("get_issue", {"issue_id": "ISS-101"}))
    assert result.is_error is False
    assert json.loads(result.content[0].text)["data"]["issue_id"] == "ISS-101"


def test_call_tool_error_is_flagged():
    result = run(lambda c: c.call_tool("get_issue", {"issue_id": "101"}))
    assert result.is_error is True
    body = json.loads(result.content[0].text)
    assert body["error_code"] == "INVALID_ARGUMENTS" and body["fix_hint"]


def test_list_and_read_resource():
    listing = run(lambda c: c.list_resources())
    uris = {r.uri for r in listing.resources}
    assert uris == {
        "artifact://meeting-room-booking/prd/v1.0",
        "artifact://meeting-room-booking/stories/v1.0",
        "artifact://meeting-room-booking/issues/v1.0",
    }
    read = run(lambda c: c.read_resource("artifact://meeting-room-booking/issues/v1.0"))
    assert "ISS-101" in read.contents[0].text


def test_list_and_get_prompt():
    listing = run(lambda c: c.list_prompts())
    assert {p.name for p in listing.prompts} == {"review_story_readiness", "draft_qa_checklist"}
    prompt = run(lambda c: c.get_prompt("draft_qa_checklist", {"story_id": "US-001"}))
    text = prompt.messages[0].content.text
    assert "US-001" in text and "ISS-101" in text


def test_get_prompt_unknown_story_fails():
    with pytest.raises(Exception):
        run(lambda c: c.get_prompt("review_story_readiness", {"story_id": "US-999"}))
