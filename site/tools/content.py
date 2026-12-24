"""Read the source vault without giving Hugo's index.md leaf bundles ownership of subpages."""
import json
import re
import unicodedata
from datetime import date
from pathlib import Path

import yaml
from markdown_it import MarkdownIt

SITE = Path(__file__).resolve().parents[1]
DOCS = SITE.parent / "docs"
LEGACY = {
    "docs/index.md": "overview",
    "docs/theory/computer-network/index.md": "theory/computer-network/chapters",
    "docs/theory/computer-organization/index.md": "theory/computer-organization/chapters",
}
for folder in ("app/git", "app/container/docker", "theory/artificial-intelligence",
               "theory/information-theory", "theory/computer-network", "theory/computer-organization"):
    LEGACY[f"docs/{folder}/{Path(folder).name}.md"] = folder

FRONT = re.compile(r"\A---[ \t]*\n(.*?)^---[ \t]*(?:\n|\Z)", re.S | re.M)
MARKDOWN = MarkdownIt("commonmark").enable("table")
POST_PATH = re.compile(r"post/([0-9]{4})/(\1-[0-9]{2}-[0-9]{2})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md")


def source_key(source):
    """Ignore the archive date when matching blog URLs and navigation rules."""
    post = POST_PATH.fullmatch(source)
    return "post/" + post[3] if post else source.removeprefix("docs/").removesuffix(".md")


def route_id(source, slug=None):
    default = source_key(source).removesuffix("/index")
    route = str(slug if slug is not None else LEGACY.get(source, default)).strip("/")
    route = unicodedata.normalize("NFC", route)
    if (not source.startswith(("docs/", "post/")) or not source.endswith(".md") or Path(source).name.startswith("_")
            or route.endswith("/index") or any(not re.fullmatch(r"[\w-][\w.-]*", p) for p in route.split("/"))
            or route.split("/")[0] in {"index", "tags", "search", "404", "404.html", "pagefind", "_astro"}):
        raise ValueError(f"{source} 无效或保留的路径 {route}")
    return route


def tag_terms(labels):
    """Keep the original tag URLs while preserving the first spelling as the display name."""
    terms = {}
    if not isinstance(labels, list):
        labels = [labels]
    for label in labels:
        label = (label or "").strip()
        if not label:
            continue
        words = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1-\2", label)
        words = re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", words)
        slug = re.sub(r"[\W_]+", "-", words).strip("-").lower()
        if not slug:
            raise ValueError(f"无法生成标签网址 {label}")
        terms.setdefault(slug, label)
    return terms


def parse_page(source, text):
    text = text.lstrip("\ufeff").replace("\r\n", "\n")
    front = FRONT.match(text)
    if not front and re.match(r"---[ \t]*\n", text):
        raise ValueError(f"{source} 缺少 YAML 结束标记")
    meta = (yaml.safe_load(front[1]) or {}) if front else {}
    if source.startswith("post/"):
        post = POST_PATH.fullmatch(source)
        if not post or post[2] != str(meta.get("date")):
            raise ValueError(f"{source} 博客路径应为 post/YYYY/YYYY-MM-DD-english-title.md，日期须与 date 一致")
        date.fromisoformat(post[2])
    body = text[front.end():] if front else text
    title = (meta.get("title") or "").strip()
    heading = re.search(r"^#\s+(.+)$", body, re.M)
    title = title or (heading[1].strip() if heading else "")
    if not title:
        raise ValueError(f"{source} 缺少标题")
    draft = meta.get("draft", False)
    if not isinstance(draft, bool):
        raise ValueError(f"{source} draft 必须为布尔值")
    return dict(source=source, id=route_id(source, meta.get("slug")), title=title, draft=draft,
                tags=tag_terms(meta.get("tags")),
                position=meta.get("sidebar_position"), description=meta.get("description") or "", body=body)


def source_dirs(docs=DOCS):
    return docs, docs.with_name("post"), docs.with_name("draft")


def read_sources(docs=DOCS):
    pages, categories, routes = [], {}, {}
    for file in sorted(file for root in source_dirs(docs) for file in root.rglob("*.md")):
        relative = file.relative_to(docs.parent)
        archived = relative.parts[0] == "draft"
        if archived:
            if len(relative.parts) < 3 or relative.parts[1] not in ("docs", "blog-note"):
                continue
            tail = Path(*relative.parts[2:]).as_posix()
            source = ("docs/" if relative.parts[1] == "docs" else "docs/blog-note/") + tail
        else:
            source = relative.as_posix()
        if file.is_symlink():
            raise ValueError(f"不支持软链接正文 {source}")
        page = parse_page(source, file.read_text(encoding="utf-8"))
        if archived:
            page["draft"] = True
            page["archive_source"] = relative.as_posix()
        key = page["id"].casefold()
        if key in routes:
            raise ValueError(f"重复路径 /{key}/ {routes[key]} 和 {source}")
        routes[key] = source
        pages.append(page)
    for file in docs.rglob("_category_.json"):
        categories[file.parent.relative_to(docs).as_posix()] = json.loads(file.read_text(encoding="utf-8"))
    return pages, categories


def render_body(page):
    # Adjust actual Markdown headings only. Never change hashes inside code examples.
    body = page["body"]
    lines = body.splitlines(keepends=True)
    shift = False
    if re.search(r"^#\s|^=+\s*$|<[a-zA-Z!?]", body, re.M):
        tokens = MARKDOWN.parse(body)
        for i, token in enumerate(tokens):
            if token.type == "html_block" and token.content.startswith(("<?xml", "<![CDATA[", "<!ELEMENT", "<!DOCTYPE")):
                for line in range(*token.map):
                    lines[line] = lines[line].replace("<", "&lt;")
            if token.type == "inline" and token.map:
                # Keep table breaks and literal C++/XML names without enabling raw HTML.
                for child in token.children:
                    literal = child.content
                    if child.type == "link_open" and child.attrGet("href") == "context:component-scan":
                        literal = "<context:component-scan>"
                    elif child.type != "html_inline" or not re.fullmatch(
                            r"<(?:[\w:-]+\s*/?|!(?:ELEMENT|ATTLIST) [^>]+)>", literal):
                        continue
                    replacement = "{{< br >}}" if re.fullmatch(r"<br\s*/?>", literal) else "`" + literal + "`"
                    for line in range(*token.map):
                        lines[line] = lines[line].replace(literal, replacement)
            if token.type != "heading_open":
                continue
            start, end = token.map
            if i == 0 and token.tag == "h1" and tokens[i+1].content.strip() == page["title"]:
                lines[start:end] = [""] * (end - start)
                continue
            shift |= token.tag == "h1"
            if shift and token.tag != "h6":
                if token.markup.startswith("#"):
                    lines[start] = lines[start].replace("#", "##", 1)
                elif token.markup == "=":
                    lines[end - 1] = "---\n"
    if page["id"] == "overview":
        start = next((i for i, line in enumerate(lines) if line.startswith("## ")), 0)
        if start and any(line.startswith("- ") for line in lines[:start]):
            lines.insert(start, "{{< /details >}}\n\n")
            lines.insert(0, '{{< details title="原目录与说明" closed="true" >}}\n')
    return "".join(lines)
