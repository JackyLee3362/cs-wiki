import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from content import DOCS, parse_page, read_sources, render_body, route_id
from navigation import build_navigation


class ContentTest(unittest.TestCase):
    def test_public_site_is_limited_to_theory(self):
        pages, _ = read_sources(DOCS)
        unexpected = [p["source"] for p in pages if not p["draft"]
                      and p["source"] != "docs/index.md" and not p["source"].startswith("docs/theory/")]
        self.assertEqual(unexpected, [])

    def test_archived_notes_are_only_drafts_and_keep_original_source(self):
        with TemporaryDirectory() as root:
            root = Path(root)
            docs = root / "docs"
            docs.mkdir()
            archived = root / "draft/docs/app/example.md"
            archived.parent.mkdir(parents=True)
            archived.write_text("---\ntitle: 原公开文章\ndraft: false\n---\n正文")
            blog = root / "draft/blog-note/2026/note.md"
            blog.parent.mkdir(parents=True)
            blog.write_text("---\ntitle: 博客草稿\n---\n正文")
            pages, _ = read_sources(docs)
            self.assertEqual(
                [(p["source"], p["draft"]) for p in pages],
                [("docs/blog-note/2026/note.md", True), ("docs/app/example.md", True)],
            )
            self.assertEqual(archived.read_text(), "---\ntitle: 原公开文章\ndraft: false\n---\n正文")

    def test_post_routes_and_backup_navigation(self):
        with TemporaryDirectory() as root:
            docs = Path(root) / "docs"
            posts = Path(root) / "post/2026"
            docs.mkdir()
            posts.mkdir(parents=True)
            (posts / "2026-09-01-server-backup-tools.md").write_text(
                "---\ntitle: 服务器备份工具对比与选择\ndate: 2026-09-01\n---\n")
            (posts / "2026-09-01-next.md").write_text("---\ndate: '2026-09-01'\ndraft: true\n---\n# 下一篇")
            pages, categories = read_sources(docs)
            self.assertEqual([(p["id"], p["draft"]) for p in pages],
                             [("post/next", True), ("post/server-backup-tools", False)])
            topics = build_navigation([p for p in pages if not p["draft"]], categories)["topics"]
            self.assertEqual(topics[0]["label"], "运维")
            self.assertEqual(topics[0]["groups"][0]["label"], "备份与同步")
            (docs / "old.md").write_text("---\nslug: /post/server-backup-tools/\n---\n# 重复")
            with self.assertRaisesRegex(ValueError, "重复路径"):
                read_sources(docs)

    def test_post_filename_matches_date_and_english_slug(self):
        text = "---\ntitle: 文章\ndate: 2025-09-23\n---\n"
        self.assertEqual(parse_page("post/2025/2025-09-23-docker-compose-502.md", text)["id"],
                         "post/docker-compose-502")
        for name in ("article.md", "2026/2025-09-23-article.md", "2025/2025-09-24-article.md",
                     "2025/2025-09-23-中文.md", "2025/2025-09-23-Bad_name.md"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "博客"):
                parse_page("post/" + name, text)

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
        self.assertEqual(page["tags"], {"mac-os": "macOS", "ai": "AI"})

    def test_tag_urls_preserve_display_names(self):
        page = parse_page("docs/x.md", "---\ntags: [macOS, macos, CI/CD, app/gui, GitHub Actions, 备份]\n---\n# X")
        self.assertEqual(page["tags"], {"mac-os": "macOS", "macos": "macos", "ci-cd": "CI/CD",
                                        "app-gui": "app/gui", "git-hub-actions": "GitHub Actions", "备份": "备份"})
        with self.assertRaisesRegex(ValueError, "无法生成标签网址"):
            parse_page("docs/x.md", "---\ntags: ['___']\n---\n# X")

    def test_headings_and_examples(self):
        page = parse_page("docs/x.md", "# A\n# B\n## C\n\n~~~cpp\n# 示例\n#include <string>\n~~~\n")
        self.assertEqual(render_body(page), "## B\n### C\n\n~~~cpp\n# 示例\n#include <string>\n~~~\n")

    def test_literal_xml_and_table_breaks(self):
        page = parse_page("docs/x.md", "# A\n\n<bean>标签与<context:component-scan>\n\n|列|\n|---|\n|A<br>B|")
        body = render_body(page)
        self.assertIn("`<bean>`", body)
        self.assertIn("`<context:component-scan>`", body)
        self.assertIn("A{{< br >}}B", body)
