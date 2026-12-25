"""Build Hextra menus, the subject directory and ordered course navigation."""
import re
from collections import defaultdict
from math import inf

from content import source_key


# Match the most specific source path so custom public URLs never change classification.
SECTIONS = [
  ['development', '开发', [
    ['languages', '编程语言', ['lang', 'post/spock-unit-testing']],
    ['frameworks', '框架与后端', ['framework', 'app/server', 'work/microservices']],
    ['git', 'Git 与代码托管', ['app/git', 'post/git-basics', 'post/git-advanced']],
    ['editors', '编辑器与 IDE', ['app/editor', 'app/vscode', 'app/devtools/idea', 'app/devtools/compare-code-editor']],
    ['devtools', '开发工具与构建', ['app/devtools', 'app/android', 'post/java-service-troubleshooting', 'software/moc-api-收集',
                               'post/multi-language-version-management']],
    ['websites', '博客与建站', ['app/blog', 'post/personal-blog-frameworks', 'post/hugo-quickstart']],
    ['projects', '项目与源码', ['skill', 'post/open-source-project-docs']],
    ['career', '开发经验与阅读', ['work']],
  ]],
  ['data', '数据', [
    ['sql', 'SQL', ['lang/sql']],
    ['databases', '数据库', ['app/database', 'work/redis', 'post/mysql-source-debugging']],
    ['clients', '数据库客户端与管理', ['app/database-cli']],
    ['analysis', '分析与可视化', ['app/science', 'software/moc-data-analystic-数据分析', 'post/technical-diagram-tools']],
  ]],
  ['operations', '运维', [
    ['linux', 'Linux', ['system/linux', 'app/linux', 'post/linux-scheduled-task-operations']],
    ['systems', '桌面系统与虚拟机', ['system', 'app/macos', 'app/windows']],
    ['terminal', '终端与命令行', ['app/terminal', 'software/moc-tool-cmd', 'post/dotfiles-tools']],
    ['network', '网络与代理', ['app/network', 'solution/squid-restricted-proxy']],
    ['containers', '容器与镜像', ['app/container', 'post/harbor-image-publish', 'post/docker-compose-502']],
    ['hosting', '部署与监控', ['app/ops', 'post/ansible-batch-config', 'solution']],
    ['backup', '备份与同步', ['app/backup', 'app/cloud-storage', 'post/cryptomator-encrypted-sync',
                         'post/server-backup-tools', 'post/personal-cloud-storage']],
    ['security', '安全与加密', ['app/security', 'post/personal-password-managers']],
  ]],
  ['ai', 'AI', [
    ['ai-tools', 'AI 工具', ['app/ai']],
    ['ai-workflows', 'AI 工作流', ['solution/tool-research-pipeline']],
    ['ai-reading', '模型与资料', ['model', 'software/moc-ai']],
  ]],
  ['apps', '应用', [
    ['notes', '笔记与知识管理', ['app/note']],
    ['browsers', '浏览器与书签', ['app/browser']],
    ['files', '文件与文档', ['app/files', 'post/local-file-search']],
    ['media', '影音与图像', ['app/media', 'post/photo-management-tools']],
    ['communication', '通信与资讯', ['app/communication', 'app/information']],
    ['productivity', '办公与效率', ['app/productivity', 'app/finance', 'app/input', 'software/moc-erp',
                           'post/beancount-alipay-wechat']],
    ['software', '软件与工具合集', ['app', 'software']],
  ]],
]

COURSES = [
    ("理论与原理总览", "/theory/"),
    ("数据结构", "/theory/data-structures/"),
    ("计算机网络", "/theory/computer-network/chapters/"),
    ("计算机组成原理", "/theory/computer-organization/chapters/"),
    ("操作系统", "/theory/operating-system/"),
    ("数据库原理", "/theory/database/"),
]

LABELS = {
    "theory": "基础原理", "theory/design-pattern": "设计模式", "theory/protocol": "通信协议",
    "theory/data-engineering": "数据工程", "theory/reading": "阅读材料",
    "theory/distributed-systems": "分布式系统", "theory/security": "安全",
    "theory/software-engineering": "软件工程", "theory/product": "产品",
}


def natural(text):
    return [int(part) if part.isdecimal() else part for part in re.split(r"(\d+)", text.casefold())]


def rank(meta):
    return meta["position"] if meta.get("position") is not None else inf


def label(page, overview=False):
    return ("草稿 · " if page.get("draft") else "") + ("总览" if overview else page["title"])


def sidebar_tree(pages, categories):
    files = defaultdict(list)
    children = defaultdict(set)
    for page in pages:
        directory = page["source"].removeprefix("docs/").rpartition("/")[0]
        files[directory].append(page)
        while directory:
            parent = directory.rpartition("/")[0]
            children[parent].add(directory)
            directory = parent

    def home(directory):
        return next((p for p in files[directory] if p["id"] == directory), None)

    def items(directory):
        category = categories.get(directory, {})
        index = (category.get("link") or {}).get("id") or (directory + "/index").lstrip("/")
        landing = next((p for p in files[directory] if p["source"] == f"docs/{index}.md"), home(directory))
        entries = []
        for page in files[directory]:
            first = page is landing
            item = {"slug": page["id"], "label": label(page, first and directory)}
            if first and directory:
                item["attrs"] = {"data-section": directory}
            entries.append((-1 if first else rank(page), natural(page["source"]), item))
        for path in sorted(children[directory]):
            meta = categories.get(path, {})
            title = meta.get("label") or LABELS.get(path) or (home(path) or {}).get("title")
            group = {"label": title or path.split("/")[-1], "items": items(path),
                     "collapsed": meta.get("collapsed", True)}
            entries.append((1 if path == "theory" else rank(meta), natural("docs/" + path), group))
        return [item for _, _, item in sorted(entries, key=lambda entry: entry[:2])]

    return items("")


def topic_order(page):
    directory = page["source"].removeprefix("docs/").rpartition("/")[0]
    first = page["source"].endswith("/index.md") or page["id"] == directory
    return -1 if first else rank(page), natural(page["title"])


def build_navigation(pages, categories):
    paths = {path: key for _, _, rules in SECTIONS for key, _, sources in rules for path in sources}
    groups = defaultdict(list)
    for page in pages:
        path = source_key(page["source"])
        while path and path not in paths:
            path = path.rpartition("/")[0]
        groups[paths.get(path)].append(page)

    sidebar = sidebar_tree(groups[None], categories)
    topics = []
    for topic, name, rules in SECTIONS:
        links = []
        items = [{"label": "总览", "link": "/overview/#" + topic, "attrs": {"data-section": topic}}]
        for key, title, _ in rules:
            if not groups[key]:
                continue
            articles = [{"id": p["id"], "label": label(p)} for p in sorted(groups[key], key=topic_order)]
            href = "/" + articles[0]["id"] + "/" if len(articles) == 1 else "/overview/#" + key
            links.append({"id": key, "label": title, "items": articles, "href": href})
            items.append({"label": title, "collapsed": True,
                          "items": [{"slug": p["id"], "label": p["label"]} for p in articles]})
        if links:
            topics.append({"id": topic, "label": name, "groups": links})
            sidebar.append({"label": name, "collapsed": True, "items": items})
    return {"sidebar": sidebar, "topics": topics}


def main_menu(topics):
    menu = []

    def add(name, **fields):
        menu.append({"name": name, "weight": len(menu) + 1, **fields})

    def dropdown(key, name, links):
        parent = "wiki-" + key
        add(name, identifier=parent, url=links[0][1])
        for title, href in links:
            add(title, parent=parent, url=href)

    add("总览", url="/overview/")
    dropdown("theory", "基础", COURSES)
    for topic in topics:
        links = [(topic["label"] + "总览", "/overview/#" + topic["id"])]
        links.extend((group["label"], group["href"]) for group in topic["groups"])
        dropdown(topic["id"], topic["label"], links)
    add("博客", url="https://jackylee3362.github.io/")
    add("标签", url="/tags/")
    add("搜索", params={"type": "search", "icon": "search"})
    add("GitHub", url="https://github.com/jackylee3362/cs-wiki", params={"icon": "github"})
    return menu
