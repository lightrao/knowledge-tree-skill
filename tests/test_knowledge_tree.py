import contextlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SKILL_DIR = Path(__file__).resolve().parents[1] / "skills" / "knowledge-tree"
sys.path.insert(0, str(SKILL_DIR / "scripts"))
import knowledge_tree as kb


class KnowledgeTreeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "notes"

    def write(self, name, body):
        target = self.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")

    def test_no_notes(self):
        self.assertEqual(kb.read_notes(self.root), {})

    def test_tree_and_keyword_search_distinguish_index_from_leaf(self):
        self.write("index.md", "Markdown 聊天去重")
        self.write("整理/去重.md", "用 Markdown 记录聊天去重结论。")
        self.write("整理/归档.md", "原始导出留在本地。")
        self.write(".hidden/草稿.md", "Markdown 聊天去重")
        notes = kb.read_notes(self.root)
        self.assertIn("└── index.md [index]", kb.tree_lines(notes))
        self.assertIn("│   ├── 去重.md", kb.tree_lines(notes))
        self.assertEqual(kb.search_notes(notes, ["markdown", "去重"]), ["整理/去重.md"])

    def test_outgoing_and_incoming_links_exclude_indexes(self):
        self.write("index.md", "[索引](A/a.md)")
        self.write("A/a.md", "[前置知识](../B/%E6%9D%A1%E4%BB%B6%20b.md#条件)")
        self.write("B/条件 b.md", '[应用](../A/a.md "说明")')
        self.write("C/c.md", "[对照](../A/a.md)")
        notes = kb.read_notes(self.root)
        self.assertEqual(kb.related_notes(notes, "A/a.md"), (["B/条件 b.md"], ["B/条件 b.md", "C/c.md"]))
        self.assertEqual(kb.link_errors(notes), [])

    def test_only_note_links_are_checked(self):
        self.write("a.md", "\n".join([
            "[网站](https://example.com/file.md)",
            "[本页](#section)",
            "[图片](screen.png)",
            "![资源](example.md)",
            "`[示例](a-missing.md)`",
            "````markdown",
            "```",
            "[示例](b-missing.md)",
            "````",
            "[坏链接](<missing note.md>)",
            "[越界](../outside.md)",
        ]))
        self.assertEqual(kb.link_errors(kb.read_notes(self.root)), [
            "notes/a.md:10: note not found: missing note.md",
            "notes/a.md:11: link leaves notes/: ../outside.md",
        ])

    def test_does_not_follow_links_outside_notes(self):
        self.write("a.md", "[别名](alias.md)")
        outside = self.root.parent / "outside"
        outside.mkdir()
        (outside / "private.md").write_text("not part of the knowledge base", encoding="utf-8")
        (self.root / "alias.md").symlink_to(outside / "private.md")
        (self.root / "alias-dir").symlink_to(outside, target_is_directory=True)
        notes = kb.read_notes(self.root)
        self.assertEqual(list(notes), ["a.md"])
        self.assertEqual(kb.link_errors(notes), ["notes/a.md:1: note not found: alias.md"])

    def test_cli_uses_the_callers_project_not_the_install_location(self):
        self.write("topic/leaf.md", "A fictional audit note.")
        result = subprocess.run(
            [sys.executable, "-B", str(SKILL_DIR / "scripts" / "knowledge_tree.py"), "search", "audit"],
            cwd=self.root.parent, capture_output=True, text=True, check=True,
        )
        self.assertEqual(result.stdout.strip(), "notes/topic/leaf.md")

    def test_check_cli_returns_failure_for_broken_link(self):
        self.write("index.md", "[不完整](missing.md)")
        error = io.StringIO()
        with patch.object(kb, "NOTES_DIR", self.root), patch("sys.argv", ["knowledge_tree.py", "check"]):
            with contextlib.redirect_stderr(error):
                self.assertEqual(kb.main(), 1)
        self.assertIn("index.md:1", error.getvalue())


if __name__ == "__main__":
    unittest.main()
