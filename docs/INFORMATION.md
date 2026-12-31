# 资讯：交易所公告与跨所充提状态

[查看公告抽屉](https://51taoli.com/?drawer=announcements) · [查看充提抽屉](https://51taoli.com/?drawer=transfers) · [核心风控 RSS](https://mcp.51taoli.com/rss/risk.xml)

## 公告：解释行情异动的直接线索

![交易所公告列表：类型、产品、状态、发布时间与详情](../assets/screenshots/information.jpg)

在[首页主榜](https://51taoli.com/)右上角或行内直接打开公告抽屉（`/?drawer=announcements`），按币种、交易所和事件类型排查上币、下架、维护、杠杆/保证金调整等正式消息，点开原文链接核对发布时间和生效条件。公告内容与当前撮合状态不是同一件事。

## 充提：看清币种，更要核对网络

打开充提抽屉（`/?drawer=transfers`）查询跨所充值与提现开关状态时，务必同时确认**交易所、币种、具体链网络**，以及暂停/恢复时间。某一条链网络可用，不代表全部网络可用；平台聚合展示也不能替代你在交易所提币页看到的最终状态。

## 关于独立网页借贷行情页的下线说明

- 新版 51taoli Platform V2 已**正式下线独立网页借贷行情页**，不再作为站内页面或订阅权益提供。
- 开发者风控接口（`GET /developer/v1/risk-intel` 与 MCP `get_asset_risk_intel`）在 V2 首期也会诚实返回 `lending: { "available": false, "reason": "lending_collection_disabled_v2_phase1" }`，绝不将缺失数据伪装为零利率或无限可借。
- 如需杠杆借币、现货卖空或资金占用核算，请直接以你在各交易所账户内看到的实时利率与个人可借额度为准。

## 覆盖范围提醒

行情端看盘覆盖 **47 家交易所**，但官方公告与跨所充提状态属于辅助风控源，仅覆盖已接入对应信息源的主流中心化交易所（如 Binance、OKX、Bybit、Bitget、Gate、KuCoin、HTX、WhiteBIT 等，具体按公告/充提类型分别区分）。来源缺失时统一标为“暂无”或 `null`；如需持续跟踪变化，可在[监控中心](MONITORING.md)创建充提开关变更或下架/风控公告提醒，或订阅免费核心风控 RSS（`https://mcp.51taoli.com/rss/risk.xml`，英文版追加 `?lang=en`）。
