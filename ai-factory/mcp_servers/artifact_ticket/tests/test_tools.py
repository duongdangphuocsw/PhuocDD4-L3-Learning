import json

import pytest

import store
from tools import dispatch_tool, list_tool_definitions


@pytest.fixture(autouse=True)
def sandbox_drafts(tmp_path, monkeypatch):
    """Redirect draft writes so tests never touch real exports/."""
    monkeypatch.setattr(store, "DRAFTS_DIR", tmp_path.resolve())


def assert_error(result, code: str, *fragments: str):
    assert result.is_error is True
    assert result.error_code == code
    assert result.fix_hint
    for fragment in fragments:
        assert fragment in result.message


# --- valid calls ---

def test_get_artifact_all_types():
    assert "PRD" in dispatch_tool("get_artifact", {"artifact_type": "prd"}).data["content"]
    for kind in ("stories", "issues"):
        result = dispatch_tool("get_artifact", {"artifact_type": kind})
        assert result.is_error is False and isinstance(result.data["content"], dict)


def test_list_stories():
    result = dispatch_tool("list_stories", {})
    assert result.is_error is False
    assert [s["story_id"] for s in result.data][:3] == ["US-001", "US-002", "US-003"]


def test_get_issue_valid():
    result = dispatch_tool("get_issue", {"issue_id": "ISS-103"})
    assert result.is_error is False
    assert result.data["priority"] == "critical"


def test_search_issues_filters_and_limit():
    blocked = dispatch_tool("search_issues", {"status": "blocked"})
    assert {i["issue_id"] for i in blocked.data} == {"ISS-105", "ISS-106"}
    assert len(dispatch_tool("search_issues", {"limit": 2}).data) == 2
    by_keyword = dispatch_tool("search_issues", {"keyword": "TIMEZONE", "story_id": "US-003"})
    assert [i["issue_id"] for i in by_keyword.data] == ["ISS-106"]


def test_create_and_delete_draft():
    created = dispatch_tool(
        "create_draft_ticket",
        {"story_id": "US-001", "title": "Add retry on 409", "description": "Client retry."},
    )
    assert created.is_error is False
    draft_id = created.data["draft_id"]
    assert json.loads((store.DRAFTS_DIR / f"{draft_id}.json").read_text())["priority"] == "medium"
    deleted = dispatch_tool("delete_artifact", {"draft_id": draft_id})
    assert deleted.data == {"deleted": draft_id}
    assert not (store.DRAFTS_DIR / f"{draft_id}.json").exists()


# --- error cases ---

def test_bad_issue_id_format():
    assert_error(
        dispatch_tool("get_issue", {"issue_id": "101"}),
        "INVALID_ARGUMENTS",
        "issue_id",
        "ISS-",
    )


def test_bad_status_enum():
    assert_error(
        dispatch_tool("search_issues", {"status": "pending"}), "INVALID_ARGUMENTS", "status", "open"
    )


def test_missing_required_field():
    assert_error(dispatch_tool("get_issue", {}), "INVALID_ARGUMENTS", "issue_id", "required")


def test_extra_field_forbidden():
    result = dispatch_tool("get_issue", {"issue_id": "ISS-101", "assignee_email": "a@b.c"})
    assert_error(result, "INVALID_ARGUMENTS", "assignee_email", "not permitted")


@pytest.mark.parametrize("limit", [0, 51])
def test_limit_out_of_range(limit):
    assert_error(dispatch_tool("search_issues", {"limit": limit}), "INVALID_ARGUMENTS", "limit")


def test_issue_not_found_lists_valid_ids():
    result = dispatch_tool("get_issue", {"issue_id": "ISS-999"})
    assert_error(result, "ISSUE_NOT_FOUND", "ISS-999")
    assert "ISS-101" in result.fix_hint


def test_non_dict_args_and_unknown_tool():
    assert_error(dispatch_tool("get_issue", "ISS-101"), "INVALID_ARGUMENTS")
    assert_error(dispatch_tool("drop_database", {}), "UNKNOWN_TOOL", "drop_database")


def test_draft_unknown_story_and_delete_missing():
    result = dispatch_tool(
        "create_draft_ticket", {"story_id": "US-999", "title": "Some title", "description": "x"}
    )
    assert_error(result, "STORY_NOT_FOUND", "US-999")
    assert_error(dispatch_tool("delete_artifact", {"draft_id": "DRAFT-001"}), "DRAFT_NOT_FOUND")


def test_path_traversal_blocked_by_schema():
    assert_error(
        dispatch_tool("delete_artifact", {"draft_id": "../../fixtures/sample-prd-booking"}),
        "INVALID_ARGUMENTS",
        "draft_id",
    )


def test_tool_definitions_cover_six_tools_with_schema():
    defs = list_tool_definitions()
    assert len(defs) == 6
    assert all(d["description"] and d["input_schema"]["additionalProperties"] is False for d in defs)
