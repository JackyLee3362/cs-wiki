---
title: Git 进阶
description: 复现一次合并冲突，练习恢复分支，再按改动所处的位置选择储藏、摘取、撤销和变基。
date: 2025-03-29
update_date:
  - 2024-04-03
  - 2025-03-29
  - 2025-09-23
  - 2025-11-14
  - 2026-03-12
  - 2026-08-19
  - 2026-12-24
draft: false
author: JackyLee
tags: [Git, 版本管理, 命令行]
comment: true
---

写到一半发现分支错了，先看改动有没有提交。已经提交，再看有没有人基于它继续工作。判断清楚这两件事，通常就知道该选哪条命令。

| 当前情况 | 优先做什么 |
| --- | --- |
| 改动还在工作区，想换到新分支 | `git switch -c` 把当前工作带过去 |
| 写到一半，临时要去另一条分支 | `git stash push -u` 保存现场，回来再 `apply` |
| 本地提交错了，还没共享 | 先留备份分支，再用 `amend` 或 `reset` |
| 错误提交已经共享 | 用 `revert` 新增一次反向修改 |
| 分支已删，想找回原来的提交 | 查 `reflog`，确认后新建分支 |

下面的冲突练习接着[Git 基础教程](post/2024/2024-12-20-git-basics.md)的 `git-notes` 仓库操作，后面的各个问题可以单独查阅。

## 两个人改了同一行，怎么合并

先确认当前在 `main`，工作区干净。在练习仓库里增加一个只写着发布时间的文件，然后让两条分支分别修改它。

```sh
git status -sb
printf 'Publish: Friday\n' > schedule.txt
git add schedule.txt
git commit -m "docs: set Friday as release day"
git switch -c docs/weekday
printf 'Publish: Thursday\n' > schedule.txt
git commit -m "docs: move release to Thursday" -- schedule.txt
git switch main
printf 'Publish: Friday 10:00\n' > schedule.txt
git commit -m "docs: add release time" -- schedule.txt
git log --oneline --graph --all -6
```

这时 `main` 增加了具体时间，`docs/weekday` 调整了星期。先看对方从共同起点开始做了什么，再合并。最后一条命令预期会报冲突。

```sh
git diff main...docs/weekday -- schedule.txt
git merge docs/weekday
```

`git diff main docs/weekday` 比较两个分支末端的文件。三个点的写法从共同祖先比较到右侧分支，适合审阅这条分支引入的变化。

运行 `git status --short` 会看到 `UU schedule.txt`。用编辑器打开它，在默认冲突样式下能看到两边各自的版本。

```text
<<<<<<< HEAD
Publish: Friday 10:00
=======
Publish: Thursday
>>>>>>> docs/weekday
```

直接接受任意一边都会丢一项信息。和同事确认时间不变、星期提前后，把文件改成一行 `Publish: Thursday 10:00`。这里文件只有一行，可以直接重写。

```sh
printf 'Publish: Thursday 10:00\n' > schedule.txt
git add -- schedule.txt
git diff --staged --check
git diff --staged -- schedule.txt
git commit -m "docs: publish on Thursday at 10:00"
git show HEAD^1:schedule.txt
git show HEAD^2:schedule.txt
```

`git add` 在这里表示已解决这个文件的冲突。最后两行分别显示合并前主分支的 `Friday 10:00` 和工作分支的 `Thursday`。`HEAD^2` 选择合并提交的第二个父提交，`HEAD~2` 沿第一个父提交连续往前走两步。

**如果还不知道正确答案**，在合并尚未提交时，可以用 `git merge --abort` 尝试回到合并前。若已经手工整理了大量内容，先另存副本。合并开始前若有未提交改动，Git 不一定能完整还原它们。

### 什么时候用 rebase

共享分支需要保留双方历史时，可以像上面一样合并。个人功能分支还没共享，想把自己的提交依次放到最新主分支之后，可以在功能分支上执行下面这组命令。这里的 `feature/notes` 代表你已有的个人分支。

```sh
git switch feature/notes
git fetch origin
git branch backup/notes-before-rebase
git rebase origin/main
```

遇到冲突，编辑文件、`git add`，然后 `git rebase --continue`。有多笔提交时可能停下来多次。决定放弃这次操作用 `git rebase --abort`。变基会为重放的提交生成新编号，避免擅自改写别人正在使用的历史。

## 忘记切分支就开始写了

### 还没有提交

如果目标分支尚不存在，在当前位置执行 `git switch -c docs/draft` 即可。未提交的内容还在，接下来可以照常检查并提交。

切换到已有分支时，如果未提交的改动与目标分支不冲突，Git 可能允许切换并把这些改动留在工作区。它们不属于某个分支的提交；切换后仍要确认文件状态。如果切换会覆盖改动，Git 通常会拒绝操作。

如果目标分支已经存在，而且 Git 提示切换会覆盖本地修改，可以先储藏。假设你在 `main` 上误写了要交给 `docs/weekday` 的草稿。

```sh
git status --short
git stash push -u -m "weekday draft"
git stash list
git stash show -p -u 'stash@{0}'
git switch docs/weekday
git stash apply 'stash@{0}'
git status --short
```

`-u` 会一起保存未跟踪文件，忽略文件仍然留在原处。如果 Git 提示没有改动可保存，就停下，避免把旧记录当成本次草稿。

`apply` 保留储藏记录。需要恢复原先的暂存状态时，可把上面的恢复命令换成 `git stash apply --index 'stash@{0}'`。确认改动已提交、并用 `git stash list` 核对编号后，再运行 `git stash drop 'stash@{0}'`。如果使用 [git stash pop](https://git-scm.com/docs/git-stash)，成功应用后会自动移除记录，冲突时会保留。

### 已经提交，只想把其中一笔带走

例如，修复写在开发分支上，发布分支只需要这一笔修复。先找提交，再切到接收修改的分支。把 `abc1234` 换成实际编号。

```sh
git log --oneline -10
git show abc1234
git switch release
git cherry-pick abc1234
```

[git cherry-pick](https://git-scm.com/docs/git-cherry-pick) 会在当前分支应用选中提交的变化，原分支上的提交仍在。多个独立提交按依赖顺序写出编号。想先检查合并后的修改，用 `git cherry-pick --no-commit abc1234`，再看 `git diff --staged`。

发生冲突时，解决并暂存文件后用 `git cherry-pick --continue`，或用 `git cherry-pick --abort` 退出。如果修复依赖另一笔改动，先确认依赖，再决定要不要一起带过来。

## 撤销提交之前，先确认是否已经共享

先检查 `git status` 和 `git log --oneline --decorate -5`。下面几种做法按需选一种。

| 目的 | 操作 | 结果 |
| --- | --- | --- |
| 改最近一次本地提交的说明 | `git commit --amend -m "新的说明"` | 替换原提交，也会带上当前已暂存的改动 |
| 把最近一次本地提交拆开 | `git reset --mixed HEAD~1` | 分支回退，保留工作区内容，重置暂存区 |
| 把最近一次本地提交和新改动一起重交 | `git reset --soft HEAD~1` | 分支回退，暂存区和工作区保持原样 |
| 撤回一个已共享的普通提交 | `git revert abc1234` | 追加一笔反向修改，保留原提交 |

重写本地历史前，先保存未提交的工作，并用 `git branch backup/before-edit` 留住当前提交。分支只能保护已经提交的内容。[git reset](https://git-scm.com/docs/git-reset) 的 `--hard` 会覆盖已跟踪文件的本地改动，不能拿来试探哪个版本才是自己想要的。

要改最近三笔中的一条说明，在历史足够长的个人线性分支上用 `git rebase -i HEAD~3`，将对应行的 `pick` 改为 `reword`。如果提交已经共享，先与协作者确认，普通的功能回退优先考虑 [git revert](https://git-scm.com/docs/git-revert)。

## 分支误删，先找回提交

继续第一节的练习。刚才的工作分支已经完整合入 `main`，可以安全删除它，再通过本机记录找回原来的位置。

```sh
git branch -d docs/weekday
git reflog show HEAD --oneline -12
```

找到说明为 `commit: docs: move release to Thursday` 的记录。复制行首的提交编号，替换示例里的 `abc1234`，先看内容再建分支。

```sh
git show abc1234:schedule.txt
git branch recovered/weekday abc1234
git diff recovered/weekday main -- schedule.txt
```

第一条应显示 `Publish: Thursday`，最后一条能看到合并后补上的时间。这次提交也可以通过 `HEAD^2` 找到。实际误删未合并分支时，[reflog](https://git-scm.com/docs/git-reflog) 尤其有用，但它记录的是本机引用的变化，有保留期限，也不能恢复从未提交或储藏过的编辑。

## 仓库越来越大，先分清问题

| 现象 | 适合的处理 |
| --- | --- |
| 只维护仓库的两个目录 | 稀疏检出，缩小工作区 |
| 历史里大文件很多，首次克隆很慢 | 服务器支持时使用部分克隆，按需获取文件内容 |
| 项目依赖另一个独立仓库的特定版本 | 子模块，主仓库记录依赖的提交编号 |

### 只检出需要的目录

假设只维护 `docs` 和 `tools`，把示例地址替换成实际地址。

```sh
git clone --filter=blob:none --sparse https://example.org/team/project.git project
cd project
git sparse-checkout set docs tools
git sparse-checkout list
```

默认的目录模式也会保留仓库根目录的文件。需要完整工作区时可以执行 `git sparse-checkout disable`，此时可能下载更多内容。稀疏检出不会从远端历史里删除文件，详见 [git sparse-checkout](https://git-scm.com/docs/git-sparse-checkout)。

### 更新已有子模块

```sh
git submodule status
git submodule update --init --recursive
git submodule status
```

克隆时也可直接加 `--recurse-submodules`。在主仓库切换分支后再次执行更新，子模块会检出主仓库记录的版本。先检查其中有没有尚未提交的修改。

要为项目增加依赖，用 `git submodule add 仓库地址 路径`，检查并提交 `.gitmodules` 和对应路径。要从项目移除一个子模块，先备份本地工作，再用 `git rm -- 子模块路径` 并审查暂存差异。其他子模块仍然依赖同一个 `.gitmodules`，不要直接删掉整份配置。参见 [git submodule](https://git-scm.com/docs/git-submodule)。

## 克隆指定分支和选择连接方式

接手项目时只想检出某个分支，可以在克隆时指定分支名。

```sh
git clone --branch develop https://example.org/team/project.git
```

上面的命令会检出远程的 `develop`。如果还希望只获取该分支的历史，可按需加上 `--single-branch`。这种选择会影响后续默认获取的远程跟踪分支；需要其他分支时，应按仓库情况调整获取配置。完整选项见 [git clone](https://git-scm.com/docs/git-clone)。

选择 HTTPS 还是 SSH，要看服务器支持的地址和认证配置。

- HTTPS 常用于公开仓库的匿名读取；私有仓库读取和推送通常仍需认证，凭据形式由服务商决定。
- SSH 使用 SSH 协议，通常通过密钥或其他 SSH 认证方式登录。公开仓库也可能允许匿名读取，实际权限以服务端配置为准。

可以用 `git remote -v` 查看当前仓库地址。两种方式都受仓库权限约束，选择前检查团队的访问方式与凭据要求。见 [Git 远程仓库协议](https://git-scm.com/book/en/v2/Git-on-the-Server-The-Protocols)和 [Git 凭据文档](https://git-scm.com/docs/gitcredentials)。

## 清理过期的远程分支记录

远端已经删掉分支，本地 `git branch -r` 却还能看到时，先运行 `git remote prune origin --dry-run` 预览，再用 `git fetch --prune origin` 更新远程跟踪记录。

`git remote remove origin` 移除的是本机的远程配置。真正删除远端分支用 `git push origin --delete 分支名`，会影响其他协作者，操作前先确认分支已合入且没有人继续使用。
