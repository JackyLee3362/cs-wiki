# 计算机基础知识库

[知识库](https://wiki.jackylee.top/) · [个人博客](https://jackylee3362.github.io/) · [项目架构](ARCHITECTURE.md) · [贡献指南](CONTRIBUTING.md)

本仓库使用 Hugo 和 Hextra 发布计算机基础理论。个人随笔、教程和实践文章由独立的 PaperMod 博客维护。

## 本地开发

需要 Hugo 0.170.0、Python 3.9 或更新版、Git、Make、curl、tar 和 shasum。首次运行或 Python 依赖变更后执行：

```sh
make -C site setup
make -C site dev
```

开发预览默认监听本机 1313 端口，包含原有草稿和 `draft/` 内的待整理文章。保存后自动重新生成。首次构建会下载并校验固定版本的 Hextra、FlexSearch、KaTeX 和所需 Mermaid，无需 Node.js。

生产构建与预览：

```sh
make -C site check
make -C site preview
```

生产预览默认监听本机 4678 端口，可用 `make -C site preview PORT=4680` 指定其他端口。生产构建只包含公开的理论文档和导航入口。

## 内容存放

- `docs/theory/` 存放理论文档，保留已有公开和草稿状态。
- `docs/` 其他目录保留原有草稿和相关资源。
- `draft/docs/` 保存迁出的非理论文档原稿，`draft/blog-note/` 保存原博客待整理稿件。构建时按草稿处理，开发预览可查看。
- `draft/snapshots/` 保存迁移前的目录入口及仓库说明备份，不作为站点文章渲染。

仓库公开时，草稿源文件仍然可以被访问。不要把密码、令牌或其他私密资料放进仓库。

## 构建与发布

`make -C site check` 依次运行单测、生产构建和产物验证。自动发布工作流只部署校验后的 `site/dist/`，发布地址为 `wiki.jackylee.top`。保存源码不代表网站已发布。此前的主题文章已迁入 [个人博客](https://jackylee3362.github.io/)，旧地址不额外设置跳转。
