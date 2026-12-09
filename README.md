<p align="center"><img src="assets/brand/51taoli-logo-horizontal.jpg" alt="51taoli · 51套利" width="440"></p>

# 51taoli｜51套利 · 全市场套利信息平台

**看跨所价差、比较资金费、研究双币、设置提醒。需要交易时，再进入自己的个人交易端。**

[**打开官网 →**](https://51taoli.com)　[**开始看行情 →**](https://51taoli.com/markets)　[**加入社群 →**](https://t.me/taoli51)　[**问小助手 →**](https://t.me/taoli51_bot)

[新手上手](docs/USE-51TAOLI.md) · [功能图鉴](docs/INTERFACE.md) · [常见问题](docs/FAQ.md) · [按关键词找答案](docs/SEARCH.md) · [English](README.en.md)

## 一眼了解 51taoli

51taoli（51套利、51TaoLi）把不同交易所的行情放在同一个页面里。你可以比较现货与合约、跨所合约、TradFi/RWA 产品的价格差异，查看资金费、历史曲线和影响路线的公告、充提、借贷信息。

**不用先打开十几个交易所页面。先找到想研究的路线，再看细节、算成本、设提醒。**

![51taoli 首页：资产概览、历史榜单和跨交易所路线卡片](assets/screenshots/opportunities.jpg)

首页左侧找资产，右侧看历史榜单和路线；从一条路线可以继续进入趋势、回测或监控。图中历史榜单是历史计算结果，不是实盘业绩。

## 你想做什么？

[官网图文指南](https://51taoli.com/community)无需登录，可按问题阅读；[GitHub 文档索引](docs/README.md)保留功能概览、术语和 FAQ。

| 你的问题 | 用哪个功能 | 图文说明 |
| --- | --- | --- |
| 同一个币，哪两家交易所的报价有差异？ | [行情](https://51taoli.com/markets) | [筛选交易所、路线和信号](https://51taoli.com/community/guides/cross-exchange-arbitrage?utm_source=github) |
| 哪条路线可能收资金费？何时结算？ | [资金费](https://51taoli.com/funding) | [周期、下期预估和历史累计](https://51taoli.com/community/guides/funding-rates?utm_source=github) |
| BTC/ETH、金银比、股票组合怎么看？ | [双币](https://51taoli.com/dual) | [同所、跨所与自由组合](https://51taoli.com/community/guides/btc-eth-ratio?utm_source=github) |
| 这条路线过去表现怎样？成本会吃掉多少？ | 行情行内「趋势 / 回测」 | [历史、条件回测与成本测算](https://51taoli.com/community/guides/opening-closing-spread?utm_source=github) |
| 不想一直盯盘，能到条件时提醒吗？ | [监控](https://51taoli.com/monitor) | [创建规则与通知排查](https://51taoli.com/community/guides/monitor-notifications?utm_source=github) |
| 有没有下架、停提或借币成本变化？ | [资讯](https://51taoli.com/information) | [公告、充提与借贷](https://51taoli.com/community/guides/exchange-information?utm_source=github) |
| 股票代币、股票合约和券商股票怎么区分？ | 行情中的 TradFi 分类 | [TradFi / RWA 产品说明](https://51taoli.com/community/guides/tokenized-stocks-and-perpetuals?utm_source=github) |
| 怎么安装自己的交易端？ | [下载与安装](https://51taoli.com/download) | [个人交易端指南](https://51taoli.com/community/guides/trader-installation?utm_source=github) |
| 免费版能做什么？订阅码在哪里用？ | [订阅](https://51taoli.com/subscription) | [套餐、兑换与账户](https://51taoli.com/community/guides/subscription-and-account?utm_source=github) |

## 1. 把两条腿放在一起看

行情表按“上行做多、下行做空”展示一条路线。筛选资产、路线类型、做多所和做空所，再比较开差、清差、资金费、历史和规模指标。

![跨交易所套利行情：BTC 路线、买卖报价、开差清差与资金费](assets/screenshots/markets.jpg)

**开差**看进入时的报价，**清差**看退出时的报价。想知道“这个数字为什么变大了”，可以继续看高位偏离、前高、短时突升等信号的依据。

[看懂行情表 →](docs/MARKETS.md)　[七类路线与计算公式 →](docs/CONCEPTS.md)

## 2. 资金费和双币，各有各的看法

- **资金费**：看原始费率、结算周期、下次结算腿、预计下期净收，以及历史累计资金费。不同周期不能只比较一个百分比。
- **双币**：选择两个资产和对应产品，查看开比、清比及历史。BTC/ETH 是两个资产的比值，不是同一个币的跨所价差。

![双币 BTC / ETH：两腿选择、开比清比与真实历史曲线](assets/screenshots/dual.jpg)

[资金费图解 →](docs/FUNDING.md)　[双币图解 →](docs/DUAL.md)

## 3. 从研究到提醒，再到自己的交易端

```mermaid
flowchart LR
    A[找资产与路线] --> B[看报价和历史]
    B --> C[回测与成本测算]
    C --> D[设置监控提醒]
    C --> E[按需带入个人交易端]
    E --> F[在自己的节点核对并保存暂停卡片]
```

行情端负责研究与提醒；个人交易端独立运行在你自己的服务器上。**监控提醒、带入路线和保存卡片，都不等于已经下单。**

[监控与通知 →](docs/MONITORING.md)　[个人交易端 →](docs/TRADER.md)

## 支持哪些市场？

- **现行正式行情范围（七所）**：**Binance（币安）、OKX（欧易）、Bybit、Bitget、Gate、Hyperliquid、Aster**（其中公告、充提与借贷等辅助资讯主要覆盖前五所）。
- **分阶段扩展来源（五所）**：**HTX、KuCoin、Lighter、Lighter RH、Arcus** 正按产品目录与核验进度分阶段接入，不默认等同于全量正式覆盖；具体可筛选范围与数据完整性以官网实时页面为准。

| 路线 | 做多 → 做空 | 常见用途 |
| --- | --- | --- |
| FF | 合约 → 合约 | 跨所合约价差、资金费比较 |
| SF / FS | 现货 → 合约 / 合约 → 现货 | 正向、反向期现研究 |
| SS | 现货 → 现货 | 跨所现货比较 |
| TF / FT / TT | 涉及 TradFi/RWA 现货腿 | 股票、商品等产品的跨市场比较 |

理论价差不等于最终收益；金额、深度、费用、借贷和退出条件会影响实际结果。[用例与公式](docs/CONCEPTS.md)

## 不知道从哪里开始？

1. 打开 [行情](https://51taoli.com/markets)，选一个熟悉的资产。
2. 看两腿产品和报价时间，再打开「趋势 / 回测」。
3. 需要持续跟踪时，点该路线的「监控」。

直接问 [@taoli51_bot](https://t.me/taoli51_bot) 也可以：**“什么是清差？”“双币怎么用？”“收不到提醒怎么办？”**

## 继续了解

[产品介绍](docs/PRODUCT.md) · [全部文档](docs/README.md) · [界面图鉴](docs/INTERFACE.md) · [功能入口地图](docs/PRODUCT-MAP.md) · [术语表](docs/GLOSSARY.md) · [常见问题](docs/FAQ.md)

**官方入口：** [官网](https://51taoli.com) · [社群](https://t.me/taoli51) · [公告](https://t.me/news_51taoli) · [小助手](https://t.me/taoli51_bot) · [问题反馈](https://github.com/yangshu2087/51taoli/issues/new/choose)

<sub>截图为实际页面示例（采集日期见[界面图鉴](docs/INTERFACE.md)，文档最近校对：2026-12-09）；行情与权益以官网为准。反馈请使用脱敏截图。</sub>
