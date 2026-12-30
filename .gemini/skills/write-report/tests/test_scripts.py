import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import extract_item  # noqa: E402
import lint_report  # noqa: E402

ROADMAP = """### S05: Runtime
> **Loại:** Checkpoint

**Cần nộp:** Link skill, kèm bảng quyền.

**Tự kiểm trước khi nộp:**
- [x] Giải thích quyền
- [ ] Script cố định

### S06: Next
**Cần nộp:** x
"""

GOOD = """# S05: Runtime

Status: Done

## Submission
- Skill: [SKILL.md](skill.md)

## Steps
1. Tạo script validate và export.
2. Viết unit test.

## Result
- Chạy bằng script cố định, 11/11 test pass.

## Evidence
| a | b |
"""


class ExtractTest(unittest.TestCase):
    def test_parse(self):
        item = extract_item.parse_item(ROADMAP, "S05")
        self.assertEqual(item["title"], "Runtime")
        self.assertEqual(item["deliverable"], "Link skill, kèm bảng quyền.")
        self.assertEqual(item["criteria"], ["Giải thích quyền", "Script cố định"])

    def test_missing(self):
        self.assertIsNone(extract_item.parse_item(ROADMAP, "S99"))


class LintTest(unittest.TestCase):
    def run_lint(self, text: str, with_link: bool = True) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "S05 - Runtime"
            folder.mkdir()
            if with_link:
                (folder / "skill.md").write_text("x")
            report = folder / "report.md"
            report.write_text(text, encoding="utf-8")
            return lint_report.lint(report)

    def test_pass(self):
        self.assertEqual(self.run_lint(GOOD), [])

    def test_wrong_id(self):
        self.assertTrue(any("title" in e for e in self.run_lint(GOOD.replace("S05", "S06", 1))))

    def test_broken_link(self):
        self.assertTrue(any("link" in e for e in self.run_lint(GOOD, with_link=False)))

    def test_absolute_and_todo(self):
        errors = self.run_lint(GOOD + "/Users/x TODO\n")
        self.assertTrue(any("portability" in e for e in errors))
        self.assertTrue(any("placeholder" in e for e in errors))

    def test_empty_required_sections(self):
        for heading, key in (
            ("## Steps", "steps"),
            ("## Result", "result"),
            ("## Evidence", "evidence"),
        ):
            trimmed = GOOD.split(heading)[0]
            self.assertTrue(any(key in e for e in self.run_lint(trimmed)))

    def test_optional_blockers(self):
        with_blockers = GOOD + "\n## Blockers\n- Chờ quyền truy cập.\n"
        self.assertEqual(self.run_lint(with_blockers), [])

    def test_too_long(self):
        self.assertTrue(any("length" in e for e in self.run_lint(GOOD + "x\n" * 60)))


if __name__ == "__main__":
    unittest.main()
