---
title: 个人密码管理工具对比与选择
description: 从换手机、家庭共享和备份恢复三个场景，比较 1Password、Bitwarden、KeePass 系列和自托管 Vaultwarden 的取舍。
date: 2025-03-14
update_date:
  - 2025-03-14
  - 2026-08-31
  - 2026-10-09
  - 2026-12-24
draft: false
author: JackyLee
tags: [密码管理, 信息安全, 技术选型]
comment: true
---

假设手机丢了，新手机上还没有登录邮箱。邮箱密码在密码库里，登录密码库又需要旧手机上的验证码。现在你打算先打开哪一个？

选个人密码管理工具时，我会先想清楚这件事。平时每天用的是自动填充，换设备时真正需要的是一条自己能走通的恢复路径。

## 先看谁来管密码库

| 方案 | 多设备怎么用 | 自己需要负责什么 |
| --- | --- | --- |
| 1Password | 用账号登录，按保险库共享 | 保管应急资料，设置共享范围 |
| Bitwarden 官方云 | 手机、电脑和浏览器扩展同步 | 保管主密码和两步登录恢复码 |
| KeePass / KeePassXC | 在不同设备上打开加密数据库 | 安排文件同步、处理冲突、保留历史副本 |
| Vaultwarden | 让 Bitwarden 客户端连接自己的服务 | 维护服务器、升级、备份和恢复 |

## 个人使用怎么选

### 希望装好就用

我会先试 [Bitwarden 官方云](https://bitwarden.com/pricing/)。个人免费版支持不限数量的密码和设备。可以先存一个测试账号，在电脑浏览器里修改密码，再到手机上试一次自动填充。这一步就能看出日常操作是否顺手。

如果经常和家人共用账号，我还会试 [1Password 的共享保险库](https://support.1password.com/create-share-vaults/)。比如把家庭宽带和影音服务的登录信息放进共享库，个人邮箱留在私人库。换了宽带密码，只需要更新共享的那一条，家人各自用自己的账号访问。

### 想把数据放在自己手里

[KeePass](https://keepass.info/) 和 [KeePassXC](https://github.com/keepassxreboot/keepassxc) 可以把密码保存在本地加密数据库里。只用一台电脑时，定期把数据库备份到另一台设备就能起步。

多台设备一起用时，先试试两台电脑离线修改同一份数据库后会发生什么。同步工具可能留下两份互相冲突的文件。确认合并结果之前，保留两份副本，别急着用时间较新的文件覆盖另一份。

### 想自己部署同步服务

[Vaultwarden](https://github.com/dani-garcia/vaultwarden) 是独立社区维护的非官方服务端，兼容 Bitwarden 客户端。手机和浏览器仍然用 Bitwarden，登录时把服务器地址设成自己的域名。

[用 Docker Compose 启动服务](https://github.com/dani-garcia/vaultwarden/wiki/Using-Docker-Compose)只是第一步。以 SQLite 部署为例，附件单独存放，只备份数据库会漏掉附件。按[项目备份指南](https://github.com/dani-garcia/vaultwarden/wiki/Backing-up-your-vault)准备副本后，最好在隔离环境恢复一次，确认既能打开测试条目，也能下载附件。

## 迁移前先做一次换机演练

1. 保留旧设备的登录状态，用另一台可信设备尝试登录。检查需要哪些材料，哪些只有旧手机上才有。
2. 使用 1Password 时，按官方说明保存[应急资料包](https://support.1password.com/emergency-kit/)。使用 Bitwarden 两步登录时，单独保管[恢复码](https://bitwarden.com/help/two-step-recovery-code/)。用恢复码解除两步登录时仍需主密码。
3. 把应急资料妥善保存在密码库之外，确保手机和电脑同时不可用时也能取到。

对我来说，个人多设备使用优先考虑 Bitwarden 官方云，家庭共享会试 1Password。愿意自己管一份数据库文件就选 KeePassXC，愿意长期维护一台服务器再考虑 Vaultwarden。

## 延伸阅读

- [LastPass 命令行工具](https://github.com/lastpass/lastpass-cli) #todo
- [原笔记中的工具对比截图（2025 年 3 月）](https://assets-1302294329.cos.ap-shanghai.myqcloud.com/2025/md/20250314131944-2025-03-14.png) #todo
