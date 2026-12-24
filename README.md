# 计算机知识库

[访问知识库网站](https://wiki.jackylee.top) · [GitHub 项目](https://github.com/jackylee3362/cs-wiki) · [项目架构](ARCHITECTURE.md) · [贡献指南](CONTRIBUTING.md)

在 `docs/` 编写 Markdown，由 [Astro](https://astro.build/) 和 [Starlight](https://starlight.astro.build/) 生成中文静态网站，使用 [Pagefind](https://pagefind.app/) 提供站内搜索。

## 本地开发

日常写作只需编辑 `docs/`。本地开发和构建使用 Node.js 24，依赖由 `site/package-lock.json` 锁定。首次运行或锁文件变化时执行 `npm ci`。

```sh
cd site
npm ci
npm run dev
```

浏览器打开终端提示的本机地址。开发模式包含草稿，请勿将开发服务暴露到公网。搜索需要生产索引，停止开发服务后，在 `site/` 中运行以下命令。

```sh
npm test
npm run build
npm run verify
npm run preview
```

本地修改正文后页面会自动刷新，新增、改名、改分类或草稿状态时会重启开发服务。生产预览使用 `site/dist/`，请用首页、文档总览、中文路径及搜索结果检查发布效果。修改内容后重新构建再验证。

## 内容维护

只在 `docs/` 写正文，无需 MDX。修改和新增条目按[贡献指南](CONTRIBUTING.md)填写元数据、链接和引用。`site/src/content/docs/`、`site/.wiki/` 由工具自动生成，手动改动会在重新生成时丢失。只发布 `site/dist/`，不要将生成的 Markdown、内部清单和报告同步到网站。

- 首页使用 Starlight 内置的 `splash` 布局和 `hero` 标题区。点击「进入知识库」打开总览 `/overview/`，也可以直接选择分类。使用顶部搜索或 Ctrl/Cmd + K 查询中英文内容。
- `docs/theory/` 汇集基础课程和按主题归档的概念。顶部「基础」提供数据结构、计算机网络、计算机组成原理、操作系统和数据库原理入口。用 `_category_.json` 配置章节中文名和顺序。
- `docs/lang/` 按语言组织，`docs/solution/self-hosted/` 按应用整理 compose.yaml、启动、备份恢复、运维和踩坑记录，`docs/work/` 记录工作中遇到的问题。生产导航排除没有公开页面的分组。
- 站内引用写成 `[数据库原理](docs/theory/database/index.md)`。构建时按源文件解析为网页地址。目标缺失或在生产中指向草稿时保留链接文字。`link-migration-report.json` 记录历史迁移中待核对的目标和候选文件。
- 历史笔记嵌入已转为跳转链接。代码块、行内代码和模板示例里的双链保持原样。`local://` 图片依赖本机文件，迁移不会自动补齐。`cache/` 不参与站点构建。

### 收集与分流

[collection-note.local](../../Note.local/collection-note.local/README.md) 的 `src/` 暂存待处理内容。用户确认后按目标仓库的 `AGENTS.md` 承接。计算机通用知识归入本仓库，返回实际文件位置、网站页面与验证状态。所有分支验证成功后清理对应源项，失败时保留未完成状态。收集箱不新增永久对话摘要。

计算机随笔归入 `jackylee3362.github.io`，公共知识归入 `common-wiki`，日常随笔归入 `ob-note`。一个事件可以拆成知识和随笔，同一正文不复制。不再需要的内容经确认进入 archivebox（`archive-note.local`）。devops 历史内容逐步迁移。

## 部署

首次切换前核对[线上与新站的网址差异](projects/astro-starlight/URL-DIFF.md)。发布任务会删除新制品中不存在的旧文件。

[GitHub Actions](.github/workflows/wiki.yml) 在面向 main 的 PR 中测试、构建、验证并保存制品，不访问 VPS。推送到 main 或在 main 手动触发工作流时，发布任务下载本次验证通过的 `wiki-build` 制品并核对 SHA-256。制品保留 7 天。

沿用仓库 Secrets `ALIYUN_VPS_HOST`、`ALIYUN_VPS_USER` 和 `ALIYUN_VPS_SSH_KEY`。建议将独立核实的服务器公钥记录存为 `ALIYUN_VPS_KNOWN_HOSTS`，格式与 OpenSSH 的 known_hosts 一致。未配置时，临时运行器会接受首次连接提供的主机密钥。

VPS 需要 Bash、tar、sha256sum 和 rsync。部署用户应能写入自己的主目录和 `/opt/caddy/site/wiki/`。发布前检查现站首页、制品校验值、新首页、总览和搜索索引。保留现有 Caddy 目录及挂载，先完整备份到站点根目录外的 `~/.local/state/cs-wiki/previous/`，再同步新文件并清除失效页面。同步期间可能短暂混用两个版本，rsync 报错时工作流尝试恢复上一版。每次发布只保留最近一次备份。

### 回滚

先暂停自动发布并确认没有运行中的同步任务。在 VPS 上以部署用户检查上一次备份，先预演并核对变动清单。

```sh
backup="$HOME/.local/state/cs-wiki/previous/"
live=/opt/caddy/site/wiki/
test -s "${backup}index.html" && rsync -acni --delete-after "$backup" "$live"
```

确认清单后，在同一终端恢复整个站点，避免只恢复 HTML 而留下不匹配的脚本或搜索索引。

```sh
test -s "${backup}index.html" && rsync -ac --delay-updates --delete-after "$backup" "$live"
```

恢复后验证首页、总览、中文文档和搜索。修正或撤销有问题的版本，再恢复自动发布。保存源码或本地构建均不会直接更新线上网站。
