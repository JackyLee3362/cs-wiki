---
title: 个人网盘工具对比与选择
description: 从多台电脑同步资料、手机应用接入 WebDAV 和家人共享文件三个场景，比较现成云盘、自建 Nextcloud、Seafile 和轻量文件服务。
date: 2025-04-27
update_date:
  - 2025-04-27
  - 2025-11-01
  - 2026-08-29
  - 2026-09-02
  - 2026-10-04
  - 2026-10-09
  - 2026-12-24
draft: false
author: JackyLee
tags: [个人网盘, 文件同步, 技术选型]
comment: true
---

一次旅行结束，手机上有几张发票，电脑里有一份开销表，家里的硬盘上还有几十 GB 的视频。把这些文件都放进网盘，接下来会遇到三个问题。

- 出门没网，笔记本还能打开开销表吗？
- 手机里的记账应用能把附件直接存进去吗？
- 家人想下载视频，需要装客户端、注册账号吗？

我会先拿这三个问题筛选工具。开销表需要离线副本，附件需要应用能接入，视频只要方便分享。把它们放在同一块硬盘上，也可以用不同的方式访问。

## 先看最常做的操作

| 日常需求 | 优先试用 | 试用时重点检查 |
| --- | --- | --- |
| 手机上存文件，电脑上接着改 | Dropbox、坚果云等现成云盘 | 离线可用范围、冲突处理、历史版本 |
| 记账或笔记应用指定了 WebDAV | 支持 WebDAV 的云盘或 Nextcloud | 应用授权、附件大小、同步频率 |
| 家人各有账号，还要发链接给亲友 | Nextcloud | 共享权限、链接有效期 |
| 两台电脑长期同步几个工作目录 | Seafile | 资料库划分、已有目录合并 |
| 临时让家人从局域网下载视频 | Dufs | 共享目录范围、读写权限 |

## 现成云盘和 WebDAV 怎么搭配

如果平时主要用两台电脑写文档，我会先试现成云盘。选一个常用文件夹设为离线可用，断网后打开、修改，再联网观察另一台电脑能否收到更新。

还要分清两种容易弄混的操作。节省本地空间时，希望文件留在云端。排除构建缓存时，希望文件只留在本机。例如 [Dropbox 的忽略规则](https://help.dropbox.com/zh-cn/sync/ignored-files)适用于后一种情况。

[WebDAV](https://www.rfc-editor.org/rfc/rfc4918.html) 是应用通过 HTTP 读写远程文件的协议。记账应用的设置里如果有 WebDAV 选项，可以先检查已有网盘能否接入。以[坚果云](https://help.jianguoyun.com/?p=2064)为例，按说明开通第三方应用授权，在应用里填写服务地址、账号和应用密码，再上传一张测试发票。

能列出远程文件，只说明连接成功。应用会不会自动上传、断网后有没有本地副本、两边同时修改会怎样，还得看客户端。

## 自建网盘怎么选

### Nextcloud 适合按人分配权限

我会给家庭成员各建一个账号，共同维护旅行资料夹。给同行的朋友发一个只读链接，让他们下载视频。需要收集其他人拍的照片时，另建一个只允许上传的入口，避免把整个相册开放出去。

这些方式可以参考 [Nextcloud 共享设置](https://docs.nextcloud.com/server/latest/user_manual/en/files/sharing.html)。它也提供 [WebDAV 接口](https://docs.nextcloud.com/server/latest/user_manual/en/files/access_webdav.html)，已有的第三方应用可以继续使用。

### Seafile 适合围绕资料库安排同步

如果主要需求是同步目录，我会把日常文档和旅行视频分成两个[资料库](https://www.seafile.com/home/)。笔记本只同步日常文档，家里的电脑再同步视频，避免出差前才发现磁盘空间不够。

迁移旧资料时尤其要留意同名文件。[Seafile 的已有文件夹同步说明](https://help.seafile.com/syncing_client/syncing_existing_folders/)提到，本地和远端的文件会合并，内容不同的同名文件可能产生冲突副本。先用小目录试一次，确认哪份内容该保留。

### 只分享一个目录可以用 Dufs

如果家人已经连上家里的局域网，只想把旅行视频下载到电脑，我会用 [Dufs](https://github.com/sigoden/dufs) 临时提供一个只读目录。把要分享的文件单独放好，确认浏览器只能看到这些文件，传完就关闭服务。

## 搬家前试一次恢复

自建前先读一遍 [Nextcloud 备份说明](https://docs.nextcloud.com/server/latest/admin_manual/maintenance/backup.html)或 [Seafile 恢复指南](https://manual.seafile.com/latest/administration/backup_recovery/)。除了文件本身，还要考虑数据库和配置。若暂时不想维护这些，我会继续用现成云盘。

最后，在测试目录里故意删掉一份开销表，等另一台电脑也同步删除后，再试着把昨天的版本找回来。能完成这一步，再决定哪些资料可以放心迁入，以及哪些需要[额外备份](post/2026/2026-09-01-server-backup-tools.md)。

## 延伸阅读

- [Nextcloud 源码](https://github.com/nextcloud/server)、[Docker Compose 示例](https://github.com/nextcloud/docker#running-this-image-with-docker-compose)和 [All-in-One 部署配置](https://github.com/nextcloud/all-in-one/blob/main/compose.yaml)
- 其他自托管方案可参考 [ownCloud](https://github.com/owncloud/core) 和 [Cloudreve](https://github.com/cloudreve/Cloudreve)。
