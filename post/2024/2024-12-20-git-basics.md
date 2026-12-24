---
title: Git 基础教程
description: 从同一个文件的两次修改看懂暂存区，再用两个本地仓库练习分支、合并、推送与拉取。
date: 2024-12-20
update_date:
  - 2024-12-20
  - 2025-03-12
  - 2025-05-15
  - 2025-06-25
  - 2025-08-03
  - 2025-09-23
  - 2025-11-03
  - 2026-08-19
  - 2026-08-22
  - 2026-09-05
  - 2026-10-09
  - 2026-12-24
draft: false
author: JackyLee
tags: [Git, 版本管理, 命令行]
comment: true
---

你已经执行过 `git add README.md`，又改了一行。现在直接提交，最后这一行会跟着提交吗？

**不会。** `git add` 记录的是执行那一刻的文件内容。下面用一个本地仓库试一遍，再把改动合并到主分支。练习用 Bash、Zsh 或 Git Bash，在一个全新的目录里操作，前五节都不需要远程账号。

## 1. 建一个练习仓库

先运行 `git --version`。如果找不到命令，按[安装指南](https://git-scm.com/install/)安装 Git。下面使用支持 `git init -b` 的版本。

```sh
mkdir git-notes && cd git-notes
git init -b main
git config user.name "Demo Writer"
git config user.email "writer@example.com"
printf '# Notes\n' > README.md
git status --short
```

输出里的两个问号表示 Git 还没有跟踪这个文件。

```text
?? README.md
```

这两条配置只作用于当前仓库。实际项目请换成自己的署名和可公开的提交邮箱。用 `git config --show-origin --get user.email` 可以查到当前邮箱来自哪份配置。作者信息会写入提交，和远程登录凭据分开管理。

## 2. 看清一次提交包含什么

先把标题作为第一版保存下来。

```sh
git add -- README.md
git diff --staged
git commit -m "docs: create notes"
```

再加两行，只在第一行之后执行 `add`。

```sh
printf 'Install Git\n' >> README.md
git add -- README.md
printf 'Write a note\n' >> README.md
git status --short
```

你会看到同一个文件出现两个 `M`。

```text
MM README.md
```

在没有合并冲突时，左列看暂存区相对当前提交的变化，右列看工作区相对暂存区的变化。编辑器里的文件、准备提交的版本、已经提交的版本，此刻各不相同。

| 想看什么 | 命令 | 这次新增的行 |
| --- | --- | --- |
| 上次暂存后又写了什么 | `git diff` | `Write a note` |
| 现在提交会包含什么 | `git diff --staged` | `Install Git` |
| 文件相对当前提交变了什么 | `git diff HEAD` | 两行都有 |

`git diff --cached` 和 `git diff --staged` 等价。普通的 `git diff` 不展示未跟踪文件的内容，提交前还要看一次 `git status`。

先提交第一行，检查剩下的改动，再提交第二行。

```sh
git commit -m "docs: add installation step"
git show HEAD:README.md
git diff -- README.md
git add -- README.md
git commit -m "docs: add writing step"
git status --short
```

`git show HEAD:README.md` 显示第一条提交命令刚保存的版本，里面只有标题和 `Install Git`。最后一条命令没有输出，说明当前没有待提交的改动。

如果已经写完一整个文件，想分几次提交，可以运行 `git add -p` 逐块选择。`git commit -am "说明"` 会把已跟踪文件的修改和删除一起提交，新文件仍需先 `git add`。分批提交时用普通的 `git commit`，避免把剩余改动也带进去。

## 3. 加错文件、想放弃修改，怎么区分

假设把一行私人草稿也暂存了。先只撤销暂存，再决定要不要保留那一行。

```sh
printf 'Private draft\n' >> README.md
git add -- README.md
git restore --staged -- README.md
git diff -- README.md
```

这时还能看到 `Private draft`。确认这行只是练习内容，再运行下面的命令。**它会覆盖文件里未暂存的修改**，Git 通常无法找回从未保存过的内容。

```sh
git restore -- README.md
git status --short
```

两个命令的来源不同。`--staged` 默认从当前提交恢复暂存区，普通 `restore` 默认从暂存区恢复工作区。如果暂存区里有改动，普通 `restore` 会保留那个版本。详见 [git restore](https://git-scm.com/docs/git-restore)。

再看一个相似的需求。生成的 `build.log` 已经提交过，希望以后只留在本机。下面是独立示例，练习仓库里没有这个文件，可以跳过。

```sh
printf '/build.log\n' >> .gitignore
git rm --cached -- build.log
git add -- .gitignore
git diff --staged
git commit -m "chore: stop tracking build log"
```

`git rm --cached` 保留本机文件，下一次提交会把它从版本库移除。只写 `.gitignore` 对已跟踪的文件无效。如果希望本机也删除文件，用 `git rm`。以上操作都不会清除旧提交里的副本。

## 4. 在新分支写一节，再合并回主分支

接着第二节的仓库操作，开始前确认 `git status --short` 没有输出。

```sh
git switch -c docs/search
printf 'Search notes\n' >> README.md
git add -- README.md
git commit -m "docs: explain search"
git diff main...HEAD -- README.md
git switch main
git merge --ff-only docs/search
git branch -d docs/search
git log --oneline --graph --decorate -5
```

`git switch -c` 创建分支并切过去，旧教程常用 `git checkout -b`。只切换到已有分支时用 `git switch 分支名`。合并的方向由当前分支决定，所以先切回 `main`。

这次主分支没有其他提交，Git 可以直接把 `main` 向前移到新的提交，这叫快进。`--ff-only` 在两个分支各有新提交时会停下。此时先看[Git 进阶](post/2025/2025-03-29-git-advanced.md)里的分叉与冲突示例。

## 5. 找到某一行是何时加的

知道文件名就先缩小范围。记得提交说明的一部分，用 `--grep`。记得文件里的原文，用 `-S` 找出这段文字的出现次数发生变化的提交。

```sh
git log --oneline -- README.md
git log --oneline --grep="installation"
git log -S"Install Git" -p -- README.md
git show --stat HEAD
```

`git ls-files` 可以列出索引中的文件，包含已暂存的新文件。要统计知识库里的 Markdown、图片等文件，见[如何统计仓库中的文档类型和数量？](docs/app/files/count-repository-document-types.md)。

## 6. 用本机目录练习推送和拉取

在 `git-notes` 中继续。这里用旁边的裸仓库模拟服务器，另一个克隆模拟同事的电脑。所有操作都留在本机。

```sh
git init --bare -b main ../notes-remote.git
git remote add origin ../notes-remote.git
git remote -v
git push -u origin main
git clone ../notes-remote.git ../notes-reader
```

`origin` 是远程仓库的本地别名。`-u` 让本地 `main` 跟踪 `origin/main`，以后可以直接执行 `git push`。加入已有项目时，从 `git clone 仓库地址` 开始，克隆通常已经配置好 `origin`。

现在让“同事”增加一行并推送。`git -C` 在指定目录执行命令，不会改变当前终端所在目录。

```sh
git -C ../notes-reader config user.name "Reader"
git -C ../notes-reader config user.email "reader@example.com"
printf 'Read offline\n' >> ../notes-reader/README.md
git -C ../notes-reader add README.md
git -C ../notes-reader commit -m "docs: add offline reading"
git -C ../notes-reader push
```

回到自己的视角，先取回更新，看完再决定是否接收。

```sh
git fetch origin
git branch -vv
git log --oneline HEAD..origin/main
git diff HEAD origin/main -- README.md
git merge --ff-only origin/main
git status -sb
```

`fetch` 后，`origin/main` 已经指向同事的新提交，本地 `main` 还保留原样。合并后打开 `README.md`，最后一行应为 `Read offline`。

平时在已设置上游的分支上，确定只接受快进时，可以把取回和整合合成一步，运行 `git pull --ff-only`。若只想下载更新，用 `git fetch`。[git pull 文档](https://git-scm.com/docs/git-pull)说明了为什么 `--no-commit` 也挡不住快进。

## 日常操作顺序

1. 开工前看 `git status -sb`，确认分支和本地修改。
2. 从更新后的主分支切出工作分支，完成一项改动。
3. 用 `git diff` 看改动，`git add` 选内容，`git diff --staged` 做最后检查。
4. 提交后用 `git push -u origin 分支名` 首次推送。在团队项目里按协作约定提交合并请求。

如果常遇到远程连接或命令行检索问题，可以接着看 [OpenSSH](docs/app/network/ssh.md)、[fzf](docs/app/terminal/fzf.md) 和 [Git 状态简写](https://git-scm.com/docs/git-status)。
