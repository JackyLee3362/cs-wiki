import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from content import collect_tags, parse_page, read_sources, render_body, route_id


class ContentTest(unittest.TestCase):
    def test_course_and_article_urls(self):
        self.assertEqual(route_id("docs/index.md"), "overview")
        for course in ("computer-network", "computer-organization"):
            folder = "theory/" + course
            self.assertEqual(route_id(f"docs/{folder}/index.md"), folder + "/chapters")
            self.assertEqual(route_id(f"docs/{folder}/{course}.md"), folder)
        self.assertEqual(route_id("docs/app/git/git.md"), "app/git")
        self.assertEqual(route_id("docs/示例.md", "/自定义/"), "自定义")
        for slug in ("/", "../x", "a//b", "a%2fb", "tags/x", "search", "404", ".hidden"):
            with self.assertRaises(ValueError):
                route_id("docs/file.md", slug)

    def test_duplicates_even_when_one_is_a_draft(self):
        with TemporaryDirectory() as root:
            docs = Path(root) / "docs"
            (docs / "x").mkdir(parents=True)
            (docs / "x.md").write_text("# A")
            (docs / "x/index.md").write_text("---\ndraft: true\n---\n# B")
            with self.assertRaisesRegex(ValueError, "重复路径"):
                read_sources(docs)

    def test_draft_and_tag_aliases(self):
        for value in ('"false"', '""', 'null'):
            with self.assertRaises(ValueError):
                parse_page("docs/test.md", f"---\ndraft: {value}\n---\n# A")
        page = parse_page("docs/x.md", "---\ntags: [macOS, AI, ai, null]\n---\n# 标题")
        tags = collect_tags([page])
        self.assertEqual({t["id"] for t in tags}, {"tags/mac-os", "tags/ai"})
        self.assertTrue(all(t["pages"] == ["x"] for t in tags))

    def test_headings_and_examples(self):
        page = parse_page("docs/x.md", "# A\n# B\n## C\n\n~~~cpp\n# 示例\n#include <string>\n~~~\n")
        self.assertEqual(render_body(page), "## B\n### C\n\n~~~cpp\n# 示例\n#include <string>\n~~~\n")

    def test_literal_xml_and_table_breaks(self):
        page = parse_page("docs/x.md", "# A\n\n<bean>标签与<context:component-scan>\n\n|列|\n|---|\n|A<br>B|")
        body = render_body(page)
        self.assertIn("`<bean>`", body)
        self.assertIn("`<context:component-scan>`", body)
        self.assertIn("A{{< br >}}B", body)
