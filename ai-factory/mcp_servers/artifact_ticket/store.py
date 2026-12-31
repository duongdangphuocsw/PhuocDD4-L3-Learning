"""Safe file I/O for fixtures (read-only) and draft tickets (sandboxed read/write/delete)."""

import json
from pathlib import Path
from typing import Any

AI_FACTORY_DIR = Path(__file__).resolve().parents[2]
FIXTURES_DIR = (AI_FACTORY_DIR / "fixtures").resolve()
DRAFTS_DIR = (AI_FACTORY_DIR / "exports" / "draft_tickets").resolve()

ARTIFACT_FILES = {
    "prd": "sample-prd-booking.md",
    "stories": "sample-stories-booking.json",
    "issues": "sample-issues-booking.json",
}


class NotFoundError(Exception):
    """Requested record does not exist."""


def _safe_path(base: Path, name: str) -> Path:
    """Resolve name under base; reject anything escaping base (path traversal)."""
    path = (base / name).resolve()
    if not path.is_relative_to(base):
        raise PermissionError(f"Path escapes allowed directory: {name}")
    return path


def read_artifact(artifact_type: str) -> str | dict[str, Any]:
    path = _safe_path(FIXTURES_DIR, ARTIFACT_FILES[artifact_type])
    text = path.read_text(encoding="utf-8")
    return text if artifact_type == "prd" else json.loads(text)


def load_stories() -> list[dict[str, Any]]:
    return read_artifact("stories")["stories"]


def load_issues() -> list[dict[str, Any]]:
    return read_artifact("issues")["issues"]


def next_draft_id() -> str:
    existing = sorted(DRAFTS_DIR.glob("DRAFT-*.json")) if DRAFTS_DIR.exists() else []
    last = int(existing[-1].stem.split("-")[1]) if existing else 0
    return f"DRAFT-{last + 1:03d}"


def save_draft(draft: dict[str, Any]) -> Path:
    DRAFTS_DIR.mkdir(parents=True, exist_ok=True)
    path = _safe_path(DRAFTS_DIR, f"{draft['draft_id']}.json")
    path.write_text(json.dumps(draft, indent=2), encoding="utf-8")
    return path


def delete_draft(draft_id: str) -> None:
    path = _safe_path(DRAFTS_DIR, f"{draft_id}.json")
    if not path.is_file():
        raise NotFoundError(draft_id)
    path.unlink()
