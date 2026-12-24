---
title: 如何快速搜索本地文件和文件内容
date: 2025-04-28
update_date:
  - 2025-04-28
  - 2026-02-12
  - 2026-02-14
  - 2026-08-17
  - 2026-08-19
  - 2026-10-09
  - 2026-12-24
draft: false
author: JackyLee
tags: [文件搜索, 命令行, 效率工具]
---

随着电脑上的文件越来越多，即使有良好的目录分类习惯，也难免遇到找不到文件的情况。

有时候记得文件名，却忘了存放位置。有时候只记得文章中的一句话，甚至不知道文件叫什么。

针对不同的搜索需求，可以选择不同的工具。

| 搜索需求 | 推荐工具 |
| --- | --- |
| 根据文件名搜索 | Everything、fd、find |
| 根据文件内容搜索 | ripgrep、grep、ag |
| 搜索 PDF、Word 等文档 | AnyTXT Searcher |
| 交互式模糊搜索 | fzf |
| 搜索日志 | grep、ripgrep |

## 文件名搜索

### Everything

[官网](https://www.voidtools.com/) · [搜索语法](https://www.voidtools.com/support/everything/searching/)

Everything 是 Windows 下非常实用的文件搜索工具。它可以快速建立文件名索引，输入关键词即可查找对应的文件和目录。

除了普通的关键词搜索，Everything 还支持按照扩展名、路径、文件大小和修改时间等条件进行筛选。

| 搜索语法 | 含义 |
| --- | --- |
| `ext:pdf` | 搜索 PDF 文件 |
| `ext:jpg;png` | 搜索 JPG 或 PNG 图片 |
| `size:>100mb` | 搜索大于 100 MB 的文件 |
| `dm:today` | 搜索今天修改的文件 |
| `dm:7days` | 搜索最近 7 天修改的文件 |
| `dm:2026-01-01..2026-03-31` | 指定修改日期范围 |
| `D:\Downloads\` | 限定搜索目录 |

这些条件可以组合使用。例如，查找下载目录中最近 7 天修改过的、大于 10 MB 的 PDF 文件。

```text
D:\Downloads\ ext:pdf dm:7days size:>10mb
```

Everything 也支持通过 `content:` 搜索文件内容，不过这类搜索通常比文件名搜索慢，建议先缩小文件范围。

### find

Linux 和 macOS 自带的文件查找命令，支持文件类型、大小、权限和修改时间等多种条件。

```sh
# 查找 Markdown 文件
find . -type f -name '*.md'

# 查找文件名包含 config 的文件，忽略大小写
find . -type f -iname '*config*'

# 查找大于 100 MB 的文件
find . -type f -size +100M

# 查找最近 7 天修改过的文件
find . -type f -mtime -7
```

更多用法见 [find](docs/app/terminal/find.md)。

### fd

[GitHub](https://github.com/sharkdp/fd)

fd 是一个使用 Rust 编写的文件搜索工具，提供了更加简洁的命令行语法。

macOS 可以通过 Homebrew 安装。

```sh
brew install fd
```

常用示例

```sh
# 搜索名称包含 config 的文件和目录
fd config

# 搜索 Markdown 文件
fd -t f -e md

# 只搜索目录
fd -t d config

# 包含隐藏文件
fd -H config

# 搜索指定目录
fd -t f -e md '行程' notes
```

相比 find，fd 默认会忽略隐藏文件以及符合相关忽略规则的文件，更适合日常开发场景。

## 文件内容搜索

### grep

grep 是 Linux 和 macOS 下常用的文本搜索工具，尤其适合日志分析和管道操作。

```sh
# 搜索包含 ERROR 的行
grep 'ERROR' app.log

# 显示行号
grep -n 'ERROR' app.log

# 忽略大小写
grep -i 'error' app.log

# 显示匹配行的前后 3 行
grep -C 3 'ERROR' app.log

# 只查看最后 10 条匹配结果
grep 'ERROR' app.log | tail -n 10

# 递归搜索目录
grep -rn 'timeout' src
```

在服务器上临时排查问题时，grep 通常已经能够满足大部分需求。

### The Silver Searcher（ag）

[GitHub](https://github.com/ggreer/the_silver_searcher)

ag 是一款面向源代码搜索的工具，支持递归搜索、文件类型过滤和目录排除。

```sh
brew install the_silver_searcher
```

```sh
# 搜索关键字
ag 'timeout'

# 只搜索 Java 文件
ag --java 'timeout'

# 排除指定目录
ag --ignore node_modules 'timeout'
```

### ripgrep（rg）

[GitHub](https://github.com/BurntSushi/ripgrep)

ripgrep 是一款使用 Rust 编写的文本搜索工具，也是我比较推荐的命令行搜索工具。

默认递归搜索目录，遵循 `.gitignore` 等忽略规则，并跳过隐藏文件和二进制文件。

```sh
brew install ripgrep
```

| 命令 | 作用 |
| --- | --- |
| `rg 'TODO'` | 搜索当前目录 |
| `rg -i 'error'` | 忽略大小写 |
| `rg -n 'TODO'` | 显示行号 |
| `rg -l 'TODO'` | 只显示匹配的文件名 |
| `rg -t java 'TODO'` | 只搜索 Java 文件 |
| `rg -g '*.md' 'Docker'` | 只搜索 Markdown 文件 |
| `rg -C 3 'ERROR'` | 显示上下文 |
| `rg -F 'a.b'` | 按普通字符串匹配 |
| `rg --hidden 'TODO'` | 包含隐藏文件 |

例如，在个人知识库中搜索所有提到 Docker 的 Markdown 文件。

```sh
rg -l -g '*.md' 'Docker' docs
```

如果希望直接查看匹配的内容及行号，可以执行下面的命令。

```sh
rg -n -g '*.md' 'Docker' docs
```

有时候明明记得文件中包含某个关键词，却始终搜索不到，可以检查文件是否被忽略。

```sh
rg --hidden --no-ignore -n -F '关键词' notes
```

## 文档全文搜索

### AnyTXT Searcher

[官网](https://anytxt.net/)

对于 PDF、Word、Excel、PowerPoint 等文档，普通文本搜索工具往往无法直接读取其中的正文。

AnyTXT Searcher 可以为这些文档建立全文索引，并通过关键词检索文档内容。

适合以下场景。

- 根据论文中的一段文字寻找对应的 PDF。
- 搜索历史技术方案和需求文档。
- 根据合同中的关键词查找相关文件。
- 在大量电子书中检索某个概念。

对于 Windows 用户，可以将 Everything 和 AnyTXT Searcher 搭配使用，分别负责文件名搜索和文档全文搜索。

## 交互式模糊搜索

### fzf

[GitHub](https://github.com/junegunn/fzf)

fzf 是一个命令行模糊选择器，可以接收其他命令的输出，再通过交互式界面筛选结果。

```sh
brew install fzf
```

搭配 fd 搜索文件。

```sh
fd -t f | fzf
```

搭配 ripgrep 搜索包含指定关键词的文件。

```sh
rg -l -g '*.md' 'Docker' docs | fzf
```

在知识库中查找文章时，这种组合非常方便。假设有几百篇 Markdown 笔记，只记得文章中提到过 Docker，可以先通过 ripgrep 找出所有匹配的文件，再通过 fzf 输入部分文件名进行筛选。

更多用法见 [fzf](docs/app/terminal/fzf.md)。

## 如何选择

| 使用环境 | 推荐组合 |
| --- | --- |
| Windows 日常办公 | Everything + AnyTXT Searcher |
| macOS 日常开发 | fd + ripgrep + fzf |
| Linux 服务器 | find + grep |
| 大型代码仓库 | ripgrep + fzf |
| 个人 Markdown 知识库 | fd + ripgrep + fzf |

对于开发者，我比较推荐掌握下面三个工具。

- **fd** 查找文件。
- **ripgrep** 查找内容。
- **fzf** 交互式筛选。

macOS 下可以通过一条命令完成安装。

```sh
brew install fd ripgrep fzf
```

## 参考资料

- [Everything 使用技巧和功能介绍](https://www.zhihu.com/tardis/zm/art/409783518) · [Everything 专栏文章](https://zhuanlan.zhihu.com/p/409431144) · [利用 Everything 1.5 进行代码管理](https://meta.appinn.net/t/topic/51153) #todo
- [Linux 文本处理工具 grep、sed 和 awk](https://zhuanlan.zhihu.com/p/110983126) #todo
- [Windows 文件搜索工具推荐](https://mp.weixin.qq.com/s/v8lto0ehwS9lB4Arb0W1Mg) · [类似 Everything 的 Windows 工具](https://www.zhihu.com/question/23600393/answer/2786727272) #todo
- [本地视频内容搜索](https://www.zhihu.com/question/652493293/answer/1936145262486750636) · [AnyTXT 搜索界面示例](https://picx.zhimg.com/80/v2-41733f9a2e95889410d64e377d0a473f_720w.webp?source=2c26e567) #todo
