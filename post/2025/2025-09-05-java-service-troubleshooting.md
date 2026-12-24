---
title: Java 服务变慢了，如何用 JDK 自带工具排查？
description: 从三行 jstat 采样和一次锁竞争实验入手，判断该看 GC、查线程栈，还是进一步分析堆内存。
date: 2025-09-05
update_date:
  - 2025-09-05
  - 2025-09-29
  - 2025-11-03
  - 2026-12-24
draft: false
author: JackyLee
tags: [Java, JVM, 性能排查]
---

接口平时只要 100 毫秒，今天却要两三秒。打开终端一看，JVM 已经发生了 4 次 Full GC。要不要先把堆调大？

我会先问这 4 次回收发生在什么时候。**排查耗时问题，先让采样覆盖慢请求发生的那段时间。** 记下具体接口、异常时段和实例，最好能找到同一时段表现正常的实例做对照。

## 1. 找到处理慢请求的进程

以下以 JDK 21 HotSpot、平台线程和 Unix Shell 为例。在目标 JVM 所在的机器上，用启动它的用户和用户组执行命令。容器部署时，先确认工具和目标进程能看到同一套进程号。

```sh
jps -l
```

根据主类或 JAR 名称核对实例。多份进程同名时，再用部署信息确认 PID。把下面的示例值换成实际进程号。

```sh
pid=12345
jcmd "$pid" VM.version
jcmd "$pid" VM.flags
```

重点看最大堆大小和垃圾收集器，核对慢实例与正常实例有无差异。 `jinfo -flags` 也能查参数。如果习惯用 `jmap` 查看堆信息，JDK 21 可以先用 `jcmd "$pid" GC.heap_info`。具体支持哪些命令，以 `jcmd "$pid" help` 为准。

## 2. 看 GC 在这段时间内增加了多少

```sh
jstat -gc "$pid" 5000 10
```

每隔 5 秒取样，共 10 次。下面截取原笔记中的前三行，只保留这次判断用到的列。不同 JDK 和收集器的输出可能有差异，按[列名](https://docs.oracle.com/en/java/javase/21/docs/specs/man/jstat.html)读取。

| 相对时间 | 伊甸区已用 EU（KB） | 老年代已用 OU（KB） | 年轻代回收 YGC | 完整回收 FGC | 累计回收时间 GCT（秒） |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 秒 | 536376.5 | 95038.1 | 20 | 4 | 0.692 |
| 5 秒 | 541148.3 | 95038.1 | 20 | 4 | 0.692 |
| 10 秒 | 596549.3 | 95038.1 | 20 | 4 | 0.692 |

这 10 秒内，EU 增加了约 59 MiB，OU 没变。两项回收次数和累计回收时间都没有增加。第一行就有 4 次 Full GC，后两行仍然是 4 次。

如果请求在这段时间内持续变慢，这组数据没有提供 GC 导致延迟的证据。仅凭 EU 上升也无法判断内存泄漏。接下来我会抓线程栈。反过来，如果 GCT 快速增加，就对照 GC 日志里的停顿起止时间和请求日志，看两者是否重叠。

## 3. 连抓三次线程栈，找反复出现的等待

[Thread.print](https://docs.oracle.com/en/java/javase/21/docs/specs/man/jcmd.html) 的开销与线程数有关。先确认实例能承受采样，输出保存在仅自己可读的临时目录里。

```sh
out=$(mktemp -d) || exit 1
for i in 1 2 3; do
  jcmd "$pid" Thread.print -l > "$out/threads-$i.txt" || break
  if [ "$i" -lt 3 ]; then sleep 3; fi
done
printf '%s\n' "$out"
```

也可以用 `jstack -l "$pid"` 查看平台线程。我在本机用 OpenJDK 21.0.6 做了一个独立实验，让主线程持有一把锁并休眠，同时启动三个工作线程去争用这把锁。三次采样里，`worker-0` 都停在同一行。

```text
java.lang.Thread.State: BLOCKED (on object monitor)
    at Probe.lambda$main$0(Probe.java:5)
    - waiting to lock <0x0000000128f14448> (a java.lang.Object)
```

在**同一份线程栈**中搜索锁地址，找带有 `- locked` 的线程，顺着它的调用栈往上看。在这个实验里，工作线程要等主线程退出同步块才能继续。实际服务里，如果持锁线程正在访问远端接口，就该查这次调用的耗时，以及能否把它移到锁外。

[线程状态](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Thread.State.html)还要结合业务栈看。空闲线程池里出现 `WAITING` 很常见。请求线程反复停在获取数据库连接的位置，才值得去核对连接池等待数和慢 SQL。

## 4. 什么时候值得做堆转储

如果多轮回收后老年代占用的低点持续抬高，且流量相近，才考虑进一步查哪些对象被长期持有。先查看目标 JVM 的帮助。

```sh
jcmd "$pid" help GC.heap_dump
```

JDK 21 的 [GC.heap_dump](https://docs.oracle.com/en/java/javase/21/docs/specs/man/jcmd.html) 默认会请求一次 Full GC，可能造成明显停顿和大量磁盘写入。优先选择已摘流量的实例，确认目标目录可写、空间充足、访问受限后再执行。堆文件可能含密码和用户数据，分析完按规定清理。

```sh
jcmd "$pid" GC.heap_dump "$out/heap-$pid.hprof"
```

用 [Eclipse MAT](https://eclipse.dev/mat/) 查看哪些对象保留了大块内存，再沿引用链追到持有者。回到开头那三行采样，我会先把时间用在线程栈和慢请求日志上。

## 延伸阅读

- [jps 命令手册](https://docs.oracle.com/en/java/javase/21/docs/specs/man/jps.html) · [jstack 命令参考](https://docs.oracle.com/en/java/javase/21/docs/specs/man/jstack.html)
- [使用 JDK 自带工具进行 JVM 内存分析之旅](https://cloud.tencent.com/developer/article/2410627)
