---
title: 如何把支付宝和微信账单导入 Beancount？
description: 用三笔虚构交易演示支付宝 CSV、微信 XLSX 的本地转换，检查分类、漏单和重复记账。
date: 2025-04-20
update_date:
  - 2025-04-20
  - 2026-09-13
  - 2026-12-24
draft: false
author: JackyLee
tags: [Beancount, 记账, 命令行]
---

支付宝吃面花了 18 元，微信又花了 12 元，另外收到 50 元稿费。把这三笔账导入 Beancount，应该看到餐饮支出 30 元、稿费收入 50 元，两个钱包合计增加 20 元。

我用这三笔虚构交易做了次测试。第一次微信账单转换成功，生成的文件里却只有账户声明，一笔交易也没有。**先拿几笔能手算的账跑通流程，再处理整月账单**，这一步能发现很多格式问题。

## 准备两份账单

在支付宝和微信支付中选择相同的日期范围，导出供个人对账的交易明细。解压后把[支付宝 CSV](https://github.com/deb-sig/double-entry-generator/blob/v2.16.0/docs/docs/providers/payment/alipay.md) 和[微信 XLSX](https://github.com/deb-sig/double-entry-generator/blob/v2.16.0/docs/docs/providers/payment/wechat.md) 的副本分别命名为 `alipay.csv` 和 `wechat.xlsx`。保留表头、说明行和原始编码，避免用电子表格软件重新保存长订单号。

账单和生成文件都可能包含对方姓名、订单号和消费明细。用本地私有目录操作，避开公开仓库和共享盘。

下面以 macOS 或 Linux 为例。从[官方发布页](https://github.com/deb-sig/double-entry-generator/releases/tag/v2.16.0)下载 double-entry-generator v2.16.0，解压并把可执行文件放到 `PATH` 中。在账单目录安装 [Beancount](https://beancount.github.io/docs/)。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install beancount==3.2.3
double-entry-generator translate --help
```

## 先给熟悉的商户分类

把下面的内容保存为 `config.yaml`。示例假设支付宝用余额付款，微信用零钱付款。实际扣款来自银行卡时，记得改成对应的账户。同一商户有多种付款方式时，要再按支付方式细分规则。

```yaml
title: 试算
defaultCurrency: CNY
defaultMinusAccount: Assets:FIXME
defaultPlusAccount: Expenses:FIXME
alipay:
  rules:
    - type: 收入
      peer: 测试客户
      item: 稿费
      targetAccount: Income:Writing
      methodAccount: Assets:Alipay
    - peer: 测试面馆
      targetAccount: Expenses:Food
      methodAccount: Assets:Alipay
wechat:
  rules:
    - peer: 测试面馆
      targetAccount: Expenses:Food
      methodAccount: Assets:Wechat
```

`peer` 匹配交易对方，`item` 匹配商品说明。付款时，`targetAccount` 写钱花在了哪里，`methodAccount` 写从哪里扣款。保留 `FIXME` 方便找出待确认的交易。更多条件见[支付宝规则示例](https://github.com/deb-sig/double-entry-generator/blob/v2.16.0/example/alipay/config.yaml)和[微信规则示例](https://github.com/deb-sig/double-entry-generator/blob/v2.16.0/example/wechat/config.yaml)。

## 分别转换，先查有没有漏单

在空的试算目录中分开指定输出文件，避免两次转换写到同一个默认文件。

```sh
double-entry-generator translate --config config.yaml -p alipay -t beancount -o alipay.bean alipay.csv
double-entry-generator translate --config config.yaml -p wechat -t beancount -o wechat.bean wechat.xlsx
grep -c 'orderId:' alipay.bean wechat.bean
grep -E '^[[:space:]]+[^ ]*FIXME' alipay.bean wechat.bean
```

三笔样例应当得到下面的计数，最后一条命令没有匹配时会返回状态码 1。

```text
alipay.bean:2
wechat.bean:1
```

我第一次仿照微信 CSV，在 XLSX 第 18 行放了第一笔交易。查过 [v2.16.0 的解析代码](https://github.com/deb-sig/double-entry-generator/blob/v2.16.0/pkg/provider/wechat/wechat.go)才发现，XLSX 固定读取 `Sheet1`，从第 19 行开始处理，CSV 则从第 18 行开始。把测试表调整到对应布局后，12 元的那笔支出才出现。真实导出格式若有变化，先核对首尾交易和总笔数，确认兼容再继续。

## 合并前做三次检查

1. **检查账本。** 分别运行 `bean-check alipay.bean` 和 `bean-check wechat.bean`，处理语法、账户和借贷平衡错误。即使全部通过，仍可能漏掉一整笔收支。
2. **核对金额。** 逐笔看资金方向。样例里 `Assets:Alipay` 净增 32 元，`Assets:Wechat` 减少 12 元。真实账单还要单独核对退款、提现和转账，钱包之间转钱不应增加消费。
3. **排除重复。** 同一平台用 `source` 和 `orderId` 对照既有记录，重跑时替换待审核批次，避免反复追加。银行卡流水和支付平台可能记录了同一次消费，订单号却不同，需要结合时间、金额和扣款账户核对。

两个输出文件都包含 `option` 和 `open`。接入已有账本时，只把核准的交易块连同元数据和分录放入按月归档的文件。新账户只声明一次，日期不晚于首笔交易。在主账本中只引用该月文件一次，再运行 `bean-check main.bean`。

如果以后需要自己编写导入器，可以继续看 [Beangulp](https://github.com/beancount/beangulp) 和 [Beancount 的外部数据导入说明](https://beancount.github.io/docs/importing_external_data.html)。
