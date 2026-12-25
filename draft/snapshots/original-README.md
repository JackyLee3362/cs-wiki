# 计算机知识库

[访问知识库网站](https://wiki.jackylee.top) · [GitHub 项目](https://github.com/jackylee3362/cs-wiki) · [项目架构](ARCHITECTURE.md) · [贡献指南](CONTRIBUTING.md)

在 `docs/` 和 `post/` 编写普通 Markdown，由 [Hugo](https://gohugo.io/) 和 [Hextra](https://imfing.github.io/hextra/) 生成静态网站。首页、侧栏、主题切换和搜索使用 Hextra 自带组件，公开站点只需静态文件服务器。

## 本地开发

安装 Hugo（CI 使用 0.170.0）、Python 3.9 或更新版、Git、Make、curl、tar 和 shasum。macOS 可用 `brew install hugo` 安装 Hugo。在仓库根目录运行以下命令。

```sh
make -C site setup
make -C site dev
```

首次运行或 [Python 依赖](site/requirements.txt) 变化后执行 `setup`。首次构建会下载并核对 Hextra 0.13.0、FlexSearch 和 KaTeX，开发预览和包含图表的构建还会下载 Mermaid。依赖保留在本地，构建无需 Node.js、npm 或 Go。

打开 [本地写作预览](http://127.0.0.1:1313/)，保存笔记后自动刷新。开发模式包含草稿，服务仅监听本机。生产构建和预览使用以下命令。

```sh
make -C site check
make -C site preview
```

`check` 依次执行单测、生产构建和产物验证。[生产预览](http://127.0.0.1:4678/) 使用 `site/dist/`，修改内容后需重新构建。端口已占用时使用 `make -C site preview PORT=4680`。

## 内容维护

知识条目写在 `docs/`，主题博客写在根目录 `post/`，按[贡献指南](CONTRIBUTING.md)填写元数据、链接和引用。构建会自动生成 `site/.wiki/` 或 `site/.wiki-dev/` 中的 Hugo 输入。只发布 `site/dist/`。

- 首页使用 Hextra 默认布局与卡片。点击「进入知识库」打开总览 `/overview/`，也可从六个主题进入。使用顶部搜索或 Ctrl/Cmd + K 查询中英文内容。
- `docs/theory/` 汇集基础课程和按主题归档的概念。顶部「基础」提供数据结构、计算机网络、计算机组成原理、操作系统和数据库原理入口。用 `_category_.json` 配置章节中文名和顺序。
- `docs/lang/` 按语言组织，`docs/solution/self-hosted/` 按应用整理 compose.yaml、启动、备份恢复、运维和踩坑记录，`docs/work/` 记录工作中遇到的问题。生产导航排除没有公开页面的分组。
- 站内引用写成 `[数据库原理](docs/theory/database/index.md)`。构建时按源文件解析为网页地址。目标缺失或在生产中指向草稿时保留链接文字。生产构建后在 `site/.wiki/links.json` 核查链接。
- 历史笔记嵌入已转为跳转链接。代码块、行内代码和模板示例里的双链保持原样。`local://` 图片依赖本机文件，迁移不会自动补齐。`cache/` 不参与站点构建。

### 收集与分流

[collection-note.local](../../Note.local/collection-note.local/README.md) 的 `src/` 暂存待处理内容。用户确认后按目标仓库的 `AGENTS.md` 承接。计算机通用知识归入本仓库，返回实际文件位置、网站页面与验证状态。所有分支验证成功后清理对应源项，失败时保留未完成状态。收集箱不新增永久对话摘要。

计算机随笔归入 `jackylee3362.github.io`，公共知识归入 `common-wiki`，日常随笔归入 `ob-note`。一个事件可以拆成知识和随笔，同一正文不复制。不再需要的内容经确认进入 archivebox（`archive-note.local`）。devops 历史内容逐步迁移。

## 部署

发布前核对站点地图和产物校验结果。发布任务会删除新制品中不存在的旧文件。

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
