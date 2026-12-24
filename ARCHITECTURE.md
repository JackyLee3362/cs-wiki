# 文档架构

正文以知识、选型、实践三类组织。本轮已将基础课程、原 base 与 concept 迁入 `theory`，将自部署迁入 `solution/self-hosted`；将 `compare` 中的选型对比按主题迁入 `app`（新建 database、selfhost、network、devtools、media、files、terminal、system、productivity 目录），开发库比较迁入 `framework`，概念比较迁入 `theory`，流程文档迁入 `solution`；随后取消 `wiki/` 层级，将 `wiki/app`、`wiki/framework`、`wiki/model`、`wiki/skill`、`wiki/theory` 平移至 `docs/` 顶层，并将原 `docs/lang` 并入 `wiki/lang`（现为 `docs/lang`）。大类名称与部分子分类仍待确定。

## 已落地的目录职责

只展示 `docs/`；结构最多展开三层，省略叶子文档与无正文的空目录。应用目录只展开数据库这一组示例，其余主题见 `docs/app/index.md`。

```text
docs/                                   # 知识正文根目录
+---index.md                            # 站点总览，聚合栏目入口
+---articles.md                         # 历史文章索引，待并入相应栏目
+---app                                 # 软件、命令和平台条目，按主要用途分组
|   +---database                    # 数据库服务及服务端选型
|   \---database-cli                # 数据库客户端与管理工具
+---framework                           # 开发框架与库，按用途分组
|   +---backend                     # Spring、MyBatis、Servlet 与后端组件选型
|   +---config                      # 配置管理库
|   +---data                        # 数据处理库
|   \---gui                         # 图形界面开发框架
+---model                               # 模型原理与特性
+---skill                               # 独立技术技能；完整任务流程归实践类
+---theory                              # 基础课程、概念与原理，已完成迁移
|   +---artificial-intelligence     # 人工智能与机器学习
|   +---computer-network            # 计算机网络
|   +---computer-organization       # 计算机组成原理
|   +---data-engineering            # 数据仓库与数据处理
|   +---database                    # 数据库底层机制与 MySQL、InnoDB 原理
|   +---data-structures             # 数据结构与算法
|   +---distributed-systems         # 分布式系统
|   +---information-theory          # 信息论
|   +---operating-system            # 操作系统
|   +---product                     # 产品与业务概念，归档位置待复核
|   +---reading                     # 基础知识阅读入口
|   +---security                    # 密码学、认证与访问控制
|   +---software-engineering        # 编译原理、设计模式与软件工程
|   \---theory-of-computation       # 计算理论
+---lang                                # 语言条目，原 docs/lang 与 wiki/lang 已合并
+---compare                             # 外部资料收集页（moc 系列），选型对比已按主题归入 app/framework/theory
|   \---software                        # moc 收集页与 collection 清单
+---solution                            # 任务步骤、系统方案与排查方法，名称暂用
|   \---self-hosted                     # 自部署配置、启动验证、备份恢复与运维
+---work                                # 混合历史内容，按下方方案逐篇归档
\---issue                               # 问题与解答入口及常见问题文章
```

`index.md` 聚合入口，`_category_.json` 设置分类名称与排序。课程章节和独立条目在学科内共存，原有正文与引用保留；26 组同名但不同正文的概念条目暂用 `-concept.md` 区分，待逐篇合并精简。

`framework/` 按用途分组，同主题的框架条目与选型对比放在一起。Maven 属于构建工具，归 `app/devtools/`；JDBC 是 Java 标准 API，归 `lang/java/`；静态网站生成器对比归 `app/blog/`。

`app/` 也按用途分组，根目录只保留总览。数据库产品（MySQL、PostgreSQL、MariaDB 等）及服务端对比归 `database/`，Navicat、DBeaver 与数据库辅助工具归 `database-cli/`。原 `selfhost/` 等横切分类中的比较文章按实际功能归档到对应主题；每个主题中的产品条目与选型对比放在一起。

数据库底层机制及 MySQL、InnoDB 的实现原理归 `theory/database/`；`app/database/` 保留产品介绍、安装、命令及运维操作，并从产品条目链接至对应原理。B+ 树等通用数据结构仍归 `theory/data-structures/`，SQL 语法归 `lang/sql/`。

## 正文引用方向

```text
compare  ───> app/theory/framework      # 收集页引用产品事实与原理
solution ───> compare/app               # 实践引用已有选型结论
solution ───> app/theory                 # 实践引用工具用法与基础原理
```

主题目录内可共存条目页与 compare 选型页（如 `app/browser/`），选型页就近引用同目录条目，无需跨类依赖。

wiki 不重复维护比较结论或完整实践流程；compare 不复制工具教程；solution 不复述原理。索引导航可跨类关联，不视为正文依赖。现有反向引用后续逐篇整理。（注：wiki 目录已拍平，本段职责约定适用于 app/theory/framework 等知识目录。）

## work 与 issue 的分类方案

- MySQL 索引、事务、锁和日志等原理已归 `theory/database/mysql-innodb.md`；`work/redis.md` 待与已有正文核对后整理。
- `work/microservices.md`：原理归 `theory/distributed-systems`，设计步骤归实践类；整篇迁移前先拆分内容。
- `work/moc-color-颜色.md`：提取日志配色配置，归对应工具或开发主题。
- `work/程序员.md`、`work/独立开发.md` 和两篇阅读材料：混有技术、职业与个人内容，逐项分流，不整体塞进某一知识目录。
- `work/index.md`：全部内容归档完成后删除该入口，不再按“工作场景”建分类。
- `issue/index.md`：保留常见问题入口与简短问答；完整排查流程归实践类，现场日志归私有记录。

以上为待执行方案，本轮未搬迁 work；issue 已收录常见问题文章，lang 已完成合并。迁移直接更新站内引用和导航，不设置旧网址兼容入口。

## 站点导航

首页、顶部菜单、总览和侧栏共用六个主题。基础沿用 `theory/` 的课程目录、入口和顺序。开发包含语言、框架、Git 和开发工具。数据包含 SQL、数据库产品和分析工具。运维包含系统、网络、容器和备份。AI 收录工具、工作流和模型资料。应用包含浏览器、笔记、文件和影音工具。

[分类规则](site/tools/navigation.py)按源文件路径匹配，具体文件优先于目录，子目录优先于父目录。新增文章沿用所在目录的主题。例如 `lang/` 归开发，`lang/sql/` 归数据，`theory/database/` 仍在基础。分组只影响导航，不改变文章地址。空分组自动隐藏，只有一篇文章时总览和顶部菜单直接链接到文章。

## 站点生成与发布

- `docs/` 收录知识条目，主题博客按 `post/YYYY/YYYY-MM-DD-english-title.md` 归档。默认网址为 `/post/english-title/`，分类规则按 `post/english-title` 匹配，年份和日期只用于归档。[构建入口](site/Makefile)调用 [Python 预处理](site/tools/prepare.py)和 [Hugo](site/hugo.yaml)。[主题与静态库](site/tools/dependencies.sh)按固定版本获取，校验后缓存在本地。
- [内容解析](site/tools/content.py)读取 YAML 和原始标题。[链接解析](site/tools/links.py)根据全部源文件识别草稿、歧义和历史缺失，公开构建只输出可见页面并复制所需图片。
- Hugo 会把包含 `index.md` 的目录作为叶子包。为保留原文档目录和网址，生成器按课程和主题分组，在临时目录中生成独立页面及章节 `_index.md`，为每篇文章指定原来的 `url` 和顺序。生产输入放在 `site/.wiki/`，包含草稿的开发输入放在 `site/.wiki-dev/`。
- 首页和文档直接使用 Hextra 的默认布局及样式。渲染钩子负责链接、图片、公式、提示块和标签入口。搜索使用主题自带 FlexSearch，按公开正文构建索引，包含只有标题的笔记。
- `/` 展示独立首页，`/overview/` 对应总览。计算机网络和计算机组成原理的旧地址保留专题正文，课程目录使用 `/chapters/` 子路径。操作系统旧地址保留课程目录，同名正文使用 `/theory/operating-system/operating-system/`。变更路径时核对当前线上对应的内容和锚点。
- [产物验证](site/tools/verify.py)核对公开文档、导航可达性、页面资源、片段、站点地图和 FlexSearch 索引中的文章地址。历史缺失项按来源和目标逐条对照 [已知清单](site/tests/known-missing.json)，新增缺失会阻止发布。排查使用本地的 `site/.wiki/links.json`。修复后同步移除对应记录。
- [发布工作流](.github/workflows/wiki.yml)只打包 `site/dist/`。本地预览、发布和恢复步骤见 [README](README.md)。
