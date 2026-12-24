---
title: Docker Compose 显示服务已启动，为什么网页还是打不开？
description: 用 Caddy 反向代理 Nginx 复现一次 502，从容器日志和网络成员定位服务名解析失败，再验证修复结果。
date: 2026-08-26
update_date:
  - 2026-08-26
  - 2026-08-27
  - 2026-08-30
  - 2026-12-24
draft: false
author: JackyLee
tags: [Docker, Docker Compose, Caddy, 故障排查]
---

`docker compose up -d` 没有报错，`docker compose ps` 里两个服务都是 `Up`。打开网页，迎面却是 `502 Bad Gateway`。

这个状态码能帮我们缩小范围。浏览器已经收到了 HTTP 响应，接下来要确认请求到了哪个服务，以及它能否访问上游。[容器处于运行状态](https://docs.docker.com/compose/how-tos/startup-order/)只能说明容器里的主进程还活着。

## 先造一个能稳定复现的故障

准备一台安装了 Docker 和 Compose V2 的测试机，确认本机 18080 端口空闲。在一个新的空目录里创建 `compose.yaml`，后面的命令都在这个目录执行。

```yaml
services:
  gateway:
    image: caddy:2-alpine
    command: ["caddy", "reverse-proxy", "--from", ":8080", "--to", "app:80"]
    ports:
      - "127.0.0.1:18080:8080"
    networks: [front]

  app:
    image: nginx:alpine
    networks: [back]

networks:
  front: {}
  back: {}
```

这里用 [Caddy 的反向代理命令](https://caddyserver.com/docs/command-line#caddy-reverse-proxy)接收请求，后端只提供 Nginx 默认欢迎页。请求从宿主机的 18080 端口进入 Caddy 的 8080 端口，再由 Caddy 访问 `app:80`。

```sh
docker compose config -q
docker compose up -d
docker compose ps
curl -i http://127.0.0.1:18080/
```

等两个服务启动后再请求一次，预期仍然返回 502。配置文件语法正确，问题藏在两个服务各自加入的网络里。

## 顺着请求走一遍

### 1. 确认是哪一步失败

```sh
docker compose logs --since 5m --tail 50 gateway app
```

在 [Compose 日志](https://docs.docker.com/reference/cli/docker/compose/logs/)里找刚才那次请求。只看一个已知容器，也可以用 `docker logs --tail 50 容器名`。本例重点看 Caddy 日志中是否出现 `lookup app` 及解析失败信息。

| 现象 | 下一步 |
| --- | --- |
| 宿主机连接 18080 被拒绝 | 核对端口映射和 Caddy 是否正在监听 |
| Caddy 无法解析 `app` | 核对服务名和双方网络 |
| 已解析出地址，但连接被拒绝 | 核对上游端口、监听地址和应用是否就绪 |
| Nginx 记录请求并返回 404 | 核对请求路径和站点根目录 |

### 2. 在代理容器里请求上游

```sh
docker compose exec gateway wget -S -O - http://app:80/
```

这条命令借用 Caddy Alpine 镜像里的 `wget`，从代理实际所在的网络发起请求。也可以用 [docker compose exec](https://docs.docker.com/reference/cli/docker/compose/exec/) 进入容器，例如 `docker compose exec gateway sh`。精简镜像未必提供这些工具，遇到 `command not found` 先确认工具是否存在。

注意，在 `gateway` 里访问 `localhost` 指向代理容器自身。这里需要填写后端服务名和**容器端口**，给 Nginx 再发布一个宿主机端口也解决不了服务名解析问题。

### 3. 比较两个容器加入的网络

```sh
docker inspect --format '{{.Name}} {{json .NetworkSettings.Networks}}' \
  "$(docker compose ps -q gateway)" "$(docker compose ps -q app)"
```

查看输出中的网络名。按上面的配置，代理只在 `<项目名>_front`，后端只在 `<项目名>_back`，两者没有交集。[Compose 的服务名解析](https://docs.docker.com/compose/how-tos/networking/)依赖共享网络。

如果故障刚好发生在升级之后，还可以查询运行中容器所用镜像的版本标签。

```sh
image_id=$(docker inspect -f '{{.Image}}' "$(docker compose ps -q app)")
docker image inspect -f '{{with .Config.Labels}}{{index . "org.opencontainers.image.version"}}{{end}}' "$image_id"
```

这个标签由镜像作者提供，可能为空。排查时把镜像 ID 一起记下来。

## 让 Caddy 加入后端网络

只把 `gateway` 下的 `networks: [front]` 改成 `networks: [front, back]`，其他配置保持不变。重新应用配置并检查两段请求。

```sh
docker compose config -q
docker compose up -d
docker compose exec gateway wget -S -O - http://app:80/
curl -i http://127.0.0.1:18080/
```

预期两次都返回 200，响应正文能看到 Nginx 欢迎页。这里要用 `up -d` 让 Compose 应用新的网络配置，单独执行 [restart](https://docs.docker.com/reference/cli/docker/compose/restart/) 不会加载配置变更。

演练结束后在测试目录执行 `docker compose down`。注意 [down -v](https://docs.docker.com/reference/cli/docker/compose/down/) 还会删除项目声明的命名卷和容器附带的匿名卷，排查网络时不要顺手加上这个选项。

## 如果两个服务分属不同的 Compose 项目

比如服务器上只部署了一套 Caddy，应用各有自己的 Compose 文件。即使两个文件都写了 `networks: [back]`，默认也会得到带有不同项目前缀的网络。

可以先用 `docker network ls` 检查已有网络，需要时用 `docker network create web-shared` 创建专用网络。在两个项目中分别合并下面的配置，把示例服务名替换成各自的代理或应用服务名。

```yaml
services:
  gateway:
    networks: [default, web-shared]

networks:
  web-shared:
    external: true
```

这里假设服务原先使用默认网络。已经有自定义网络时，保留原列表并追加 `web-shared`。只让代理和需要对外提供服务的应用接入，数据库继续留在应用自己的网络。

分别在两个项目里执行 `docker compose up -d`，再用 [docker network inspect](https://docs.docker.com/reference/cli/docker/network/inspect/) 检查成员。

```sh
docker network inspect web-shared --format '{{json .Containers}}'
```

如果结果是 `{}`，说明网络虽然存在，却没有容器加入。看到代理和后端都在成员列表里之后，再从代理容器访问后端服务名，最后回到浏览器验证整条路径。

## 相关资料

- [Docker 入门](docs/app/container/docker/docker.md) · [Caddy](docs/app/network/caddy.md)
- [Docker Compose 示例集](https://github.com/docker/awesome-compose)
