---
title: Hugo 简易教程
description: 使用 Hugo 和 PaperMod 建立博客，创建文章、添加图片并生成静态文件。
date: 2024-04-03
update_date:
  - 2024-04-03
  - 2026-12-24
draft: false
author: JackyLee
tags: [Hugo, 博客, 静态网站]
---

想用 Markdown 写博客，并生成可以部署到静态服务器的文件，可以先用 Hugo 搭一个最小站点。下面以 PaperMod 主题为例，从空目录创建站点，发布一篇文章并验证构建产物。

Hugo 是静态网站生成器，PaperMod 是可选主题。框架之间的取舍可以参考[个人博客框架选择](post/2026/2026-08-19-personal-blog-frameworks.md)。

## 安装 Hugo 和 Git

先安装 [Hugo](https://gohugo.io/installation/) 和 [Git](https://git-scm.com/install/)，再检查版本。

```sh
hugo version
git --version
```

macOS 使用 Homebrew 时可以运行 `brew install hugo`，Windows 使用 Scoop 时可以运行 `scoop install hugo`。本教程的命令按 Bash、Zsh 或 Git Bash 编写，使用其他终端时请对应调整。

## 创建站点并添加主题

选择一个新的工作目录，运行以下命令。

```sh
hugo new site my-blog
cd my-blog
git init
git submodule add --depth 1 https://github.com/adityatelange/hugo-PaperMod.git themes/PaperMod
```

Hugo 会创建 `content`、`layouts`、`static` 等目录以及默认配置文件 `hugo.toml`。编辑该文件，设置站点地址、语言、标题和主题。

```toml
baseURL = 'https://example.org/'
locale = 'zh-CN'
defaultContentLanguage = 'zh-cn'
title = '我的博客'
theme = 'PaperMod'
```

`example.org` 只是示例。正式部署前，将 `baseURL` 改为自己的实际网址，并确认子路径和末尾斜杠符合部署位置。主题安装方式见 [PaperMod 安装说明](https://github.com/adityatelange/hugo-PaperMod/wiki/Installation)。

## 创建第一篇文章

在站点根目录执行。

```sh
hugo new content posts/first-post.md
```

编辑生成的 `content/posts/first-post.md`，在元数据结束标记之后写入正文。

```markdown
## 第一篇文章

这是我的 Hugo 博客。
```

默认模板通常会生成 `draft = true`，具体格式以 `archetypes/default.md` 为准。草稿不会出现在默认的正式构建中；需要发布时，将元数据中的 `draft` 改为 `false`，或删除该字段。

本地查看草稿。

```sh
hugo server --buildDrafts
```

打开终端显示的本地地址。确认标题和正文都能看到后，按 `Ctrl+C` 停止。想自定义新文章模板，可以编辑 `archetypes/default.md`；指定其他模板时使用 `hugo new content --kind 模板名 posts/文件名.md`。模板匹配细节见 [Hugo archetypes 文档](https://gohugo.io/content-management/archetypes/)。

## 在文章中放图片

需要把文章和图片放在一起时，可以使用叶子页面包。

```text
content/posts/travel/
├── index.md
└── photo.jpg
```

在 `index.md` 中使用相对路径。

```markdown
![旅行照片](photo.jpg)
```

将自己的图片放到同一目录，然后使用 `hugo server --buildDrafts` 查看。不要同时在同一位置保留 `travel.md` 和 `travel/index.md`，以免产生重叠路径。页面包规则见 [Hugo 页面包文档](https://gohugo.io/content-management/page-bundles/)。

## 标签和分类

标签和分类都是 Hugo 的分类法。站点没有显式覆盖配置时，Hugo 提供 `tags` 和 `categories`。例如，在文章的 YAML 元数据中写入。

```yaml
tags: [Hugo, 博客]
categories: [教程]
```

如果文章使用 TOML 元数据，则改用对应 TOML 写法。是否展示标签和分类、入口位于哪里，由主题模板和配置决定。需要自定义分类法时，参见 [Hugo 分类法文档](https://gohugo.io/content-management/taxonomies/)。

## 构建和发布

确认需要公开的文章不再是草稿，并把 `baseURL` 设置为实际发布地址，然后在站点根目录运行。

```sh
hugo
```

默认情况下，生成的静态站点位于 `public/`。检查其中的 HTML、文章和图片，再将生成目录交给自己的静态托管服务。`hugo server` 是本地预览服务，并不会自动发布站点。

主题通过 Git 子模块引入。换一台电脑克隆站点后，运行 `git submodule update --init --recursive` 获取主题；托管平台构建时也要配置检出子模块。定期更新主题时，先检查其要求和站点效果，再提交更新后的子模块引用。

## 参考资料

- [Hugo 快速开始](https://gohugo.io/getting-started/quick-start/)
- [PaperMod 安装与配置](https://github.com/adityatelange/hugo-PaperMod/wiki/Installation)
- [Hugo 插入图片参考](https://www.yuweihung.com/posts/2021/hugo-blog-picture/) #todo
- [Hugo 分类法资料](https://www.andbible.com/post/hugo-content-management-taxonomies/#default-taxonomies) #todo
- [LoveIt 主题](https://hugoloveit.com/zh-cn/) #todo
- [Cassius's Blog](https://www.yuweihung.com/) #todo
