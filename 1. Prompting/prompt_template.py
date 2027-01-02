"""Strict, versioned prompt template renderer with XML escaping and audit logging."""

from __future__ import annotations

import hashlib
import html
import logging
import re
from dataclasses import dataclass
from pathlib import Path

PLACEHOLDER_RE = re.compile(r"\{\{([a-zA-Z_][a-zA-Z0-9_]*)\}\}")
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)

LOGGER = logging.getLogger("prompt_template")


@dataclass(frozen=True)
class RenderedPrompt:
    """Immutable result of rendering a versioned prompt template."""

    template_id: str
    version: str
    content: str
    sha256: str


@dataclass(frozen=True)
class PromptTemplate:
    """Versioned prompt template loaded from a markdown file with frontmatter."""

    template_id: str
    version: str
    body: str

    @classmethod
    def from_file(cls, path: Path) -> PromptTemplate:
        """Load template metadata (`template_id`, `version`) and body from disk."""
        raw = path.read_text(encoding="utf-8")
        return cls.from_text(raw, source=str(path))

    @classmethod
    def from_text(cls, raw: str, source: str = "<string>") -> PromptTemplate:
        """Parse frontmatter metadata and template body from raw markdown text."""
        match = FRONTMATTER_RE.match(raw)
        if not match:
            raise ValueError(f"Template {source} is missing YAML frontmatter with template_id and version.")

        metadata: dict[str, str] = {}
        for line in match.group(1).splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if ":" not in stripped:
                raise ValueError(f"Invalid frontmatter line in {source}: {line!r}")
            key, val = stripped.split(":", 1)
            metadata[key.strip()] = val.strip().strip("\"'")

        template_id = metadata.get("template_id")
        version = metadata.get("version")
        if not template_id or not version:
            raise ValueError(f"Template {source} must define both 'template_id' and 'version'.")

        body = raw[match.end():]
        return cls(template_id=template_id, version=version, body=body)

    def required_variables(self) -> frozenset[str]:
        """Return all `{{var}}` placeholder names present in the template body."""
        return frozenset(PLACEHOLDER_RE.findall(self.body))

    def render(self, variables: dict[str, str], *, logger: logging.Logger | None = None) -> RenderedPrompt:
        """Render strictly (raise on missing vars), XML-escape values, and log hash."""
        required = self.required_variables()
        missing = sorted(required - set(variables.keys()))
        if missing:
            raise KeyError(
                f"Template {self.template_id}@{self.version} missing required variable(s): {', '.join(missing)}"
            )

        def _replace(match: re.Match[str]) -> str:
            key = match.group(1)
            value = str(variables[key])
            # Escape XML metacharacters so untrusted text cannot close surrounding tags.
            return html.escape(value, quote=False)

        rendered = PLACEHOLDER_RE.sub(_replace, self.body)
        digest = hashlib.sha256(rendered.encode("utf-8")).hexdigest()

        active_logger = logger or LOGGER
        active_logger.info(
            "rendered_prompt template_id=%s version=%s sha256=%s",
            self.template_id,
            self.version,
            digest,
        )

        return RenderedPrompt(
            template_id=self.template_id,
            version=self.version,
            content=rendered,
            sha256=digest,
        )
