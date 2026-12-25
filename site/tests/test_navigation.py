import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from navigation import build_navigation, main_menu


def page(path, **fields):
    return dict(source=f"docs/{path}.md", title=path, id=path.removesuffix("/index"), **fields)


class NavigationTest(unittest.TestCase):
    def test_courses_keep_landing_labels_and_numeric_order(self):
        pages = [page("theory/unit/10"), page("theory/unit/2"), page("theory/unit/start"),
                 page("theory/unit/4", position=1), page("theory/index")]
        meta = {"theory/unit": {"label": "单元", "collapsed": False, "link": {"id": "theory/unit/start"}}}
        nav = build_navigation(pages, meta)
        self.assertFalse(nav["topics"])
        course = nav["sidebar"][0]["items"][1]
        self.assertEqual(course["label"], "单元")
        self.assertFalse(course["collapsed"])
        self.assertEqual([x["slug"] for x in course["items"]],
                         ["theory/unit/start", "theory/unit/4", "theory/unit/2", "theory/unit/10"])
        self.assertEqual(course["items"][0]["attrs"], {"data-section": "theory/unit"})

    def test_specific_rules_and_single_page_shortcuts(self):
        pages = [page("lang/sql/query"), page("lang/java/index"), page("app/git/branch"),
                 page("app/git/index"), page("solution/harbor-image-publish"),
                 page("solution/tool-research-pipeline"), page("app/note/test", draft=True)]
        pages[0]["id"] = "custom-url"
        nav = build_navigation(pages, {})
        topics = nav["topics"]
        self.assertEqual([t["label"] for t in topics], ["开发", "数据", "运维", "AI", "应用"])
        groups = {g["id"]: g for t in topics for g in t["groups"]}
        self.assertEqual(groups["sql"]["href"], "/custom-url/")
        self.assertEqual(groups["git"]["href"], "/overview/#git")
        self.assertEqual(groups["git"]["items"][0]["id"], "app/git")
        self.assertTrue(groups["notes"]["items"][0]["label"].startswith("草稿 · "))
        self.assertCountEqual([p["id"] for g in groups.values() for p in g["items"]], [p["id"] for p in pages])
        menu = main_menu(topics)
        self.assertEqual([m["name"] for m in menu if "parent" not in m],
                         ["总览", "基础", "开发", "数据", "运维", "AI", "应用", "博客", "标签", "搜索", "GitHub"])
        self.assertEqual(menu[-2]["params"]["type"], "search")
        self.assertIn("/theory/computer-network/chapters/", [m.get("url") for m in menu])
        self.assertIn("/overview/#git", [m.get("url") for m in menu])
