"""T01 contract: strict tool input models and the uniform ToolResult."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

ISSUE_ID_PATTERN = r"^ISS-\d{3,}$"
STORY_ID_PATTERN = r"^US-\d{3,}$"
DRAFT_ID_PATTERN = r"^DRAFT-\d{3,}$"
MAX_SEARCH_LIMIT = 50

ArtifactType = Literal["prd", "stories", "issues"]
IssueStatus = Literal["open", "in_progress", "blocked", "done"]
IssuePriority = Literal["low", "medium", "high", "critical"]


class StrictInput(BaseModel):
    """Base for all tool inputs: unknown fields raise instead of being dropped."""

    model_config = ConfigDict(extra="forbid")


class GetArtifactInput(StrictInput):
    artifact_type: ArtifactType = Field(
        description="Which fixture artifact to read: 'prd', 'stories' or 'issues'."
    )


class ListStoriesInput(StrictInput):
    pass


class GetIssueInput(StrictInput):
    issue_id: str = Field(
        pattern=ISSUE_ID_PATTERN,
        description="Issue identifier, format ISS-<3+ digits>, e.g. 'ISS-101'.",
    )


class SearchIssuesInput(StrictInput):
    status: IssueStatus | None = Field(default=None, description="Filter by issue status.")
    priority: IssuePriority | None = Field(default=None, description="Filter by priority.")
    story_id: str | None = Field(
        default=None,
        pattern=STORY_ID_PATTERN,
        description="Filter by parent story, format US-<3+ digits>, e.g. 'US-001'.",
    )
    keyword: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="Case-insensitive text matched against title and description.",
    )
    limit: int = Field(
        default=10, ge=1, le=MAX_SEARCH_LIMIT, description="Max results, 1-50 (default 10)."
    )


class CreateDraftTicketInput(StrictInput):
    story_id: str = Field(
        pattern=STORY_ID_PATTERN, description="Parent story, format US-<3+ digits>."
    )
    title: str = Field(min_length=5, max_length=120, description="Short ticket title.")
    description: str = Field(min_length=1, max_length=2000, description="Ticket details.")
    priority: IssuePriority = Field(default="medium", description="Ticket priority.")


class DeleteArtifactInput(StrictInput):
    draft_id: str = Field(
        pattern=DRAFT_ID_PATTERN,
        description="Draft ticket to delete, format DRAFT-<3+ digits>. Source fixtures are never deletable.",
    )


class ToolResult(BaseModel):
    """Uniform result; on is_error=True, message + fix_hint let the model self-correct."""

    is_error: bool
    data: dict[str, Any] | list[Any] | None = None
    error_code: str | None = None
    message: str | None = None
    fix_hint: str | None = None
