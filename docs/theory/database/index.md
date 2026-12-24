---
title: 数据库原理
sidebar_position: 0
description: 数据库底层机制与 MySQL、InnoDB 的实现原理。
date: 2026-11-26
update_date: 2026-11-26
draft: false
author: JackyLee
tags:
  - 数据库
categories:
  - 计算机科学
comment: true
---

这里集中整理数据库底层机制，以及 MySQL、InnoDB 对这些机制的具体实现。安装、命令和密码恢复等操作仍放在[MySQL 工具条目](docs/app/database/mysql/index.md)；SQL 语法放在[语言 / SQL](docs/lang/sql/sql.md)。

## 索引与查询

- [B+ 树](docs/theory/data-structures/b-plus-tree-concept.md)：通用数据结构。
- [MySQL 与 InnoDB 原理](docs/theory/database/mysql-innodb.md)：索引、事务、并发控制、日志及查询行为。
- [MySQL filesort](docs/theory/database/mysql-filesort.md)：排序机制、执行计划和索引顺序。

后续新增跨产品通用的存储、事务、查询执行和故障恢复原理时，优先在本目录建立独立条目；产品实现也放在本目录，并在标题中注明产品或引擎。
