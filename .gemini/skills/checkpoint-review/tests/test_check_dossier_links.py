"""Unit tests for check_dossier_links.py."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = (
    Path(__file__).resolve().parents[1] / "scripts" / "check_dossier_links.py"
)
SPEC = importlib.util.spec_from_file_location("check_dossier_links", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
checker = importlib.util.module_from_spec(SPEC)
sys.modules["check_dossier_links"] = checker
SPEC.loader.exec_module(checker)


class CheckDossierLinksTests(unittest.TestCase):
    """Verify link, portability, and empty-dossier checks."""

    def test_clean_relative_links_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "artifact.json"
            target.write_text("{}", encoding="utf-8")
            readme = root / "README.md"
            readme.write_text(
                "# Dossier\nSee [artifact](./artifact.json#L1) and [docs](https://example.com).\n",
                encoding="utf-8",
            )

            count, issues = checker.audit_target(root, root)
            self.assertEqual(count, 1)
            self.assertEqual(issues, [])

    def test_broken_relative_link_flagged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            readme = root / "README.md"
            readme.write_text("Missing [file](./does-not-exist.md).\n", encoding="utf-8")

            _, issues = checker.audit_target(root, root)
            self.assertEqual(len(issues), 1)
            self.assertEqual(issues[0].category, "broken_link")

    def test_non_portable_machine_paths_flagged_outside_code_fences(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            readme = root / "README.md"
            readme.write_text(
                "Bad link: [plan](file:///Users/mac/project/plan.md)\n"
                "```bash\n"
                "# Ignored inside code fence: /Users/mac/example\n"
                "```\n",
                encoding="utf-8",
            )

            _, issues = checker.audit_target(root, root)
            self.assertEqual(len(issues), 1)
            self.assertEqual(issues[0].category, "non_portable_path")

    def test_empty_dossier_directory_flagged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dossier = root / "S99"
            dossier.mkdir()
            (dossier / ".gitkeep").write_text("", encoding="utf-8")

            count, issues = checker.audit_target(dossier, root)
            self.assertEqual(count, 0)
            self.assertEqual(len(issues), 1)
            self.assertEqual(issues[0].category, "empty_dossier")


if __name__ == "__main__":
    unittest.main()
