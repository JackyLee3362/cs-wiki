---
title: 多语言开发环境版本管理工具选择
description: 用两个项目演示如何切换 Node.js 22 和 24、固定 Python 3.13，并比较 nvm、pyenv、SDKMAN!、asdf 和 mise 的适用场景。
date: 2025-08-27
update_date:
  - 2025-08-27
  - 2026-08-22
  - 2026-10-09
  - 2026-12-24
draft: false
author: JackyLee
tags: [开发工具, 版本管理, 技术选型]
---

上午维护老项目，用的是 Node.js 22。下午切到新项目，前端要用 Node.js 24，处理数据的脚本还要用 Python 3.13。第二天回到老项目，最容易忘的就是把 Node.js 切回来。

我希望打开项目目录就能用对版本，换一台电脑也能根据仓库里的配置把环境装回来。选工具时，我会先看项目已经用什么文件记录版本，再看自己每天要切换多少种工具。

## 什么时候值得换成多语言管理器

| 工具 | 项目里常见的配置文件 | 适合的场景 |
| --- | --- | --- |
| [nvm](https://github.com/nvm-sh/nvm) | `.nvmrc` | 主要在几个 Node.js 版本之间切换 |
| [pyenv](https://github.com/pyenv/pyenv) | `.python-version` | 需要为不同项目选择 Python 解释器 |
| [SDKMAN!](https://sdkman.io/usage/) | `.sdkmanrc` | 经常切换 JDK、Gradle、Maven 等 JVM 生态工具 |
| [asdf](https://github.com/asdf-vm/asdf) | `.tool-versions` | 团队已经用插件管理多种工具，希望沿用同一份版本清单 |
| [mise](https://github.com/jdx/mise) | `mise.toml`、`.tool-versions` | 一个项目里同时用到多种语言，还想一起管理环境变量和任务 |

只做 Node.js 开发时，一份 `.nvmrc` 加上 `nvm install` 和 `nvm use` 就够了。pyenv 可以用 `pyenv local` 写入项目版本，SDKMAN! 可以用 `sdk env init` 记录当前选择，之后进入项目执行 `sdk env`。

麻烦往往出在同一个仓库里。新同事装好了 Node.js，跑数据脚本时才发现 Python 版本也有要求。如果这件事反复发生，就值得把两种工具的版本放在一起。

### asdf 和 mise 怎么选

如果团队已经维护了 `.tool-versions`，先看 [asdf 的安装和配置流程](https://asdf-vm.com/guide/getting-started.html) 能否满足需求。装好对应插件后，`asdf install` 可以按项目清单安装工具。像 Node.js 这样的工具，asdf 常用的插件名是 `nodejs`，mise 的内置工具名是 `node`。

新建混合语言项目时，我会先试 mise。除了记录版本，它还能通过 `mise exec` 让一条命令使用项目环境。即使构建脚本没有加载交互式 Shell 配置，也能明确指定执行方式。

## 用两个项目试一次目录切换

以下示例适用于 macOS 和 Linux 上的 zsh。按 [mise 安装指南](https://mise.jdx.dev/getting-started.html) 安装，确认 `mise --version` 可用。先在新开的终端里试用，无需改动现有项目。

### 1. 分别固定两个项目的版本

在同一个终端里执行以下命令。首次安装需要联网。

```sh
eval "$(mise activate zsh)"
demo=$(mktemp -d) || exit 1
mkdir -p "$demo/legacy-web" "$demo/data-app"

cd "$demo/legacy-web"
mise use --pin --path ./mise.toml node@22
mise exec -- node --version

cd "$demo/data-app"
mise use --pin --path ./mise.toml node@24 python@3.13
mise exec -- node --version
mise exec -- python --version
```

在 macOS 上用 mise 2026.12.16 实测，老项目输出 `v22.24.0`，新项目输出 `v24.24.0` 和 `Python 3.13.18`。安装时间不同，具体补丁版本可能不同。

打开两个目录里的 `mise.toml`，就能看出 [`mise use --pin`](https://mise.jdx.dev/cli/use.html) 的作用。命令里写的是版本范围，文件里记录的是本次解析出的完整版本号。显式指定 `--path` 可以避免误改上层目录的配置。

### 2. 确认进入目录后会自动切换

在交互式 zsh 中，**每次切换目录后，等下一行提示符出现再查版本**。

```sh
cd "$demo/legacy-web"
node --version
```

这里应该回到 Node.js 22。再进入新项目。

```sh
cd "$demo/data-app"
node --version
python --version
```

这次应该看到 Node.js 24 和 Python 3.13。[`mise activate`](https://mise.jdx.dev/cli/activate.html) 会在 Shell 显示提示符时更新环境。确认符合预期后，可以把开头的 `eval "$(mise activate zsh)"` 加入 `~/.zshrc` 一次。脚本和 CI 里直接用 [`mise exec`](https://mise.jdx.dev/cli/exec.html)，避免依赖交互式提示符。

### 3. 单独隔离 Python 依赖

两个项目即使用同一个 Python 版本，也可能依赖不同版本的第三方库。在 `data-app` 目录里，用选好的解释器创建[虚拟环境](https://docs.python.org/3/library/venv.html)。

```sh
mise exec -- python -m venv .venv
.venv/bin/python --version
.venv/bin/python -m pip --version
```

最后一条输出中的安装路径应位于当前项目的 `.venv` 目录。把 `.venv/` 加入 `.gitignore`，将 `mise.toml` 和项目的依赖清单、锁文件一起提交。前者记录工具版本，后两者记录项目依赖。

## 从 nvm 或 asdf 逐步迁移

1. **先记录当前可用的版本。** 在能正常构建的老项目中运行 `node --version`，再核对 `.nvmrc` 和 CI 的设置。迁移时先沿用这个完整版本，把升级留到下一次改动。
2. **挑一个仓库试用。** 原来使用 asdf 的项目可以先让 mise 读取已有的 [`.tool-versions`](https://mise.jdx.dev/configuration.html)，逐个核对插件和工具版本。原来使用 nvm 的项目可以参照上例，把 `node@22` 换成实际版本。团队仍有成员使用 nvm 时保留 `.nvmrc`，并约定两边一起更新。
3. **在另一台机器复现。** 克隆仓库后先查看配置，尤其是环境变量、钩子和脚本。确认来源和内容可信后，按需运行 [`mise trust`](https://mise.jdx.dev/cli/trust.html)，再用 `mise install` 安装工具。运行项目原有的构建和测试命令。
4. **最后整理 Shell 配置。** 如果版本总是切不对，用下面三条命令比较项目要求、Shell 的查找顺序和实际执行的程序。

   ```sh
   mise current
   type -a node
   node -p 'process.execPath'
   ```

   如果 mise 显示 Node.js 24，实际路径却指向 nvm 的 22 版本，检查 `~/.zshrc` 中的自动切换脚本和 `PATH` 顺序。让一个管理器负责当前项目的 Node.js，重开终端再验证。其他项目还在用的版本可以先留着。

## 两个 nvm 的命令别混用

macOS、Linux 和 WSL 常用 [nvm-sh](https://github.com/nvm-sh/nvm)，原生 Windows 上常见的是 [nvm-windows](https://github.com/coreybutler/nvm-windows)。两者都提供 `nvm` 命令，参数有差异。

| 操作 | nvm-sh | nvm-windows |
| --- | --- | --- |
| 查看已安装版本 | `nvm ls` | `nvm list` |
| 查看可安装版本 | `nvm ls-remote` | `nvm list available` |
| 选择版本 | `nvm use 22` | `nvm use` 后接已安装的完整版本号 |

`nvm alias default 22` 用于设置 nvm-sh 的默认版本。nvm-windows 用 `nvm proxy` 设置代理，用 `nvm node_mirror` 指定下载镜像，例如 [npmmirror 的 Node.js 目录](https://npmmirror.com/mirrors/node/)。服务器上安装 Node.js 还可以参考[阿里云 ECS 部署指南](https://help.aliyun.com/zh/ecs/user-guide/manually-deploy-a-node-js-environment?spm=a2c4g.11186623.help-menu-25365.d_0_11_4_6_1.4d8d5a25582qkk)。
