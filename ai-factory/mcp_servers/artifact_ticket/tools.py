"""Tool registry + host-side validation. Never lets a raw exception escape dispatch_tool."""

from collections.abc import Callable
from typing import Any

from pydantic import BaseModel, ValidationError

import schemas
import store
from schemas import ToolResult


def _error(code: str, message: str, fix_hint: str) -> ToolResult:
    return ToolResult(is_error=True, error_code=code, message=message, fix_hint=fix_hint)


def _ok(data: dict[str, Any] | list[Any]) -> ToolResult:
    return ToolResult(is_error=False, data=data)


def get_artifact(args: schemas.GetArtifactInput) -> ToolResult:
    content = store.read_artifact(args.artifact_type)
    return _ok({"artifact_type": args.artifact_type, "content": content})


def list_stories(_: schemas.ListStoriesInput) -> ToolResult:
    stories = [
        {"story_id": s["story_id"], "title": s["title"]} for s in store.load_stories()
    ]
    return _ok(stories)


def get_issue(args: schemas.GetIssueInput) -> ToolResult:
    for issue in store.load_issues():
        if issue["issue_id"] == args.issue_id:
            return _ok(issue)
    known = ", ".join(i["issue_id"] for i in store.load_issues())
    return _error(
        "ISSUE_NOT_FOUND",
        f"Issue '{args.issue_id}' does not exist.",
        f"Use one of the existing ids: {known}, or call search_issues to discover ids.",
    )


def search_issues(args: schemas.SearchIssuesInput) -> ToolResult:
    keyword = args.keyword.lower() if args.keyword else None
    matches = [
        issue
        for issue in store.load_issues()
        if (args.status is None or issue["status"] == args.status)
        and (args.priority is None or issue["priority"] == args.priority)
        and (args.story_id is None or issue["story_id"] == args.story_id)
        and (
            keyword is None
            or keyword in f"{issue['title']} {issue['description']}".lower()
        )
    ]
    return _ok(matches[: args.limit])


def create_draft_ticket(args: schemas.CreateDraftTicketInput) -> ToolResult:
    if args.story_id not in {s["story_id"] for s in store.load_stories()}:
        return _error(
            "STORY_NOT_FOUND",
            f"Story '{args.story_id}' does not exist.",
            "Call list_stories to get valid story_id values.",
        )
    draft = {"draft_id": store.next_draft_id(), **args.model_dump()}
    store.save_draft(draft)
    return _ok(draft)


def delete_artifact(args: schemas.DeleteArtifactInput) -> ToolResult:
    try:
        store.delete_draft(args.draft_id)
    except store.NotFoundError:
        return _error(
            "DRAFT_NOT_FOUND",
            f"Draft '{args.draft_id}' does not exist.",
            "Only drafts created by create_draft_ticket can be deleted; check the draft_id.",
        )
    return _ok({"deleted": args.draft_id})


TOOLS: dict[str, tuple[str, type[BaseModel], Callable[[Any], ToolResult]]] = {
    "get_artifact": (
        "Read-only. Return the full PRD (text), stories or issues (JSON) of the meeting-room-booking project. Use when you need the whole document, not a single item.",
        schemas.GetArtifactInput,
        get_artifact,
    ),
    "list_stories": (
        "Read-only. List all user stories as {story_id, title}. Use to discover valid story_id values.",
        schemas.ListStoriesInput,
        list_stories,
    ),
    "get_issue": (
        "Read-only. Fetch one issue (status, priority, assignee, labels) by exact issue_id such as 'ISS-101'. Use to check an issue's status.",
        schemas.GetIssueInput,
        get_issue,
    ),
    "search_issues": (
        "Read-only. Filter issues by status, priority, story_id and/or keyword. Use when the issue_id is unknown.",
        schemas.SearchIssuesInput,
        search_issues,
    ),
    "create_draft_ticket": (
        "Write. Save a NEW draft ticket (never a real tracker ticket) linked to an existing story_id. Has side effects.",
        schemas.CreateDraftTicketInput,
        create_draft_ticket,
    ),
    "delete_artifact": (
        "Destructive. Permanently delete a draft ticket by draft_id. Source fixtures cannot be deleted.",
        schemas.DeleteArtifactInput,
        delete_artifact,
    ),
}


def list_tool_definitions() -> list[dict[str, Any]]:
    return [
        {"name": name, "description": desc, "input_schema": model.model_json_schema()}
        for name, (desc, model, _) in TOOLS.items()
    ]


def _format_validation_error(error: ValidationError) -> tuple[str, str]:
    details = []
    for err in error.errors():
        field = ".".join(str(p) for p in err["loc"]) or "<root>"
        details.append(f"field '{field}': {err['msg']}")
    message = "Invalid arguments - " + "; ".join(details)
    hint = (
        "Fix the listed fields and retry. Allowed fields and formats are in the tool's "
        "input_schema; do not send fields that are not in the schema."
    )
    return message, hint


def dispatch_tool(tool_name: str, raw_args: Any) -> ToolResult:
    """Validate raw model-proposed args against the schema, then run the handler."""
    if tool_name not in TOOLS:
        return _error(
            "UNKNOWN_TOOL",
            f"Tool '{tool_name}' does not exist.",
            f"Use one of: {', '.join(TOOLS)}.",
        )
    _, model, handler = TOOLS[tool_name]
    try:
        args = model.model_validate(raw_args)
    except ValidationError as exc:
        message, hint = _format_validation_error(exc)
        return _error("INVALID_ARGUMENTS", message, hint)
    try:
        return handler(args)
    except (OSError, KeyError, ValueError) as exc:
        return _error(
            "INTERNAL_ERROR",
            f"Tool '{tool_name}' failed: {type(exc).__name__}.",
            "Retry once; if it persists, report the failure to the user.",
        )
