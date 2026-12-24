"""Audit the actual release artefact, including rendered fragments and the search index."""
import json
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

from content import SITE, read_sources

ORIGIN = "https://wiki.jackylee.top"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def local(url, path="/"):
    target = urlsplit(urljoin(ORIGIN + path, url))
    if target.scheme in ("file", "local"):
        raise ValueError(f"{path} 引用本机地址")
    if target.netloc == urlsplit(ORIGIN).netloc:
        return unquote(target.path), unquote(target.fragment)


class Page(HTMLParser):
    def __init__(self, file, path):
        super().__init__()
        self.path, self.headings = path, 0
        self.ids, self.refs = set(), set()
        self.feed(file.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "h1":
            self.headings += 1
        for key, value in attrs:
            if key == "id":
                self.ids.add(value)
            if key in ("src", "href") and value:
                ref = local(value, self.path)
                if ref:
                    self.refs.add(ref)


def verify():
    dist = SITE / "dist"
    pages, _ = read_sources()
    public = [p for p in pages if not p["draft"]]
    docs = {p["source"]: "/" + p["id"] + "/" for p in public}
    assignments = [(docs[p["source"]], f"/tags/{slug}/") for p in public for slug in p["tags"]]
    tags = {term for _, term in assignments}
    expected = {"/", "/404.html", "/search/", "/tags/", *docs.values(), *tags}
    output = {"/" + f.relative_to(dist).as_posix(): f for f in dist.rglob("*") if f.is_file()}
    routes = {key.removesuffix("index.html"): Page(f, key.removesuffix("index.html"))
              for key, f in output.items() if key.endswith(".html")}
    errors = []
    if expected != routes.keys():
        errors.append(f"路由差异 {sorted(expected ^ routes.keys())[:10]}")
    for article, term in assignments:
        if article not in routes or term not in routes:
            continue
        if (term, "") not in routes[article].refs or (article, "") not in routes[term].refs:
            errors.append(f"标签缺少双向链接 {article} ↔ {term}")
    for path in output:
        if path.endswith((".md", ".mdx", ".map")) or "/.wiki" in path:
            errors.append("不应发布 " + path)
    for path, page in routes.items():
        if page.headings != 1:
            errors.append(f"{path} H1 数量 {page.headings}")
        for dest, fragment in page.refs:
            if dest in output and dest not in routes:
                continue
            if dest not in routes or fragment and fragment not in routes[dest].ids:
                errors.append(f"{path} → {dest}#{fragment}")

    reached = {"/"}
    stack = ["/"]
    while stack:
        for dest, _ in routes[stack.pop()].refs:
            if dest in routes and dest not in reached:
                reached.add(dest)
                stack.append(dest)
    for path in expected - reached - {"/404.html", "/search/"}:
        errors.append("不可达 " + path)

    links = load(SITE / ".wiki/links.json")
    known = load(SITE / "tests/known-missing.json")
    allowed = Counter((src, url) for src, urls in known.items() for url in urls)
    for link in links:
        src, url = link["source"], link["url"]
        if link["kind"] == "missing":
            allowed[src, url] -= 1
            if allowed[src, url] < 0:
                errors.append(f"{src}:{link['line']} 新增缺失 {url}")
        elif link["kind"] == "public" and local(link["href"]) not in routes[docs[src]].refs:
            errors.append(f"{src}:{link['line']} 未输出 {url}")

    urls = [node.text for node in ElementTree.parse(dist / "sitemap.xml").iterfind(".//{*}loc")]
    sitemap = {unquote(urlsplit(url).path) for url in urls if url.startswith(ORIGIN + "/")}
    if len(sitemap) != len(urls) or sitemap != expected - {"/404.html"}:
        errors.append(f"站点地图差异 {sorted(sitemap ^ (expected - {'/404.html'}))[:6]}")
    indexes = list(dist.glob("zh-cn.search-data.*.json"))
    if len(indexes) != 1 or set(map(unquote, load(indexes[0]))) != set(docs.values()):
        errors.append("搜索索引与公开文章不一致")
    if errors:
        raise SystemExit("\n".join(errors[:25]) + f"\n共 {len(errors)} 项错误")
    counts = Counter(item["kind"] for item in links)
    print(f"验证通过：{len(routes)} 个 HTML，{len(public)} 篇公开文章，{len(tags)} 个标签，{counts['public']} 处正文链接")
    print(f"保留文字：{counts['draft']} 处草稿，{counts['missing']} 处历史缺失")


if __name__ == "__main__":
    verify()
