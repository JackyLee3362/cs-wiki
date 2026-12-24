---
title: cs-wiki 从 Docusaurus 迁移到 Astro + Starlight
type: 技术方案
status: 已完成本地迁移，未上线
source: cs-wiki 5df2d65 及 2026-12-22 本地未提交调整
date: 2026-12-22
---

# 1. 方案概览

**cs-wiki · Docusaurus → Astro + Starlight**　｜　原设计与试构建记录。实施结果和现网核对见[上线前网址差异](URL-DIFF.md)。下文为设计时快照，路由以现网核对结果为准。

**保留 `docs/` 作为唯一写作目录，替换网站生成和搜索。** 日常继续用普通 Markdown、YAML 元数据和 Git。由构建步骤把已选中的文档交给 Starlight，生成静态文件，沿用 GitHub Actions、Caddy 和现有域名。文章无需写 MDX、组件或主题指令。

**切换条件**是所有公开正文有独立地址，草稿不会出现在产物中，旧网址经过核对，中文搜索可用，并能恢复最近一次成功部署。先在分支做预览，验收通过后再切换唯一的发布任务。本轮不整理知识分类、不重写正文、不搬迁服务器。

**轻量化的范围**包括移除 Docusaurus、站点专用 React 主题和旧搜索插件，保留 Node.js 构建环境。正文页不加载首页动画。实际收益用同机冷构建、编辑到预览的延迟、文章页首次加载的 JS 传输量和搜索首次请求衡量。对同一批内容各测三次取中位数，依赖安装时间单列。没有可比旧构建时只报告绝对值。

**试构建结论。** 从 573 篇非草稿正文生成了 573 个不同的文档页。旧站的 570 个不同正文地址全部覆盖。剩余风险集中在生产网址核对、页面排版和切换发布。详见下方试验记录。

# 2. 资产定义与逻辑映射

## 2.1 字段逻辑映射表

| 现有输入 | 目标行为 |
|---|---|
| `docs/**/*.md` | 只读扫描。保留中文、数字前缀和文件名里的点。站点生成目录与源文件分离，编辑链接始终指向原文件。 |
| `title` | 优先用非空标题。7 篇缺字段，取首个一级标题，只在生成副本里去掉与页面标题重复的开头 H1。两者均缺时报错。 |
| `draft` | 沿用布尔值，缺省公开。字符串、空值等异常值阻止发布。生产在写入临时目录前排除草稿，开发保留并标识。 |
| `description`、`tags` | 剔除空字段和空标签，延续[现有解析规则](https://github.com/jackylee3362/cs-wiki/blob/5df2d65f33522c379aaab2389f4a2baa9c8d365f/plugins/parse-front-matter.mjs)。218 篇的描述值为空，避免直接交给字符串校验。标签只从公开页汇总。 |
| `date`、`update_date`、`alias` | 源文件原样保留。单值或数组中的有效日期取最近值作为更新时间，异常记录警告。普通别名不自动生成网址。 |
| `slug`、`index.md` | 明确指定的路径优先，再应用已审核的例外，最后用文件路径推导。去掉开头的 `docs/`、结尾的 `.md` 和末段 `/index`。内部 ID 不带首尾斜杠，公开地址统一加斜杠。 |
| 68 个 `_category_.json`、21 处 `sidebar_position` | 读取现有标签、排序、折叠状态和分类入口。按目录生成分组，数字权重升序，缺省按稳定文件名顺序。分组内的目录页只列一次。 |
| `editUrl` | 按原始路径生成 GitHub 编辑地址，逐段编码。不要指向临时副本。 |

## 2.4 数据源

[迁移基线](.ai/baseline.json)记录了本地快照、5 条路径例外、3 组冲突、7 个标题回填和 94 个非正文地址。它是复核依据，运行时从当前内容重建清单。快照包含未提交的数据库目录调整，不能当作生产清单。

| 证据 | 结果及用途 |
|---|---|
| [架构](../../ARCHITECTURE.md)、[贡献指南](../../CONTRIBUTING.md)、实际目录 | 931 篇 Markdown，573 篇可公开、358 篇草稿。以文件为准，纳入现有的 `software/` 和 `system/`。 |
| [站点配置](https://github.com/jackylee3362/cs-wiki/blob/5df2d65f33522c379aaab2389f4a2baa9c8d365f/docusaurus.config.js)、[导航](https://github.com/jackylee3362/cs-wiki/blob/5df2d65f33522c379aaab2389f4a2baa9c8d365f/sidebars.js)、旧构建元数据 | 573 条文档记录对应 570 个不同网址。加上首页、404、搜索、标签总览和 90 个标签页，旧构建计划共 664 个不同路径。 |
| [链接插件](https://github.com/jackylee3362/cs-wiki/blob/5df2d65f33522c379aaab2389f4a2baa9c8d365f/plugins/remark-project-links.mjs)、[测试](https://github.com/jackylee3362/cs-wiki/blob/5df2d65f33522c379aaab2389f4a2baa9c8d365f/tests/project-links.test.mjs) | 用 Markdown 语法树统计正文链接和引用定义。公开来源有 797 处 `docs/` 目标，草稿来源有 209 处。42 处公开来源带片段，已包含在 797 处中。 |
| [部署流程](https://github.com/jackylee3362/cs-wiki/blob/5df2d65f33522c379aaab2389f4a2baa9c8d365f/.github/workflows/docusaurus.yml) | PR 只构建，main 推送或 main 手动触发可发布。当前同步带删除选项，构建产物保留 7 天。 |

在隔离目录使用锁文件安装依赖，以 Node 24.24.0 运行现有测试，3 项通过。Docusaurus 3.10.2 构建失败，首个渲染错误是 `rustSidebar` 没有可链接页面。另有 3 组重复路由警告。上述路径来自静态渲染前的元数据和构建日志，尚未核对线上实际返回内容。不要用本次失败产物做回滚包。

**隔离试验记录（2026-12-22）**

用 Node 24.24.0、Astro 7.5.3、Starlight 0.43.4、@astrojs/markdown-remark 7.4.0 和 Pagefind 1.6.0 进行了一次本地试构建。临时项目使用 npm 的 `--legacy-peer-deps` 安装以跳过对等依赖解析，正式实施应先验证常规安装与干净的 `npm ci`，再锁定版本。未改仓库依赖。试验用旧元数据筛选可公开文件并生成最小字段，临时接入路径转换、公式、中文和理论分组，未实现正式生成器。

| 实测项目 | 结果 |
|---|---|
| 构建 | Astro 报告 4.66 秒，含 573 篇正文和 1 个 404 页面。该值不含依赖安装、预处理、独立首页、标签页和完整导航，不能用于比较新旧站性能。 |
| 跳转 | 按源页核对，621 个公开目标引用均能在 HTML 中找到预期 href，41 个指向公开页的片段均有目标 ID。其余 1 个带片段的链接指向草稿。 |
| 检索 | 573 页进入 `zh-cn` 索引。直接调用本地 Pagefind 搜索模块，“计算机网络”“数据库原理”“MySQL”“B+ 树”“git”分别返回 7、1、20、12、105 条结果，每组前五条内均有相关页。未验证浏览器交互。 |
| 需要处理的渲染差异 | 59 页出现多个 H1。生成时保留不同标题文字，按层级调整正文标题并复查锚点。3 处 `conf` 或 `sshconfig` 代码块降级为纯文本，需明确高亮映射。KaTeX 有 118 条中文字符警告，需要检查公式与字体。Java 阅读材料中的 XML 示例被解析成 `context:` 链接，应用行内代码包裹该示例。 |

未试验开发热更新、草稿转换后的缓存清除、线上 HTTP 行为、完整菜单、主题视觉、图片可用性、独立搜索页、标签页和部署回滚。正式验收须使用项目自身生成器，不能依赖旧框架的缓存。

# 3. 模型设计详情

**内容与发布目录。** 建议单独设置 `site/` 作为 Astro 项目根目录。首轮并行验证期间独立维护其 npm 锁文件，切换后只留一套有效依赖。这样不会把旧站的 `src/pages/index.jsx` 当作 Astro 路由，也不用移动 931 篇笔记。

```text
docs/                         唯一可编辑的 Markdown
site/
  astro.config.mjs            站点、搜索、导航、Markdown 处理
  tools/                      扫描、生成、验收
  src/content.config.ts       docsLoader 与 docsSchema
  src/content/docs/           自动生成、忽略提交，每次生产构建清空
  src/pages/                  首页、标签页、独立搜索入口
  dist/                       静态发布产物
```

Starlight 的[默认内容加载器](https://unpkg.com/@astrojs/starlight@0.43.4/dist/loaders.js)以 `src/content/docs/` 为根。选择可删除的生成副本，避免更改仓库写作约定。代价是要维护文件监听和路径映射。仅正文变更时重写对应文件，新增、删除、改名、草稿状态或路径变化时重建清单和受影响的引用，必要时重启开发服务器。生成任务只清理自己创建且含标记的目录。

**网址分配。** 站点根为 `https://wiki.jackylee.top/`，简体中文使用根语言，不新增 `/docs/` 或语言前缀。生成清单以仓库相对路径为键，保存可见性、标题、唯一 ID、最终 URL 和导航位置。通过 `docsLoader({ generateId })` 读取生成的 ID。检查规范化后的重复路径、保留路由和越界路径，冲突直接阻止构建。

| 源文件，省略 `docs/` | 目标地址 | 决策 |
|---|---|---|
| `index.md` | `/overview/` | `/` 继续作为独立首页 |
| `app/git/git.md`、`app/container/docker/docker.md` | `/app/git/`、`/app/container/docker/` | 保留旧站目录同名正文的短网址 |
| `theory/artificial-intelligence/artificial-intelligence.md`、`theory/information-theory/information-theory.md` | `/theory/artificial-intelligence/`、`/theory/information-theory/` | 与上面两条一样列入例外，不推广为自动折叠规则 |
| `theory/computer-network/index.md` 和 `computer-network.md` | `/theory/computer-network/` 和 `/theory/computer-network/computer-network/` | 目录保留入口，正文获得独立地址 |
| `theory/computer-organization/index.md` 和 `computer-organization.md` | `/theory/computer-organization/` 和 `/theory/computer-organization/computer-organization/` | 同一规则 |
| `theory/operating-system/index.md` 和 `operating-system.md` | `/theory/operating-system/` 和 `/theory/operating-system/operating-system/` | 同一规则 |

三组分拆均在目录页提供同名正文的明确入口。切换前核对线上旧页面的标题和锚点。若旧地址实际展示的是正文，优先保留现网内容的位置，调整另一页的地址，再重跑映射测试。遵守仓库不新增历史兼容入口的约定，不把所有未知路径重定向到首页。

**链接解析。** 在 [Astro 的 unified 处理器](https://docs.astro.build/en/guides/markdown-content/#when-to-use-unified)中接入 remark 和 rehype。复用现有插件的目标判定和测试意图，输出改为最终网页 URL，避免浏览器请求 `.md`。仅处理链接节点、引用定义和对应引用，保留代码示例、外链、查询参数和片段。路径解码一次，禁止跳出文档根目录。

| 公开来源的目标 | 当前数量 | 处理 |
|---|---:|---|
| 可公开条目 | 621 | 按源文件查清单。构建后核对目标文件和片段，避免把同名文件指向目录。 |
| 草稿 | 80 | 开发可点击，生产只保留原有链接文字。禁止在公开报告、搜索或导航中附带草稿路径。 |
| 文件不存在 | 96 | 保留原文字，内部报告按来源和目标逐条登记。拦截新增缺失项，不能用总数抵消不同的错误。 |

另有 [总览](../../docs/index.md) 的 `lang/index`，相对源文件解析后补全扩展名，映射到 `/lang/`。标题片段先与目标 HTML 的实际 ID 匹配，无法命中时用标题文本唯一匹配。重名、歧义或不存在的标题列入报告。旧锚点有外部引用时可在同页保留不重复的 ID。图片单独检查，只复制已公开正文实际引用的本地资源，不将整个仓库作为静态目录。

**界面与搜索。** 首页保留[现有入口](https://github.com/jackylee3362/cs-wiki/blob/5df2d65f33522c379aaab2389f4a2baa9c8d365f/src/pages/index.jsx)和处理器动画，将 [Canvas 绘制逻辑](https://github.com/jackylee3362/cs-wiki/blob/5df2d65f33522c379aaab2389f4a2baa9c8d365f/src/components/FunctionBanner/index.jsx)移到首页独立脚本，支持后台暂停和减少动态效果。顶部保留基础、语言、应用、解决方案、工作、搜索和 GitHub。其他实际栏目从总览和侧栏可达。对没有公开页的分类自动隐藏，禁止生成无目标菜单。旧配置中的工具比较、问题与解答、Rust、HTML、模型都按同一规则处理，不自动把其他目录改名填入。

Starlight 0.43.4 的自动分组要写成 `{ label, items: [{ autogenerate: { directory } }] }`。需要精确保留多级中文名称和顺序时，直接从清单生成嵌套分组。

使用 [Starlight 侧栏](https://starlight.astro.build/guides/sidebar/)和[内置 Pagefind](https://starlight.astro.build/guides/site-search/)，保留 Ctrl/Cmd+K、移动端搜索、`/search/` 及旧查询参数的实测用法。独立搜索页复用同一索引。用公开标签生成 `/tags/` 和 90 个详情页，核对旧路径，避免重复索引导航和标签列表。配置 `zh-CN`，验证 [Pagefind 中文分词](https://pagefind.app/docs/multilingual/)，不凭配置推断召回质量。

公式用 remark-math、rehype-katex 和本地 KaTeX 样式。15 篇公开页有独立行公式标记。两个 Mermaid 围栏均位于同一篇草稿，先验证开发预览和专用测试页。仅含图表的页面加载渲染器，失败时保留可读源码。

# 4. ETL 开发实施

## 4.1 关键逻辑与依赖

以下为建议的合并顺序。每一步都能独立验证，前两步没有向 VPS 写入的权限。

| 阶段 | 实施内容 | 完成条件 |
|---|---|---|
| 1. 固定基线 | 从同一版本的 Markdown、导航配置和旧路由元数据生成清单，核对最后成功部署的文件、站点地图和关键页。记录站点与工作区差异。 | 每个公开文件有唯一目标，每个旧地址有处理结果。已有未提交内容单独核对，避免随框架变更意外发布。 |
| 2. 预览站 | Node 24、npm 锁定兼容版本。在独立目录接入 Astro、Starlight、unified 和 Pagefind。先测总览、冲突页、中文路径、公式和草稿，再全量生成。 | PR 运行单元测试、生产构建和产物检查。预览按生产模式过滤，开发含草稿的版本仅在本机访问。 |
| 3. 切换 | 将工作流的构建、上传、下载、同步来源一起改为 `site/dist/`，仅 main 允许发布。使用已校验产物，先部署到独立目录，验证后切换。 | 只有一个发布任务，域名、正文、搜索和回滚均验证完成。 |
| 4. 清理 | 建议观察 7 天，保留旧制品和版本记录。移除旧主题、旧依赖和冗余锁文件，更新 README、贡献指南、架构说明及忽略规则。 | 新环境按文档从零安装、开发、构建和预览成功，无旧框架运行依赖。 |

建议在 `site/package.json` 中把生成和检查封装进以下命令。命令是实施接口，本次未向仓库添加脚本。

```sh
npm ci --prefix site
npm --prefix site run dev
npm --prefix site test
npm --prefix site run build
npm --prefix site run verify
npm --prefix site run preview
```

开发模式监听 `docs/`。生产构建从空目录开始，先生成仅含公开页的输入，再执行 Astro 静态构建和 Pagefind 索引。预览复用生产输出。迁移期间保留根级测试，在新项目加入对最终 URL、编码、片段、相对链接、空分类、标签、草稿和标题的测试。旧插件测试中对相对 `.md` 的断言只适用于旧站。

## 4.2 历史数据初始化

第一次只读取源文件，不执行批量重命名或全局替换。以清单比对源文件集合、唯一 URL 集合和输出 HTML 集合。相同快照下应覆盖全部 570 个原正文地址并新增 3 个独立正文地址。首页、搜索、404 和 91 个标签相关路径单独验证。内容有变动时按差异重算，禁止为满足历史数字而公开草稿。

生产基线优先取最后一次成功发布的制品和对应提交。若制品过期，发布前保存当前可用站点的完整副本和校验值，存放在公开目录以外。无法确认现网内容或无法恢复时，保留预览站，暂缓覆盖。

## 4.3 血缘依赖图谱

```text
docs/ + 分类配置 → 可见性和路径清单 → 临时 Markdown → Astro / Starlight → HTML → Pagefind
                         │                         │                         │
                         └── 导航、标签与链接 ──────┘                         │
现网清单 + 草稿排除清单 ────────────────────────────────→ 产物检查 ←───────────┘
                                                          ↓
                                              同一份受检制品 → Caddy
```

# 5. 质量与运维保障

## 5.1 DQC 监控配置

以下检查在发布前执行。其中路由、草稿和站内链接适合自动化，视觉和回滚演练单独记录。

| 检查项 | 验收方法与失败处理 |
|---|---|
| 路由 | 按文件逐一比对 573 个目标和规范网址，重复与遗漏均为 0。抽查 `/overview/`、`/app/git/`、`/theory/database/`、`/work/独立开发/` 和数字章节，直接访问及刷新均成功。不存在的路径返回 HTTP 404。 |
| 草稿 | 将测试标记写入仅供测试的草稿。生产构建后扫描 HTML、资源、站点地图、导航、标签和索引来源，再用搜索接口查标记。草稿路径直接访问应为 404。执行一次公开转草稿的连续构建和部署模拟，旧文件和旧索引必须消失。网站过滤无法隐藏公开 Git 仓库里的源文件。 |
| 正文 | 逐一核对链接目标、锚点、图片和标题，已知缺失按明细比对。抽检表格、代码高亮、行内公式、独立公式和图表。禁止静默丢正文或复制无关文件。 |
| 导航与搜索 | 全部公开页从总览或侧栏可达。桌面与移动端检查折叠、当前页、深色模式和快捷键。在生产预览中检索“计算机网络”“数据库原理”“MySQL”“B+ 树”“git”，每个词前 5 条至少一条相关，点击后能定位，搜索草稿标记无结果。 |
| 发布产物 | 清单、草稿报告、源码和开发缓存不得进入公开目录。校验 URL 编码、资源文件、搜索索引和 sitemap 域名，检查压缩传输与旧缓存失效。 |

**回滚办法。** 当前流程直接同步并删除目标多余文件，不能把失败或空构建覆盖到线上。建议核实 Caddy 站点根与挂载方式后，在同一文件系统准备版本目录，切换已验证的目录指针，保留前一版。若容器挂载不支持切换，先演练从备份完整恢复，再沿用原目录同步，明确期间可能出现短暂混版。两条路径都要验证旧页面、静态资源和搜索文件属于同一版本。

出现草稿可访问、关键路径 404、整站搜索失效或静态资源大面积失败时，暂停自动发布，恢复已验证的旧制品，清理失效缓存，复测首页、目录、中文页和搜索。草稿泄露还要排查公开缓存和历史制品。最后回退发布配置或修复再发布，避免下一次 main 推送覆盖恢复结果。
