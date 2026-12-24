---
title: 技术文档绘图工具对比与选择
description: 用订单通知的例子，分别用 Mermaid 画时序图、PlantUML 画类图、D2 画架构图，比较三种工具的写作、排版和发布方式。
date: 2025-08-26
update_date:
  - 2025-08-26
  - 2025-10-11
  - 2025-12-30
  - 2026-02-14
  - 2026-09-01
  - 2026-10-09
  - 2026-12-24
draft: false
author: JackyLee
tags: [技术文档, 绘图, 技术选型]
---

用户已经看到「下单成功」，确认邮件却过了一分钟才到。接手项目的同事问，订单服务到底在哪一步发邮件？

如果文档里只有一张「订单服务 → 消息队列 → 通知服务」的图，你能看出消息经过哪些系统，却很难判断用户在等哪一步。这个例子里，我会先画一张时序图，把接口返回的位置标出来。

## 先选图，再选工具

[UML](https://www.omg.org/spec/UML/) 是统一建模语言，约定了时序图、类图等图形如何表达系统行为和结构。Mermaid、PlantUML 和 D2 都能把文本转换成图，能画的图也有重叠。例如 [Mermaid 可以画类图](https://mermaid.js.org/syntax/classDiagram.html)，[PlantUML 也能画时序图](https://plantuml.com/zh/sequence-diagram)。

| 读者想弄清什么 | 我会画什么 | 优先考虑 | 选用理由 |
| --- | --- | --- | --- |
| 用户什么时候收到响应 | 时序图 | Mermaid | 可以直接在支持它的 Markdown 页面里预览 |
| 新增短信通知要改哪些类 | 类图 | PlantUML | 能明确区分接口实现、继承和依赖 |
| 哪些组件属于同一个服务 | 架构图 | D2 | 可以嵌套分组，调整自动布局 |

下面用同一套订单通知系统，把这三个问题分开画。

## Mermaid 画出等待的边界

假设订单服务等到消息入队后就返回，通知服务随后取出消息、发送邮件。下面是一次可能的执行顺序。

```mermaid
sequenceDiagram
    participant U as 用户
    participant O as 订单服务
    participant Q as 消息队列
    participant N as 通知服务
    U->>O: 提交订单
    O->>Q: 发布订单已创建事件
    Q-->>O: 已入队
    O-->>U: 下单成功
    N->>Q: 拉取消息
    Q-->>N: 订单已创建事件
    N->>U: 发送确认邮件
```

关键在「下单成功」这条返回消息。接口等到了入队确认，发信耗时没有算进这次请求。实际运行中，通知服务也可能更早取到消息。要排查那一分钟花在哪里，还得核对入队、消费和发信的时间戳。

本站使用的 [Hextra 支持 Mermaid](https://imfing.github.io/hextra/docs/guide/diagrams/)。把[时序图源码](https://mermaid.js.org/syntax/sequenceDiagram.html)写进标记为 `mermaid` 的代码块，改文档时就能一起改图。

## PlantUML 画出代码里的关系

假如现在要加短信通知，我更想知道消费消息的代码是否直接调用了邮件实现。把下面的内容保存为 `notify.puml`。

```plantuml
@startuml
class OrderConsumer
interface Notifier {
  +send(orderId)
}
class EmailNotifier
class SmsNotifier
OrderConsumer ..> Notifier : uses
Notifier <|.. EmailNotifier
Notifier <|.. SmsNotifier
@enduml
```

![通知服务的类图](images/notify.svg)

按 [PlantUML 类图语法](https://plantuml.com/zh/class-diagram)，虚线箭头 `..>` 表示依赖，带空心三角的虚线 `<|..` 表示实现，三角指向接口。图里消费者只依赖 `Notifier`。如果每次只选一个通知渠道，增加短信实现后，可以在组装对象时决定用哪一个。

## D2 画出服务边界

讨论部署时，邮件和短信到底是两个独立服务，还是同一服务里的两个模块？用 [D2 的容器语法](https://d2lang.com/tour/containers/)把它们放进同一组，边界就清楚了。将下图源码保存为 `notify.d2`。

```d2
direction: right
orders: 订单服务
queue: 消息队列
notify: 通知服务 {
  consumer: 消息消费者
  email: 邮件模块
  sms: 短信模块
  consumer -> email
  consumer -> sms
}
orders -> queue: 发布事件
queue -> notify.consumer: 事件流向
```

![Dagre 布局下的订单通知架构](images/notify-dagre.svg)

这里的箭头表示数据流向。通知服务主动拉取消息，所以时序图里发起请求的箭头恰好反过来。给连线加上「事件流向」，读者就能分清这两层含义。

## 怎么发布和维护

安装 [PlantUML 命令行工具](https://plantuml.com/command-line)和 [D2](https://d2lang.com/tour/intro/) 后，可以在源文件所在目录导出 SVG。用不同布局生成两份架构图，对比哪一份的连线更容易读。

```sh
plantuml -tsvg notify.puml
d2 --layout dagre notify.d2 notify-dagre.svg
d2 --layout elk notify.d2 notify-elk.svg
```

![同一份架构图使用 ELK 布局](images/notify-elk.svg)

Dagre 和 ELK 可以共用这份源码。想试试以直角布线为主的布局，还可以看 [TALA 的对比示例](https://www.d2lang.com/blog/tala-is-open-source/)。

我写日常笔记时会先看发布平台支持什么。能直接预览 Mermaid，简单流程就随正文维护。涉及多种类关系或复杂分组时，再引入 PlantUML 或 D2。需要跨平台发布，就把源码和导出的 SVG 放在一起，在 Markdown 中用相对路径引用图片。评审时看源码改了什么，发布前再看图里的字和线能不能读清。

如果要把队列积压量按分钟画成可交互的折线图，我会单独考虑 D3.js。那时要处理的是随时间变化的数据，和这三张设计图回答的问题不同。

## 延伸阅读

- 源码与示例有 [Mermaid](https://github.com/mermaid-js/mermaid)、[PlantUML](https://github.com/plantuml/plantuml)、[D2](https://github.com/d2lang/d2) 和 [D2 示例集](https://d2lang.com/examples/overview/)。
- 复习图形记法可看 [Mermaid 入门](https://zhuanlan.zhihu.com/p/627356428)。<!-- #todo -->
- 其他绘图场景可参考 [ProcessOn](https://www.processon.com/)、[论文插图](https://www.zhihu.com/question/21664179/answer/54632841)、[深度学习模型图](https://www.zhihu.com/question/317106629/answer/630155832)、[技术路线图](https://zhuanlan.zhihu.com/p/680927055)、[PHP Graphviz 接口](https://github.com/graphp/graphviz) 和 [YouPlot](https://github.com/red-data-tools/YouPlot)。<!-- #todo -->
