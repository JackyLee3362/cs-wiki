"""Resolve original Markdown destinations before Hugo renders the generated pages."""
import posixpath
import re
import shutil
from urllib.parse import quote, unquote

from markdown_it import MarkdownIt


# Keep the spelling Goldmark receives, including raw Chinese characters and existing escapes.
parser = MarkdownIt("commonmark", {"store_labels": True}).enable("table")
parser.normalizeLink = lambda url: url
absolute = re.compile(r"^(?:[a-z][\w+.-]*:|[/?#])", re.I)
image_types = {".avif", ".gif", ".jpeg", ".jpg", ".png", ".svg", ".webp"}


def destinations(body):
    env = {}
    for token in parser.parse(body, env):
        if token.type != "inline":
            continue
        line = token.map[0] + 1
        for child in token.children:
            if child.type in ("softbreak", "hardbreak"):
                line += 1
            elif child.type == "image":
                yield line, child.attrGet("src"), True
            elif child.type == "link_open" and "label" not in child.meta:
                yield line, child.attrGet("href"), False
    # Audit a reference at its definition, even when used more than once.
    for ref in env.get("references", {}).values():
        yield ref["map"][0] + 1, ref["href"], False


def lookup(source, name, files):
    if "\\" in name or "\x00" in name or name.startswith("/"):
        return None
    explicit = name.startswith(("docs/", "post/"))
    root, _, relative = (name if explicit else source).partition("/")
    path = relative if explicit else posixpath.join(posixpath.dirname(relative), name)
    path = posixpath.normpath(path)
    if path == ".." or path.startswith(("../", "/")):
        return None

    def find(key):
        if key.endswith(".md"):
            return files.get(key)
        return files.get(key + ".md") or files.get(posixpath.join(key, "index.md"))

    page = find(root + "/" + path)
    if page or explicit or name.startswith("."):
        return page
    page = find(posixpath.normpath(root + "/" + name))
    if page:
        return page
    suffix = "/" + (name if name.endswith(".md") else name + ".md")
    matches = [page for key, page in files.items() if key.startswith(root + "/") and key.endswith(suffix)]
    return matches[0] if len(matches) == 1 else None


def copy_image(source, name, docs, static):
    root = docs.parent / source.split("/")[0]
    file = (docs.parent / source).parent.joinpath(name).resolve()
    if not file.is_relative_to(root) or file.suffix.lower() not in image_types or not file.is_file():
        raise ValueError(f"{source} 无效图片 {name}")
    path = file.relative_to(docs if root == docs else docs.parent)
    target = static / path
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(file, target)
    return "/" + quote(path.as_posix())


def prepare_links(pages, development, docs, static):
    """Map each source's raw destinations to URLs, using an empty value for plain text."""
    files = {page["source"]: page for page in pages}
    mapping, diagnostics = {}, []
    for source, page in files.items():
        if page.get("draft") and not development:
            continue
        targets = {}
        for line, url, image in destinations(page.get("body", "")):
            if not url or absolute.match(url):
                continue
            path = re.split(r"[?#]", url, 1)[0]
            tail = url[len(path):]
            try:
                name = unquote(path, errors="strict")
            except UnicodeDecodeError:
                name = ""
            if image:
                targets[url] = copy_image(source, name, docs.resolve(), static) + tail
                continue
            if re.search(r"\.(?!md$)[a-z][a-z0-9]*$", name, re.I):
                continue
            target = lookup(source, name, files) if name and not re.search(r"%(?![\da-fA-F]{2})", path) else None
            link = {"source": source, "line": line, "url": url, "kind": "missing"}
            targets[url] = ""
            if target:
                kind = "draft" if target.get("draft") else "public"
                href = "/" + quote(target["id"]) + "/" + tail
                link.update(target=target["source"], kind=kind, href=href)
                if development or kind == "public":
                    targets[url] = href
            diagnostics.append(link)
        if targets:
            mapping[source] = targets
    return mapping, diagnostics
