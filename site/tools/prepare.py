"""Prepare Hugo section bundles without renaming or rewriting the source notes."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from content import DOCS, SITE, read_sources, render_body
from links import prepare_links
from navigation import build_navigation, main_menu


def write(path, value):
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False)
    if path.exists() and path.read_text(encoding="utf-8") == value:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8")


def homepage(topics):
    cards = ['{{< card link="/theory/" title="基础" >}}']
    for topic in topics:
        cards.append('{{< card link="/overview/#%s" title="%s" >}}' % (topic["id"], topic["label"]))
    return "\n\n".join([
        '{{< hextra/hero-container cols="1" >}}',
        '{{< hextra/hero-headline >}}计算机知识库{{< /hextra/hero-headline >}}',
        '{{< hextra/hero-subtitle >}}计算机基础理论与课程笔记{{< /hextra/hero-subtitle >}}',
        '{{< hextra/hero-button text="进入知识库" link="/overview/" >}}',
        '{{< cards >}}\n' + "\n".join(cards) + '\n{{< /cards >}}',
        '{{< /hextra/hero-container >}}',
    ])


def topic_directory(topics):
    lines = ["## 基础", "[理论与原理总览](/theory/)"]
    for topic in topics:
        lines.append("## %s {#%s}" % (topic["label"], topic["id"]))
        for group in topic["groups"]:
            lines.append("### %s {#%s}" % (group["label"], group["id"]))
            entries = []
            for item in group["items"]:
                title = item["label"].replace("[", r"\[").replace("]", r"\]")
                entries.append(f'[{title}](/{item["id"]}/)')
            lines.append(" · ".join(entries))
    return "\n\n".join(lines) + "\n\n"


def emit_content(output, visible, tags, navigation):
    files = set()
    pages = {p["id"]: p for p in visible}
    by_source = {p["source"]: p["id"] for p in visible}
    topics = navigation["topics"]

    def emit(path, title, body="", route="", **meta):
        fields = dict(title=title, **meta)
        if route:
            fields.update(url="/" + route + "/", wikiid=route)
        file = output / path
        write(file, json.dumps(fields, ensure_ascii=False) + "\n\n" + body)
        files.add(file)

    def article(path, item, weight, **fields):
        p = pages.pop(item["slug"])
        source = Path(p["source"])
        companion = by_source.get(str(source.parent / (source.parent.name + ".md"))) if source.name == "index.md" else None
        body = render_body(p)
        if p["id"] == "overview":
            body = topic_directory(topics) + body
        emit(path, p["title"], body, p["id"], source=p["source"], tags=list(p["tags"]), type="docs", breadcrumbs=False,
             description=p["description"], draft=p["draft"], companion=companion or "", weight=weight, **fields)

    def section(folder, title, items):
        # Each course or topic group is a Hugo section. Hextra displays the current
        # section's siblings and chapters, without embedding the whole wiki on every page.
        emit(folder + "/_index.md", title, sidebar={"exclude": True},
             build={"render": "never"}, sitemap={"disable": True})
        for weight, item in enumerate(items, 1):
            key = f"{folder}/{weight:03}"
            if "items" in item:
                landing, *chapters = item["items"]
                article(key + "/_index.md", landing, weight, linkTitle=item["label"])
                for pos, chapter in enumerate(chapters, 1):
                    article(f"{key}/{pos:03}.md", chapter, pos)
            else:
                article(key + ".md", item, weight)

    emit("_index.md", "计算机知识库", homepage(topics), layout="hextra-home")
    emit("search.md", "搜索知识库", route="search", sidebar={"exclude": True})
    # Hugo builds the taxonomy and term lists. Only supply their display names.
    emit("tags/_index.md", "全部标签", sidebar={"exclude": True})
    for slug, label in tags.items():
        emit(f"tags/{slug}/_index.md", label)

    for i, branch in enumerate(navigation["sidebar"]):
        if "slug" in branch:
            article("overview.md", branch, 1, sidebar={"exclude": True}, prev=False, next=False)
            continue
        for j, group in enumerate(branch["items"]):
            if "items" in group:
                section(f"section-{i}-{j}", group["label"], group["items"])
            elif "slug" in group:
                article(f"index-{i}-{j}.md", group, j, sidebar={"exclude": True}, prev=False, next=False)
    if pages:
        raise ValueError(f"未归档的页面 {list(pages)[:5]}")
    for old in set(output.rglob("*.md")) - files:
        old.unlink()
    # Empty top-level directories can create implicit Hugo section pages.
    for directory in sorted(output.rglob("*"), reverse=True):
        if directory.is_dir() and not any(directory.iterdir()):
            directory.rmdir()


def prepare(development=False, dependencies=True):
    cache = SITE / (".wiki-dev" if development else ".wiki")
    pages, categories = read_sources()
    invalid = [p["source"] for p in pages if not p["draft"]
               and p["source"] != "docs/index.md" and not p["source"].startswith("docs/theory/")]
    if invalid:
        raise ValueError(f"非理论文档不能公开：{', '.join(invalid[:5])}")
    visible = [p for p in pages if development or not p["draft"]]
    tags = {}
    for page in visible:
        for slug, label in page["tags"].items():
            tags.setdefault(slug, label)
    navigation = build_navigation(visible, categories)
    if dependencies:
        mermaid = any(re.search(r"^\s*(?:\x60{3,}|~{3,})\s*mermaid\b", p["body"], re.M) for p in visible)
        subprocess.run(["sh", "tools/dependencies.sh"] + (["--mermaid"] if development or mermaid else []),
                       cwd=SITE, check=True)

    if (cache / "static").exists():
        shutil.rmtree(cache / "static")
    (cache / "static").mkdir(parents=True)
    links, diagnostics = prepare_links(pages, development, DOCS, cache / "static")
    write(cache / "links.json", diagnostics)
    write(cache / "data/links.json", links)
    write(cache / "data/wiki.json", dict(titles={p["id"]: p["title"] for p in visible}))
    write(cache / "config.json", {
        "contentDir": f"{cache.name}/content", "dataDir": f"{cache.name}/data",
        "staticDir": ["static", f"{cache.name}/static"],
        "menus": {
            "main": main_menu(navigation["topics"]),
            "sidebar": [dict(name=name, url=url, weight=i) for i, (name, url) in enumerate([
                ("基础", "/theory/"), *((t["label"], "/overview/#" + t["id"]) for t in navigation["topics"]),
                ("标签", "/tags/"),
            ], 1)],
        },
    })
    emit_content(cache / "content", visible, tags, navigation)
    print(f"已准备 {len(visible)} 篇文章、{len(tags)} 个标签", flush=True)


if __name__ == "__main__":
    prepare("--drafts" in sys.argv)
