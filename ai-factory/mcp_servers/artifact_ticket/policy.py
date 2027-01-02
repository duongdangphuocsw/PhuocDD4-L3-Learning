"""Least-privilege MCP policy engine (allow / ask / deny) + redacted JSONL audit trace."""

import json
import logging
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from redactor import redact_text, redact_value
from schemas import ToolResult
from tools import dispatch_tool

Decision = Literal["ALLOW", "ASK", "DENY"]

DEFAULT_ROLE = "readonly-connector"
DEFAULT_RULES_PATH = Path(__file__).resolve().parent / "policy_rules.json"
DEFAULT_TRACE_PATH = (
    Path(__file__).resolve().parents[2] / "exports" / "logs" / "mcp-audit.jsonl"
)

logger = logging.getLogger("artifact_ticket.policy")


def _load_rules(rules_path: Path) -> dict[str, Any]:
    return json.loads(rules_path.read_text(encoding="utf-8"))


class PolicyEngine:
    """Default-deny policy evaluator and redacted JSONL audit logger."""

    def __init__(
        self,
        rules_path: Path = DEFAULT_RULES_PATH,
        trace_path: Path | None = None,
    ) -> None:
        self._rules = _load_rules(rules_path)
        env_trace = os.environ.get("MCP_AUDIT_LOG")
        self.trace_path = (
            trace_path
            if trace_path is not None
            else (Path(env_trace) if env_trace else DEFAULT_TRACE_PATH)
        )

    def evaluate(self, role: str, tool_name: str, approved: bool = False) -> Decision:
        """Return ALLOW, ASK, or DENY. Unknown roles or tools always default-deny."""
        role_cfg = self._rules.get("roles", {}).get(role)
        if not role_cfg:
            return "DENY"
        if tool_name in role_cfg.get("deny", []):
            return "DENY"
        if tool_name in role_cfg.get("allow", []):
            return "ALLOW"
        if tool_name in role_cfg.get("ask", []):
            return "ALLOW" if approved else "ASK"
        default_decision = str(self._rules.get("default_decision", "deny")).upper()
        return "ALLOW" if default_decision == "ALLOW" else "DENY"

    def write_trace(
        self,
        *,
        role: str,
        tool_name: str,
        decision: Decision,
        raw_args: Any,
        result: ToolResult,
        trace_id: str | None = None,
    ) -> dict[str, Any]:
        """Append one redacted JSONL audit record and return it."""
        record = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "trace_id": trace_id or uuid.uuid4().hex[:12],
            "role": role,
            "tool": tool_name,
            "decision": decision,
            "args_redacted": redact_value(raw_args),
            "is_error": result.is_error,
            "error_code": result.error_code,
        }
        self.trace_path.parent.mkdir(parents=True, exist_ok=True)
        with self.trace_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record

    def execute(
        self,
        *,
        role: str,
        tool_name: str,
        raw_args: Any,
        approved: bool = False,
        trace_id: str | None = None,
    ) -> ToolResult:
        """Enforce policy, dispatch tool if allowed, redact errors, and log audit trace."""
        decision = self.evaluate(role, tool_name, approved=approved)

        if decision == "DENY":
            result = ToolResult(
                is_error=True,
                error_code="PERMISSION_DENIED",
                message=f"Role '{role}' is not permitted to call tool '{tool_name}'.",
                fix_hint="Use an allowed read-only tool or request a host role with the required permission.",
            )
        elif decision == "ASK":
            result = ToolResult(
                is_error=True,
                error_code="APPROVAL_REQUIRED",
                message=f"Tool '{tool_name}' requires explicit user approval for role '{role}'.",
                fix_hint="Ask the user to confirm this action before retrying with host approval.",
            )
        else:
            result = dispatch_tool(tool_name, raw_args)
            if result.is_error:
                result = result.model_copy(
                    update={
                        "message": redact_text(result.message) if result.message else None,
                        "fix_hint": redact_text(result.fix_hint) if result.fix_hint else None,
                    }
                )

        record = self.write_trace(
            role=role,
            tool_name=tool_name,
            decision=decision,
            raw_args=raw_args,
            result=result,
            trace_id=trace_id,
        )
        logger.info(
            redact_text(
                f"trace_id={record['trace_id']} role={role} tool={tool_name} "
                f"decision={decision} is_error={result.is_error} error_code={result.error_code}"
            )
        )
        return result


def get_host_role() -> str:
    """Read worker role from host environment; never from model-supplied arguments."""
    return os.environ.get("MCP_WORKER_ROLE", DEFAULT_ROLE).strip() or DEFAULT_ROLE


def is_tool_preapproved(tool_name: str) -> bool:
    """Check host-configured approval list (MCP_APPROVED_TOOLS=tool1,tool2)."""
    raw = os.environ.get("MCP_APPROVED_TOOLS", "")
    approved_tools = {item.strip() for item in raw.split(",") if item.strip()}
    return tool_name in approved_tools
