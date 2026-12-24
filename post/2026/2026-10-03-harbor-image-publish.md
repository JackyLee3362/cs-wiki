---
title: Harbor：私有镜像推送与验证
description: 使用项目机器人账户发布镜像，并在另一台客户端验证拉取。
date: 2026-10-03
update_date:
  - 2026-10-03
  - 2026-10-09
  - 2026-12-24
draft: false
author: JackyLee
tags: [Harbor, Docker, 容器, 镜像仓库]
---

团队需要把构建好的镜像交给其他机器使用时，可以先推送到 Harbor，再从目标机器拉取。下面以一个私有项目为例，完成账户配置、镜像推送和拉取验证。

Harbor 提供项目权限、复制、保留策略和扫描集成等功能。它负责存储和分发镜像，不负责构建镜像或运行容器。其他仓库的选择见[容器镜像仓库对比](docs/app/container/compare-container-registry.md)。

示例参考 Harbor 2.14 文档，假设 Harbor 已安装并启用 HTTPS，客户端已安装 Docker，仓库域名能够解析，Docker daemon 信任证书。本文未连接实际 Harbor 验证。

## 创建项目和账户

在 Harbor 中创建私有项目 `demo`。为发布创建项目机器人账户，授予 Push Repository 和 Pull Repository 权限并设置有效期。将账户密钥安全交给发布人员或 CI，不要写入仓库。

为只负责下载的客户端另外创建仅有 Pull Repository 权限的账户。具体操作和权限名称以部署版本的[项目机器人账户文档](https://goharbor.io/docs/2.14.0/working-with-projects/project-configuration/create-robot-accounts/)为准。

镜像地址采用 `仓库域名/项目/镜像:标签`。下面的 `registry.example.com`、`demo` 和账户名都是占位值，需要替换成实际信息。

## 构建并推送

在包含 Dockerfile 的应用目录构建镜像，使用发布账户登录，按项目路径标记后推送。

```sh
docker build -t app:1.0 .
docker login registry.example.com -u '<robot-account>'
docker tag app:1.0 registry.example.com/demo/app:1.0
docker push registry.example.com/demo/app:1.0
```

将 `<robot-account>` 替换成 Harbor 显示的完整账户名，在提示时输入密钥。命令里的单引号避免账户名中的 `$` 被 shell 展开。Docker 可能将登录凭据保存在本机凭据存储或配置中，使用共享机器时需注意清理。

记录推送结果或 Harbor 页面显示的 digest，供后续核对。详见[官方镜像推拉说明](https://goharbor.io/docs/2.14.0/working-with-projects/working-with-images/pulling-pushing-images/)。

## 在另一台机器验证

在另一台受信任的 Docker 客户端使用独立只读账户登录，再拉取刚发布的标签。

```sh
docker login registry.example.com -u '<pull-only-account>'
docker pull registry.example.com/demo/app:1.0
docker image inspect registry.example.com/demo/app:1.0 --format '{{json .RepoDigests}}'
```

输入只读账户密钥后，确认拉取成功，并将显示的 digest 与发布记录核对。不同平台或多架构镜像的 digest 可能对应不同层级，核对时应比较同一清单的 digest。

标签可以被重新指向。部署需要固定内容时，使用 Harbor 中确认的实际 digest，替换下面的占位值。

```sh
docker pull 'registry.example.com/demo/app@sha256:<digest>'
```

仅凭本机已有镜像不能证明远端可拉取。使用另一台已配置证书和网络的客户端验证，并结合部署平台检查其实际使用的镜像。

## 常见失败怎么查

| 现象 | 先检查什么 |
| --- | --- |
| 证书不受信任 | 域名、完整证书链和 Docker daemon 的 CA 配置。不要把不安全仓库作为长期解决方案 |
| 登录成功但不能推送 | 项目是否存在、镜像路径是否包含项目名、机器人账户是否有推送权限 |
| 不能拉取私有镜像 | 当前客户端是否使用正确账户，账户是否有该项目的拉取权限 |
| 标签无法覆盖 | 项目是否配置了不可变标签规则。可发布新版本标签，再按团队流程处理 |
| 按 digest 拉取失败 | 仓库路径和 digest 是否属于同一制品，该制品是否仍被保留 |

## 清理和恢复时要留意

删除标签不代表磁盘空间立即释放。空间回收与制品引用和垃圾回收有关，执行清理前先检查仍需部署或回滚的版本。备份也不能只关注镜像文件，还要覆盖数据库、配置和恢复所需的密钥，并按部署环境验证恢复流程。

## 参考资料

- [Harbor 官网](https://goharbor.io/)
- [Harbor 源码](https://github.com/goharbor/harbor)
- [Harbor 文档](https://goharbor.io/docs/)
- [镜像推送和拉取](https://goharbor.io/docs/2.14.0/working-with-projects/working-with-images/pulling-pushing-images/)
- [项目机器人账户](https://goharbor.io/docs/2.14.0/working-with-projects/project-configuration/create-robot-accounts/)
- [垃圾回收](https://goharbor.io/docs/2.14.0/administration/garbage-collection/)
