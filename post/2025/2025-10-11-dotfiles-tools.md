---
title: Dotfiles 管理工具对比与选择
description: 从两台电脑共用 Git 别名、各自保留提交邮箱的例子出发，对比 GNU Stow、Dotbot、rcm、yadm 和 chezmoi。
date: 2025-10-11
update_date:
  - 2025-10-11
  - 2026-08-18
  - 2026-10-09
  - 2026-12-24
draft: false
author: JackyLee
tags: [Dotfiles, 命令行, 技术选型]
---

换一台电脑，敲下熟悉的 `git st`，Git 却提示没有这个命令。把旧电脑的 `~/.gitconfig` 整份复制过来，别名能用了，提交记录里却出现了上一家公司的邮箱。

这两个设置写在同一个文件里，适用范围却不同。**别名跟人走，邮箱跟工作环境走。** 想在多台电脑上复用配置，先把这两类内容分开，选工具就容易多了。

## 哪些文件值得同步

在 macOS 和 Linux 上，很多个人配置文件以点开头，比如 `~/.zshrc`、`~/.gitconfig` 和 `~/.vimrc`，因此有了 Dotfiles 这个叫法。现在也常把 `~/.config/` 下的应用配置一起纳入管理。

我会把配置分成三类。

| 类型 | 例子 | 处理方式 |
| --- | --- | --- |
| 多台机器共用 | Git 别名、编辑器快捷键、Shell 函数 | 放进 Git 仓库 |
| 随环境变化 | 提交邮箱、代理地址、程序安装路径 | 本机单独配置，或用模板生成 |
| 敏感信息 | SSH 私钥、访问令牌、数据库密码 | 存在仓库外，按需从密钥管理工具读取 |

刚开始只管一两个自己经常改的文件。整个家目录里还有缓存、历史记录和登录凭据，没必要一并同步。

## 五种工具怎么选

选工具时，我会先问一个问题。**改完家目录里的配置文件，下一步要做什么？**

| 工具 | 配置如何生效 | 改完之后 | 适合的场景 |
| --- | --- | --- | --- |
| [GNU Stow](https://www.gnu.org/software/stow/) | 按目录布局创建符号链接 | 直接在仓库查看差异 | 几台机器共用相同配置 |
| [Dotbot](https://github.com/anishathalye/dotbot) | 用 YAML 声明链接和初始化任务 | 修改链接目标后提交，新增映射时重跑安装命令 | 换机时还要创建目录、执行脚本 |
| [rcm](https://github.com/thoughtbot/rcm) | 默认创建符号链接，支持按主机名或标签选文件 | 改完提交，切换配置组时运行 `rcup` | 工作、家庭环境各有一组文件 |
| [yadm](https://github.com/yadm-dev/yadm) | 直接以家目录作为 Git 工作区 | 用 `yadm diff`、`yadm add` 和 `yadm commit` | 习惯直接编辑家目录里的文件 |
| [chezmoi](https://github.com/twpayne/chezmoi) | 从源文件或模板生成目标文件 | 编辑源文件，查看差异后应用 | macOS 和 Linux 共用配置，文件内有多处差异 |

### 符号链接、Git 工作区和模板有什么区别

**符号链接**最容易从目录结构看懂。以 GNU Stow 为例，仓库里有一个 `git/.gitconfig`，把 `git` 这一组配置安装到家目录后，`~/.gitconfig` 就指向仓库里的文件。编辑其中一处，另一处也能看到变化。仓库一旦挪走，链接就可能失效。

Dotbot 把源文件和目标路径写进配置清单，仓库里的文件可以直接叫 `gitconfig`。如果想按机器选用整套文件，[rcm 的主机目录和标签](https://thoughtbot.github.io/rcm/rcup.1.html)也很方便。例如，通用配置放在顶层，只有工作电脑才需要的文件放进 `tag-work/`，安装时执行 `rcup -t work`。

**直接用家目录作为工作区**，可以省去维护链接的步骤。[yadm](https://yadm.io/docs/overview) 沿用 Git 的操作习惯，文件留在原位。它还支持[按环境选择文件](https://yadm.io/docs/alternates)，比如给不同系统准备两份配置。添加文件时写清路径，避免在家目录执行范围过大的批量添加操作。

**模板生成**适合大部分内容相同、只有几行随环境变化的文件。比如 macOS 和 Linux 使用不同的剪贴板命令，chezmoi 可以[根据操作系统选择对应配置](https://www.chezmoi.io/user-guide/manage-machine-to-machine-differences/)。常用流程是先用 `chezmoi add` 纳入已有文件，之后用 `chezmoi edit` 修改源文件，运行 `chezmoi diff` 检查差异，再用 `chezmoi apply` 应用。直接修改生成的文件后，记得把需要保留的改动同步回源文件。

## 用 Dotbot 共享 Git 别名，邮箱留在本机

回到开头的例子。两台机器只差一个邮箱，[Git 自带的 include](https://git-scm.com/docs/git-config#_includes) 就能解决。Dotbot 只负责把共享配置链接到正确的位置。

假设 [Git](post/2024/2024-12-20-git-basics.md) 和 Dotbot 已安装。先在临时目录里模拟一个新用户的家目录。下面的命令放在同一个 Shell 会话中执行。

```sh
demo=$(mktemp -d) || exit 1
mkdir -p "$demo/dotfiles" "$demo/home"
cat > "$demo/dotfiles/gitconfig" <<'EOF'
[alias]
    st = status --short

[include]
    path = ~/.gitconfig.local
EOF

cat > "$demo/dotfiles/install.conf.yaml" <<'EOF'
- link:
    ~/.gitconfig: gitconfig
EOF
```

把 `dotfiles/` 当作待提交的仓库。它只有两个文件，分别保存共享配置和链接规则。接下来创建链接，并在仓库外单独写入邮箱。

```sh
(
  set -eu
  export HOME="$demo/home"
  cd "$demo/dotfiles"
  dotbot -c install.conf.yaml
  git config --file "$HOME/.gitconfig.local" user.email me@example.com
  git config --global --includes --get alias.st
  git config --global --includes --get user.email
)
```

最后两条命令应该分别输出别名和邮箱。

```text
status --short
me@example.com
```

可以把邮箱换成 `work@example.com` 再跑一遍。别名保持不变，仓库里的两个文件也不用改。上面的括号让临时 `HOME` 只在子 Shell 中生效。

实际换机时，先备份并检查已有的 `~/.gitconfig`，把要保留的设置分到共享文件和本机文件里。然后在新机器上克隆仓库、检查安装清单、创建链接，最后填写本机邮箱。以后修改别名，只需提交并推送共享文件，在另一台电脑拉取更新。

如果个人项目和工作项目就在同一台电脑上，可以再用 Git 的 [includeIf](https://git-scm.com/docs/git-config#_conditional_includes) 按仓库所在目录选择邮箱。需要访问令牌时，可以参考 [chezmoi 的密码管理器集成](https://www.chezmoi.io/user-guide/password-managers/)，避免把令牌明文写进模板。

## 我的选择

只同步几个文件，我会从 GNU Stow 开始。新电脑还要做一系列初始化操作时，我会选 Dotbot。习惯在家目录里直接用 Git 管理文件，可以试试 yadm。

如果配置差异越来越多，我会看差异出现在哪里。工作电脑比家里多一组文件，用 rcm 的标签就能处理。如果同一个文件里散落着十几处系统判断，我会选 chezmoi，把差异集中到模板里。

## 延伸阅读

- [chezmoi 快速入门](https://www.chezmoi.io/quick-start/)与 [GNU Stow 源码镜像](https://github.com/aspiers/stow)
- [dotbot-ifplatform](https://github.com/ssbanerje/dotbot-ifplatform) 可以按平台执行不同的 Dotbot 指令。
- 其他相关工具包括 [Homesick](https://github.com/thoughtbot/homesick) 和 [Mackup](https://github.com/lra/mackup)。
