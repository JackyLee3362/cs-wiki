---
title: 个人博客框架选择
date: 2026-08-19
update_date:
  - 2026-08-19
  - 2026-08-31
  - 2026-09-03
  - 2026-10-04
  - 2026-10-09
  - 2026-12-24
draft: false
author: JackyLee
tags: [博客, 建站, 技术选型]
---

搭建个人博客之前，首先要考虑自己希望以什么样的方式写作，以及愿意花多少时间维护博客。

对于一个以记录技术知识、分享个人经验为主的博客，我比较关注以下几点。

- **内容管理**：支持标准 Markdown，方便本地编辑和迁移。
- **部署成本**：尽可能减少服务器资源消耗。
- **维护成本**：减少运行环境和第三方依赖。
- **主题生态**：有现成的主题可以使用，避免花费太多精力调整样式。
- **数据管理**：能够通过 Git 管理文章，方便备份和版本回溯。

## 静态博客与动态博客

个人博客大致可以分为静态博客和动态博客两类。

| 对比项   | 静态博客             | 动态博客               |
| -------- | -------------------- | ---------------------- |
| 代表工具 | Hugo、Astro、Hexo    | WordPress、Halo        |
| 内容存储 | Markdown 等文件      | 通常使用数据库         |
| 写作方式 | 本地编辑器           | Web 管理后台           |
| 页面生成 | 构建时生成           | 通常在访问时生成       |
| 部署方式 | 静态文件服务器       | 应用服务及数据存储     |
| 数据备份 | 备份源码和附件       | 备份数据库、附件及配置 |
| 扩展功能 | 主题、组件、外部服务 | 主题、插件             |

如果平时习惯使用 Markdown 和 Git，静态博客是一个不错的选择。生成的静态文件可以直接部署到 GitHub Pages、Cloudflare Pages 或自己的 Nginx 服务器。

如果希望随时通过浏览器写文章、上传图片、管理评论，则可以考虑动态博客。

## 常见博客框架

### Hugo

[官网](https://gohugo.io/) · [GitHub](https://github.com/gohugoio/hugo) · [主题市场](https://themes.gohugo.io/)

Hugo 是一个使用 Go 编写的静态网站生成器，也是我目前比较喜欢的博客框架。

Hugo 的特点是构建速度快，核心程序可以通过单个二进制文件运行。对于普通博客，安装 Hugo 并选择一个合适的主题，就可以开始写作。

**优点**

- 构建速度快。
- 核心程序依赖少。
- 主题生态丰富。
- 适合长期维护大量 Markdown 文章。

**缺点**

- 深度定制需要学习 Go Template。
- 部分主题仍然需要额外的构建工具。

值得关注的主题和建站工具

- [Hextra](https://github.com/imfing/hextra) 适合个人知识库、技术文档和博客。
- [PaperMod](https://github.com/adityatelange/hugo-PaperMod) 是简洁的个人博客主题。
- [HugoBlox](https://github.com/HugoBlox/kit) 适合个人主页、学术网站和作品集。

### Astro

[官网](https://astro.build/) · [GitHub](https://github.com/withastro/astro) · [主题市场](https://astro.build/themes/)

Astro 是一个面向内容型网站的现代 Web 框架，适合搭建个人博客、作品集和文档网站。

它采用 Islands Architecture，可以将页面的大部分内容生成为静态 HTML，仅为需要交互的组件加载对应的 JavaScript。详见[官方架构介绍](https://docs.astro.build/en/concepts/islands/)。

**优点**

- 默认减少客户端 JavaScript。
- 支持 React、Vue 等前端框架。
- 页面和组件的定制能力强。
- 适合内容与交互并存的网站。

**缺点**

- 需要维护 Node.js 环境和项目依赖。
- 自定义页面通常需要一定的前端开发经验。

值得关注的主题

- [AstroPaper](https://github.com/satnaing/astro-paper) · [在线演示](https://astro-paper.pages.dev/)
- [Sumi](https://sumi.p4ni.com/) 是水墨风格的博客主题。
- [Starlight](https://starlight.astro.build/) 适合技术文档和知识库。

### Hexo

[官网](https://hexo.io/zh-cn/) · [GitHub](https://github.com/hexojs/hexo) · [主题市场](https://hexo.io/themes/)

Hexo 是一个基于 Node.js 的静态博客框架，国内有比较丰富的中文教程和主题资源。

Hexo 自身围绕博客场景设计，文章、分类、标签和归档等功能比较完善。

**优点**

- 中文资料丰富，上手简单。
- 博客主题和插件较多。
- 适合传统个人博客。

**缺点**

- 需要维护 Node.js 和 npm 依赖。
- 使用较多插件时，需要关注版本兼容性。

### Marmite

[GitHub](https://github.com/rochacbruno/marmite)

Marmite 是一个使用 Rust 编写的轻量级静态网站生成器。

它的使用方式非常简单，将一个存放 Markdown 文件的目录作为输入，即可生成静态网站。

对于已经拥有大量 Markdown 笔记，希望快速将其发布到网上，又不想维护复杂项目结构的用户，Marmite 值得尝试。

相比 Hugo 和 Hexo，可供选择的主题和社区资料相对有限。

### Halo

[官网](https://www.halo.run/) · [GitHub](https://github.com/halo-dev/halo)

Halo 是一个开源的建站系统，提供可视化管理后台、文章管理、附件管理、主题和插件等功能。

支持通过浏览器直接编写文章，也可以通过插件扩展编辑器。具体功能可以参考[官方文档](https://docs.halo.run/guide/use/posts)。

对于希望自部署博客、使用中文管理后台，又不想自己开发前端页面的用户，Halo 是一个不错的选择。

需要考虑应用服务的运行、升级及数据备份成本。

### WordPress

[官网](https://wordpress.org/) · [主题市场](https://wordpress.org/themes/) · [插件市场](https://wordpress.org/plugins/)

WordPress 是一个成熟的开源内容管理系统，拥有丰富的主题和插件生态。

除了个人博客，还可以用于搭建企业网站、社区和在线商城。

其优势在于功能丰富，大量需求都可以通过现成的插件实现。自部署时需要维护 PHP 环境、数据库、主题及插件，具体要求见[官方运行环境说明](https://wordpress.org/about/requirements/)。

## 框架对比

| 框架      | 技术栈  | 类型       | 维护成本 | 适用场景           |
| --------- | ------- | ---------- | -------- | ------------------ |
| Hugo      | Go      | 静态       | 低       | 技术博客、知识库   |
| Astro     | JS / TS | 静态或动态 | 中       | 个性化博客、作品集 |
| Hexo      | Node.js | 静态       | 较低     | 传统个人博客       |
| Marmite   | Rust    | 静态       | 低       | 极简博客、笔记发布 |
| Halo      | Java    | 动态       | 较高     | 自部署中文博客     |
| WordPress | PHP     | 动态       | 较高     | 功能丰富的内容网站 |

维护成本是基于个人自部署场景的主观评价，具体取决于使用的主题、插件和部署方式。

## 如何选择

- **希望简单、稳定、长期维护**，选择 Hugo。
- **喜欢折腾前端，有较多页面定制需求**，选择 Astro。
- **希望快速搭建一个传统博客**，选择 Hexo。
- **只想把 Markdown 文件发布到网上**，选择 Marmite。
- **希望通过中文管理后台写文章**，选择 Halo。
- **需要丰富的插件和内容管理功能**，选择 WordPress。

## 为什么我最终选择 Hugo

在搭建个人知识库的过程中，我先后尝试过 Docusaurus、Astro + Starlight，最后迁移到了 Hugo + Hextra。

这个过程中，我逐渐意识到，框架的轻量程度可以从三个方面考虑。

| 维度     | 关注点                                |
| -------- | ------------------------------------- |
| 开发环境 | 需要安装多少工具和依赖                |
| 构建过程 | 构建速度、资源消耗、依赖管理          |
| 访问体验 | 页面体积、JavaScript 加载量、响应速度 |

Astro 在减少客户端 JavaScript 方面做得很好，但本地开发和构建仍然需要维护 Node.js 及相关依赖。

对于我的个人知识库，大部分内容都是普通 Markdown，主要需求是文章分类、全文搜索、代码高亮、数学公式和明暗主题切换。

这些功能 Hugo + Hextra 已经能够很好地满足。

目前这套知识库仍然保留了少量 Python 脚本，用于处理已有文档的分类、链接和构建校验。站点构建已经不再依赖 Node.js 和 npm，线上也只需要部署静态文件。

我更希望把时间花在写文章和整理知识上。

## 参考资料

- [Hugo Documentation](https://gohugo.io/documentation/)
- [Astro Documentation](https://docs.astro.build/)
- [Hexo Documentation](https://hexo.io/zh-cn/docs/)
- [Astro 相关资源整理](https://github.com/one-aalam/moc-astro)
- [Hextra Documentation](https://imfing.github.io/hextra/)

<!-- #todo 原选型草稿中的其他资料，留待相应主题整理
- [Outstatic](https://github.com/avitorio/outstatic)
- [HedgeDoc](https://github.com/hedgedoc/hedgedoc)
- [TiddlyWiki](https://github.com/TiddlyWiki/TiddlyWiki5)
- [Kiln](https://github.com/Kiln-AI/Kiln)
-->
