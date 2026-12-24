# 上线前网址差异

2026-12-22 对照[线上站点地图](https://wiki.jackylee.top/sitemap.xml)和本地生产构建的 `site/dist/sitemap-0.xml`。线上 727 个地址，新站 666 个，交集 635 个，另外生成独立的 `404.html`。站点地图表示列出的网址，未向全部页面发请求。

**直接发布将移除旧站地图中的 92 个地址，并新增 31 个地址。** 这批差异来自当前内容快照与线上版本的差异。原工作区的 570 个可发布正文地址在新站均保留，3 组重名页面拆分后共 573 篇。沿用仓库的分类调整约定，未为缺失文件创建重定向。切换前核对下方清单及现网备份。

## 同名目录与正文

逐页读取以下 3 个线上地址，按实际内容保留原页面，核对了 26 个现有二至六级标题锚点。

| 线上原地址 | 继续展示 | 拆分出的新地址 |
|---|---|---|
| `/theory/computer-network/` | 专题正文 | `/theory/computer-network/chapters/` |
| `/theory/computer-organization/` | 专题正文 | `/theory/computer-organization/chapters/` |
| `/theory/operating-system/` | 章节目录 | `/theory/operating-system/operating-system/` |

## 线上有同名末段的新地址候选（20 项）

按路径最后一段匹配，仅供核对。未据此判定内容相同。

| 原地址 | 候选地址 |
|---|---|
| `/app/virtualization/compare-virtual-machine/` | `/system/compare-virtual-machine/` |
| `/app/windows/windows-awesome/` | `/system/windows/windows-awesome/` |
| `/app/windows/windows-bios/` | `/system/windows/windows-bios/` |
| `/app/windows/windows-context-menu/` | `/system/windows/windows-context-menu/` |
| `/app/windows/windows-env-var/` | `/system/windows/windows-env-var/` |
| `/app/windows/windows-explorer/` | `/system/windows/windows-explorer/` |
| `/app/windows/windows-network-share/` | `/system/windows/windows-network-share/` |
| `/app/windows/windows-optimization/` | `/system/windows/windows-optimization/` |
| `/app/windows/windows-registry/` | `/system/windows/windows-registry/` |
| `/app/windows/windows-sandbox/` | `/system/windows/windows-sandbox/` |
| `/app/windows/windows-system-folders/` | `/system/windows/windows-system-folders/` |
| `/compare/software/collection/` | `/software/collection/` |
| `/compare/software/moc-ai/` | `/software/moc-ai/` |
| `/compare/software/moc-api-收集/` | `/software/moc-api-收集/` |
| `/compare/software/moc-data-analystic-数据分析/` | `/software/moc-data-analystic-数据分析/` |
| `/compare/software/moc-erp/` | `/software/moc-erp/` |
| `/compare/software/moc-font-字体/` | `/software/moc-font-字体/` |
| `/compare/software/moc-tool-cmd/` | `/software/moc-tool-cmd/` |
| `/compare/software/moc-tool/` | `/software/moc-tool/` |
| `/issue/macos-listening-ports/` | `/system/macos/macos-listening-ports/` |

## 当前为草稿的旧地址（2 项）

- `/lang/html/`
- `/lang/rust/`

## 未匹配到公开正文的旧地址（46 项）

- `/app/ai/compare-ai-model/`
- `/app/android/maa-meow/`
- `/app/browser/compare-browser-plugin-vim/`
- `/app/media/视频剪辑-剪映/`
- `/app/obsidian/`
- `/app/obsidian/obsidian-buttons-maker/`
- `/app/obsidian/obsidian-dataview/`
- `/app/obsidian/obsidian-local-rest-api/`
- `/app/obsidian/obsidian-remote-save/`
- `/app/obsidian/obsidian-templater/`
- `/app/obsidian/obsidian-web-clipper/`
- `/app/simulator/comsol/`
- `/app/simulator/matlab/`
- `/app/virtualization/casaos/`
- `/articles/`
- `/collection/dash/`
- `/compare/`
- `/compare/software/moc-desk-桌面美化/`
- `/compare/software/moc-rss/`
- `/compare/software/moc-split-分屏/`
- `/issue/`
- `/model/`
- `/model/bert/`
- `/model/claude/`
- `/model/clip/`
- `/model/dall-e/`
- `/model/deepseek-r1/`
- `/model/deepseek/`
- `/model/gemini/`
- `/model/github-copilot/`
- `/model/gpt-1/`
- `/model/gpt-3/`
- `/model/gpt-4/`
- `/model/gpt-4o/`
- `/model/grok/`
- `/model/llama/`
- `/model/midjourney/`
- `/model/mistral/`
- `/model/o1/`
- `/model/qwen/`
- `/model/sora/`
- `/model/stable-diffusion/`
- `/model/transformer/`
- `/skill/`
- `/work/moc-color-颜色/`
- `/work/mysql/`

## 不再生成的旧标签（24 项）

- `/tags/ai模型/`
- `/tags/anthropic/`
- `/tags/deep-seek/`
- `/tags/git-hub/`
- `/tags/google/`
- `/tags/llm/`
- `/tags/meta/`
- `/tags/mistral-ai/`
- `/tags/moc/`
- `/tags/nlp/`
- `/tags/obsidian/`
- `/tags/open-ai/`
- `/tags/stability-ai/`
- `/tags/x-ai/`
- `/tags/代码/`
- `/tags/图像生成/`
- `/tags/多模态/`
- `/tags/开源/`
- `/tags/推理/`
- `/tags/架构/`
- `/tags/视觉/`
- `/tags/视频生成/`
- `/tags/闭源/`
- `/tags/阿里/`

## 其余新增地址（11 项）

- `/app/browser/surfingkeys/`
- `/app/files/count-repository-document-types/`
- `/app/files/czkawka/`
- `/app/terminal/find/`
- `/tags/my-sql/`
- `/theory/computer-network/chapters/`
- `/theory/computer-organization/chapters/`
- `/theory/database/`
- `/theory/database/mysql-filesort/`
- `/theory/database/mysql-innodb/`
- `/theory/operating-system/operating-system/`
