# 项目架构

`cs-wiki` 是 Hugo + Hextra 计算机基础理论站，发布地址为 [wiki.jackylee.top](https://wiki.jackylee.top/)。随笔和深度文章由独立的 [PaperMod 博客](https://jackylee3362.github.io/)发布。

## 内容

- `docs/theory/` 包含公开基础理论和既有草稿。
- `docs/` 的其他目录保留原有草稿和资源。
- `draft/docs/` 保存迁出的非理论原稿，路径与旧 `docs/` 对应。
- `draft/blog-note/` 保存博客待整理原稿。
- `draft/snapshots/` 保存迁移前的说明和入口备份，不参与构建。

生成器读取 `draft/docs/` 和 `draft/blog-note/` 时强制将它们标记为草稿，不修改源文件中的元数据。开发构建可以查看；生产构建、搜索索引、标签、站点地图及发布产物不包含草稿。

## 站点生成

[内容解析](site/tools/content.py)读取 Markdown、元数据和草稿归档，[链接解析](site/tools/links.py)处理原始路径和图片。[导航规则](site/tools/navigation.py)负责课程顺序和主题分类。

[构建入口](site/Makefile)先运行 [Hugo 输入生成](site/tools/prepare.py)，再使用 [站点配置](site/hugo.yaml)及固定版本的 Hextra 构建。生产输入位于 `site/.wiki/`，开发输入位于 `site/.wiki-dev/`；均为生成文件，不直接编辑。

[产物验证](site/tools/verify.py)检查公开页面、导航、图片、站点地图和搜索索引。历史缺失项记录于 [已知清单](site/tests/known-missing.json)。[发布工作流](.github/workflows/wiki.yml)部署校验后的 `site/dist/`，实际发布需执行工作流。
