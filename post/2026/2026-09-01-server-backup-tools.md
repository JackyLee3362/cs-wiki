---
title: 服务器备份工具对比与选择
description: 对比 restic、Borg、Duplicati、GoBackup 和 Backrest，根据备份内容、存储位置和管理方式选择个人服务器的备份工具。
date: 2026-09-01
update_date:
  - 2026-09-05
  - 2026-12-24
draft: false
author: JackyLee
tags: [服务器, 备份]
comment: true
---

对于个人服务器，通常需要备份的数据包括应用配置、数据库、用户上传的文件以及一些持久化数据。

备份工具的选择主要取决于三个问题。

- 备份什么数据？
- 备份到哪里？
- 如何恢复历史数据？

## 常见备份工具

### restic

一款使用 Go 编写的开源备份工具，支持加密、去重和快照管理，可以将数据备份到本地磁盘、SFTP、S3 等存储后端。

命令行简洁，适合配合 Shell 和定时任务使用。

[官网](https://restic.net/) · [GitHub](https://github.com/restic/restic) · [使用教程](docs/app/backup/restic.md)

### Borg

一款专注于数据去重、压缩和加密的备份工具，适合 Linux 服务器之间通过 SSH 进行备份。

如果已经拥有一台独立的备份服务器，Borg 是值得考虑的选择。

[官网](https://www.borgbackup.org/) · [GitHub](https://github.com/borgbackup/borg)

### Duplicati

提供 Web 管理界面的备份工具，内置定时任务、加密、压缩和版本保留策略，支持多种云存储服务。

适合希望通过图形界面管理备份任务的用户。

[官网](https://www.duplicati.com/) · [GitHub](https://github.com/duplicati/duplicati)

### GoBackup

面向服务器和数据库的自动化备份工具，通过配置文件定义备份任务，支持 MySQL、PostgreSQL、Redis 等数据库。

对于主要需求是定期导出数据库并上传至远程存储的场景，GoBackup 比较方便。

[官方文档](https://gobackup.github.io/) · [GitHub](https://github.com/gobackup/gobackup)

### Backrest

基于 restic 构建的 Web 管理工具，提供备份计划、快照浏览、恢复和仓库维护等功能。

如果喜欢 restic 的备份能力，同时希望拥有图形化管理界面，可以选择 Backrest。

[GitHub](https://github.com/garethgeorge/backrest)

## 如何选择

| 工具      | 核心特点             | 适用场景             |
| --------- | -------------------- | -------------------- |
| restic    | 轻量、存储后端丰富   | 通用服务器备份       |
| Borg      | 去重、压缩、SSH 备份 | 自建备份服务器       |
| Duplicati | 图形化管理           | 偏好 Web 界面的用户  |
| GoBackup  | 数据库导出与自动化   | 数据库备份           |
| Backrest  | restic 可视化管理    | 希望简化 restic 运维 |

对于个人服务器，我会优先考虑 **restic**，需要可视化管理时搭配 **Backrest**。如果主要备份对象是数据库，则可以考虑 GoBackup。

此外，[rclone](docs/app/backup/rclone.md)、[Syncthing](docs/app/backup/syncthing.md) 等文件同步工具也可以参与备份流程，但需要额外关注历史版本的保留，避免误删除操作同步到备份端。

## 参考资料

- [开源备份工具清单](https://github.com/oz123/moc-backup) #todo
- [个人数据低成本自动化备份方案](https://www.zair.top/post/low-cost-automated-backup-solution-for-personal-data/) #todo
- [照片、影视、笔记、代码的备份与同步实践](https://www.bilibili.com/video/BV1PqjGzeE1a) #todo
- [FreeFileSync 源码镜像](https://github.com/hkneptune/FreeFileSync) #todo
