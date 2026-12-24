---
title: MySQL 源码调试笔记
description: 使用独立数据目录启动调试版 MySQL，并通过 GDB 观察连接和 SQL 执行。
date: 2024-12-04
update_date:
  - 2024-12-04
  - 2026-08-17
  - 2026-12-24
draft: false
author: JackyLee
tags: [MySQL, GDB, 源码, 调试]
---

想知道客户端连接后服务端从哪里开始处理，可以先把带调试信息的 MySQL 放在隔离的测试目录，用 GDB 启动服务，再从另一个终端连接。本文以 MySQL 8.4 和 Linux 为例，介绍调试准备、定位符号和观察调用栈。

原笔记记录了 `handle_connection`、`SHOW DATABASES` 和 `SELECT` 等观察目标，但没有完整的构建和调试过程。下面是根据官方资料整理的待验证流程，尚未在实际 Linux 环境完成端到端运行。函数名和调用路径会随版本变化，以实际源码与调试符号为准。

## 准备隔离环境

使用独立 Linux 测试环境和普通用户，不连接生产实例，也不使用现有数据目录。准备 MySQL 8.4 源码、满足该版本要求的 C/C++ 编译器、CMake、构建工具、GDB 和 MySQL 客户端。系统依赖、最低版本及空间要求先核对[源码构建前提](https://dev.mysql.com/doc/refman/8.4/en/source-installation-prerequisites.html)。

以下命令中的 `MYSQL_SOURCE` 需要替换成已取得并解压的 MySQL 8.4 源码目录。路径最好使用绝对路径。测试目录由 `mktemp` 创建，保存终端输出供其他终端使用。

```sh
export MYSQL_SOURCE=/path/to/mysql-8.4-source
export MYSQL_LAB="$(mktemp -d)"
export MYSQL_HOME="$MYSQL_LAB/install"
export MYSQL_DATA="$MYSQL_LAB/data"
export MYSQL_SOCKET="$MYSQL_LAB/mysql.sock"
mkdir -p "$MYSQL_DATA"
printf '%s\n' "$MYSQL_LAB"
```

在另一个终端调试前，将同一个 `MYSQL_LAB` 路径重新赋值，并设置相同的 `MYSQL_HOME` 和 `MYSQL_SOCKET`。不要复用已有的 MySQL 安装目录、套接字或数据目录。

## 构建带调试信息的服务端

下面将源码和构建目录分离，并安装到刚才创建的测试目录。首次配置若提示缺少依赖或版本不匹配，按错误信息和[官方构建说明](https://dev.mysql.com/doc/refman/8.4/en/installing-source-distribution.html)处理，再继续执行。

```sh
cmake -S "$MYSQL_SOURCE" -B "$MYSQL_LAB/build" \
  -DWITH_DEBUG=1 \
  -DCMAKE_INSTALL_PREFIX="$MYSQL_HOME"
cmake --build "$MYSQL_LAB/build" --parallel 2
cmake --install "$MYSQL_LAB/build"
"$MYSQL_HOME/bin/mysqld" --version
```

`WITH_DEBUG=1` 启用调试构建，编译可能耗时并占用大量空间。具体依赖和 CMake 选项随版本及发行版变化，见 [MySQL 源码配置选项](https://dev.mysql.com/doc/refman/8.4/en/source-configuration-options.html)。

## 初始化一次测试数据目录

确认 `MYSQL_DATA` 是刚创建的空目录，再执行初始化。

```sh
"$MYSQL_HOME/bin/mysqld" --no-defaults --initialize-insecure \
  --basedir="$MYSQL_HOME" --datadir="$MYSQL_DATA"
```

`--initialize-insecure` 会创建初始无密码的本地 root 账户，只用于这个隔离实验。不要把它用于真实服务，也不要向外开放实例。初始化失败时检查错误日志和目录内容，确认原因后重新准备空测试目录，不要对已有数据目录反复初始化。参见[官方数据目录初始化说明](https://dev.mysql.com/doc/refman/8.4/en/data-directory-initialization.html)。

## 通过 GDB 启动服务

用 GDB 加载刚编译的 `mysqld`。以下命令仍在配置了上述变量的第一个终端执行。

```sh
gdb "$MYSQL_HOME/bin/mysqld"
```

在 GDB 提示符内输入。把尖括号占位符替换成前面输出的实际绝对路径。`--no-defaults` 放在服务端选项最前面，避免读入本机已有配置；`--skip-networking` 禁用 TCP 网络连接。

```text
set pagination off
set args --no-defaults --basedir=<安装目录> --datadir=<测试数据目录> --socket=<测试套接字路径> --skip-networking
info functions handle_connection
break handle_connection
run
```

如果 `info functions` 找不到该名称，先核对源码版本和符号是否完整；不要假定不同版本的函数入口相同。若存在多个同名符号，按 GDB 显示的文件和函数签名选择断点。进入断点后可先查看当前线程和调用栈。

```text
info threads
bt
continue
```

程序暂停在断点时，客户端可能一直等待。观察完后使用 `continue` 继续，避免把等待当作连接故障。

## 用另一个终端触发连接

等服务端完成启动，在第二个终端将 `MYSQL_LAB` 设置为第一个终端输出的目录，再运行以下命令。

```sh
export MYSQL_LAB=/path/to/the/printed/lab
export MYSQL_HOME="$MYSQL_LAB/install"
export MYSQL_SOCKET="$MYSQL_LAB/mysql.sock"
"$MYSQL_HOME/bin/mysql" --no-defaults --protocol=SOCKET \
  --socket="$MYSQL_SOCKET" -u root
```

进入客户端后执行。

```sql
SHOW DATABASES;
SELECT 1;
```

回到 GDB 查看断点是否命中和当前调用栈。连接入口断点用于观察连接处理，不能保证直接停在每条 SQL 的执行位置。要继续追踪 SQL，应根据对应版本源码选择解析或执行函数，使用 `info functions 关键词` 和源码搜索确认符号后再设置断点。

## 常见问题与收尾

| 现象 | 检查方向 |
| --- | --- |
| 无法加载符号 | 是否使用本次调试构建的 `mysqld`，构建配置是否开启调试信息 |
| 客户端无法连接 | 服务是否已启动、是否暂停在断点、两个终端的套接字路径是否一致 |
| 读取了意外配置 | `--no-defaults` 是否位于其他服务端选项之前 |
| 初始化失败 | 测试数据目录是否为空、依赖和文件权限是否满足要求 |
| 源码位置或函数不同 | 是否核对了实际 MySQL 版本及对应源码 |

结束时先退出客户端，在 GDB 中结束被调试的测试进程并退出。确认测试目录中没有需要保留的数据后，再按本机习惯清理该目录。原笔记的 `static_cast` 和 `[[maybe_unused]]` 属于通用 C++ 知识，独立放在 C++ 资料中更容易查找；下行转换仍需保证对象真实类型匹配，不能仅凭 `static_cast` 获得运行时类型检查。

## 参考资料

- [MySQL 源码构建前提](https://dev.mysql.com/doc/refman/8.4/en/source-installation-prerequisites.html)
- [MySQL 源码构建说明](https://dev.mysql.com/doc/refman/8.4/en/installing-source-distribution.html)
- [MySQL 数据目录初始化](https://dev.mysql.com/doc/refman/8.4/en/data-directory-initialization.html)
- [GDB 断点说明](https://sourceware.org/gdb/current/onlinedocs/gdb.html/Set-Breaks.html)
- [MySQL 8.x 源码调试参考](https://www.eversql.com/why-and-how-build-debug-mysql-from-source-code/) #todo
- [MySQL 服务端配置问题](https://www.cnblogs.com/qiumingcheng/p/11191759.html) #todo
- [MySQL 密码设置参考](https://cloud.tencent.com/developer/article/1403537) #todo
- [配置文件权限问题](https://blog.csdn.net/a1010256340/article/details/77530131) #todo
- [WSL2 安装和连接 MySQL](https://mysteriouspreserve.com/blog/2022/11/06/WSL2-MySQL/) #todo
- [Visual Studio 调试 MySQL 参考](https://www.cnblogs.com/huangxincheng/p/13084736.html) #todo
