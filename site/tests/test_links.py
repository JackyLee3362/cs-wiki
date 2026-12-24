import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from links import prepare_links


class LinksTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.docs = Path(tmp.name) / "docs"
        self.static = Path(tmp.name) / "static"
        (self.docs / "topics").mkdir(parents=True)
        self.source = "docs/topics/index.md"
        self.pages = [
            {"source": self.source, "id": "topics"},
            {"source": "docs/index.md", "id": "overview"},
            {"source": "docs/lang/index.md", "id": "lang"},
            {"source": "docs/app/git/git.md", "id": "app/git"},
            {"source": "docs/work/例 1.md", "id": "work/例 1"},
            {"source": "docs/topics/notes.md", "id": "topics/notes", "draft": True},
        ]

    def resolve(self, body, dev=False):
        self.pages[0]["body"] = body
        mapping, diagnostics = prepare_links(self.pages, dev, self.docs, self.static)
        return mapping.get(self.source, {}), diagnostics

    def test_paths_and_encoding(self):
        _, links = self.resolve(
            "[Git](docs/app/git/git.md?ref=1#特点) [首页](../index.md) [语言](lang/index) "
            "[例子](../work/%E4%BE%8B%201.md#章) [外部](https://example.org/a.md) "
            "[锚点](#标题) [搜索](/search/?q=x) [附件](./file.pdf)"
        )
        self.assertEqual([link["href"] for link in links], [
            "/app/git/?ref=1#特点", "/overview/", "/lang/", "/work/%E4%BE%8B%201/#章",
        ])

    def test_links_between_posts_and_wiki(self):
        self.pages.extend([
            {"source": "post/a.md", "id": "post/a", "body": "[语言](docs/lang/index.md) [草稿](./next.md)"},
            {"source": "post/next.md", "id": "post/next", "draft": True},
        ])
        targets, links = self.resolve("[文章](post/a.md#选型)")
        self.assertEqual(targets, {"post/a.md#选型": "/post/a/#选型"})
        self.assertEqual([link["kind"] for link in links], ["public", "public", "draft"])

    def test_visibility_and_references(self):
        body = "[草稿][note] [错误](docs/missing.md)\n\n[note]: notes.md"
        mapping, _ = self.resolve(body)
        self.assertEqual(mapping, {"notes.md": "", "docs/missing.md": ""})
        self.assertEqual(self.resolve(body, True)[0]["notes.md"], "/topics/notes/")

    def test_audit_skips_examples(self):
        _, links = self.resolve(
            "[首页](docs/index.md) [草稿](notes.md)\n[错误](docs/%ZZ.md) [越界](../../docs/index.md)\n"
            "`[示例](ignored.md)`\n<!-- [忽略](a.md) -->\n```md\n[示例](ignored.md)\n```"
        )
        self.assertEqual([link["kind"] for link in links], ["public", "draft", "missing", "missing"])
        self.assertEqual(links[2]["line"], 2)

    def test_unique_suffix_only_for_shorthand(self):
        self.pages.append({"source": "post/git.md", "id": "post/git"})
        self.assertEqual(self.resolve("[Git](git.md) [指定](docs/git.md)")[0],
                         {"git.md": "/app/git/", "docs/git.md": ""})
        self.pages.append({"source": "docs/other/git.md", "id": "other/git"})
        self.assertEqual(self.resolve("[Git](git.md)")[0]["git.md"], "")

    def test_post_images(self):
        post = self.docs.parent / "post"
        post.mkdir()
        (post / "a.png").write_bytes(b"image")
        self.pages.append({"source": "post/a.md", "id": "post/a", "body": "![截图](./a.png)"})
        mapping, _ = prepare_links(self.pages, False, self.docs, self.static)
        self.assertEqual(mapping["post/a.md"]["./a.png"], "/post/a.png")
        self.assertEqual((self.static / "post/a.png").read_bytes(), b"image")

    def test_local_images(self):
        (self.docs / "图 1.png").write_bytes(b"test")
        targets, _ = self.resolve(
            "![本地][img] ![不可用](local://missing) ![空]() `![例子](./private.png)`\n\n"
            "[img]: ../图%201.png?v=2#detail\n[unused]: ./other.png"
        )
        self.assertTrue(targets["../图%201.png?v=2#detail"].endswith("%E5%9B%BE%201.png?v=2#detail"))
        self.assertEqual([p.name for p in self.static.rglob("*.png")], ["图 1.png"])
        outside = self.docs.parent / "secret.png"
        outside.write_bytes(b"secret")
        (self.docs / "escape.png").symlink_to(outside)
        for path in ["../../secret.png", "../escape.png", "missing.png", "../secret.txt"]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.resolve(f"![图]({path})")
