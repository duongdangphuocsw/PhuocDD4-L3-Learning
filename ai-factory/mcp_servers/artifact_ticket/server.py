"""Thin MCP protocol layer (stdio). Business logic lives in tools.py / store.py.

stdout is reserved for JSON-RPC frames: never print(); log to stderr only.
"""

import json
import logging
import sys
from typing import Any

import anyio
import mcp_types as types
from mcp.server import Server, ServerRequestContext
from mcp.server.stdio import stdio_server

import store
from policy import PolicyEngine, get_host_role, is_tool_preapproved
from redactor import redact_text
from tools import list_tool_definitions


class _RedactingFilter(logging.Filter):
    """Ensure no credential/token leaks into stderr logs."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = redact_text(record.getMessage())
        record.args = ()
        return True


logging.basicConfig(stream=sys.stderr, level=logging.INFO)
for _handler in logging.getLogger().handlers:
    _handler.addFilter(_RedactingFilter())

logger = logging.getLogger("artifact_ticket")
_policy_engine = PolicyEngine()

PROJECT = "meeting-room-booking"
VERSION = "v1.0"

# uri -> (artifact_type, mime_type, description)
RESOURCES: dict[str, tuple[str, str, str]] = {
    f"artifact://{PROJECT}/prd/{VERSION}": ("prd", "text/markdown", "Product Requirements Document"),
    f"artifact://{PROJECT}/stories/{VERSION}": ("stories", "application/json", "User stories with acceptance criteria"),
    f"artifact://{PROJECT}/issues/{VERSION}": ("issues", "application/json", "Issues linked to user stories"),
}

PROMPTS: dict[str, str] = {
    "review_story_readiness": "Review a user story against INVEST and check its acceptance criteria are clear and testable.",
    "draft_qa_checklist": "Draft a QA test checklist from a user story and its related issues.",
}


async def handle_list_tools(
    ctx: ServerRequestContext[Any], params: types.PaginatedRequestParams | None
) -> types.ListToolsResult:
    tools = [
        types.Tool(name=d["name"], description=d["description"], input_schema=d["input_schema"])
        for d in list_tool_definitions()
    ]
    return types.ListToolsResult(tools=tools)


async def handle_call_tool(
    ctx: ServerRequestContext[Any], params: types.CallToolRequestParams
) -> types.CallToolResult:
    result = _policy_engine.execute(
        role=get_host_role(),
        tool_name=params.name,
        raw_args=params.arguments or {},
        approved=is_tool_preapproved(params.name),
    )
    payload = json.dumps(result.model_dump(exclude_none=True), ensure_ascii=False)
    return types.CallToolResult(
        content=[types.TextContent(text=payload)], is_error=result.is_error
    )


async def handle_list_resources(
    ctx: ServerRequestContext[Any], params: types.PaginatedRequestParams | None
) -> types.ListResourcesResult:
    resources = [
        types.Resource(uri=uri, name=f"{PROJECT}-{kind}", description=desc, mime_type=mime)
        for uri, (kind, mime, desc) in RESOURCES.items()
    ]
    return types.ListResourcesResult(resources=resources)


async def handle_read_resource(
    ctx: ServerRequestContext[Any], params: types.ReadResourceRequestParams
) -> types.ReadResourceResult:
    if params.uri not in RESOURCES:
        raise ValueError(f"Unknown resource '{params.uri}'. Known: {', '.join(RESOURCES)}")
    kind, mime, _ = RESOURCES[params.uri]
    content = store.read_artifact(kind)
    text = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False, indent=2)
    return types.ReadResourceResult(
        contents=[types.TextResourceContents(uri=params.uri, mime_type=mime, text=text)]
    )


async def handle_list_prompts(
    ctx: ServerRequestContext[Any], params: types.PaginatedRequestParams | None
) -> types.ListPromptsResult:
    argument = types.PromptArgument(
        name="story_id", description="Story id, format US-<3+ digits>, e.g. 'US-001'.", required=True
    )
    prompts = [
        types.Prompt(name=name, description=desc, arguments=[argument])
        for name, desc in PROMPTS.items()
    ]
    return types.ListPromptsResult(prompts=prompts)


def _find_story(story_id: str) -> dict[str, Any]:
    for story in store.load_stories():
        if story["story_id"] == story_id:
            return story
    known = ", ".join(s["story_id"] for s in store.load_stories())
    raise ValueError(f"Story '{story_id}' not found. Known: {known}")


def _render_prompt(name: str, story_id: str) -> str:
    story = _find_story(story_id)
    story_json = json.dumps(story, ensure_ascii=False, indent=2)
    if name == "review_story_readiness":
        return (
            "Review the user story below.\n"
            "1. Score each INVEST criterion (Independent, Negotiable, Valuable, Estimable, Small, Testable) as pass/fail with one-line reason.\n"
            "2. Check every acceptance criterion is specific, measurable and written in Given/When/Then.\n"
            "3. End with a verdict (READY / NOT READY) and the concrete fixes needed.\n\n"
            f"Story:\n{story_json}"
        )
    issues = [i for i in store.load_issues() if i["story_id"] == story_id]
    issues_json = json.dumps(issues, ensure_ascii=False, indent=2)
    return (
        "Draft a QA checklist for the story below.\n"
        "- One checklist item per acceptance criterion (happy path).\n"
        "- Add negative and edge cases.\n"
        "- Add a regression item for each related issue, noting its status.\n\n"
        f"Story:\n{story_json}\n\nRelated issues:\n{issues_json}"
    )


async def handle_get_prompt(
    ctx: ServerRequestContext[Any], params: types.GetPromptRequestParams
) -> types.GetPromptResult:
    if params.name not in PROMPTS:
        raise ValueError(f"Unknown prompt '{params.name}'. Known: {', '.join(PROMPTS)}")
    story_id = (params.arguments or {}).get("story_id")
    if not story_id:
        raise ValueError("Missing required argument 'story_id' (e.g. 'US-001').")
    text = _render_prompt(params.name, story_id)
    return types.GetPromptResult(
        description=PROMPTS[params.name],
        messages=[types.PromptMessage(role="user", content=types.TextContent(text=text))],
    )


def build_server() -> Server[Any]:
    return Server(
        "artifact-ticket",
        on_list_tools=handle_list_tools,
        on_call_tool=handle_call_tool,
        on_list_resources=handle_list_resources,
        on_read_resource=handle_read_resource,
        on_list_prompts=handle_list_prompts,
        on_get_prompt=handle_get_prompt,
    )


async def main() -> None:
    server = build_server()
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    anyio.run(main)
