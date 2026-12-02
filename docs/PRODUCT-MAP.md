# 功能入口地图

[打开官网](https://51taoli.com) · [界面图鉴](INTERFACE.md)

## 从目的找页面

| 功能 | 官网入口 | 适合做什么 | 文档 |
| --- | --- | --- | --- |
| 首页 | [/opportunities](https://51taoli.com/opportunities) | 按资产发现路线、回看历史榜单 | [产品介绍](PRODUCT.md) |
| 行情 | [/markets](https://51taoli.com/markets) | 精细筛选两腿、开差/清差与信号 | [行情](MARKETS.md) |
| 资金费 | [/funding](https://51taoli.com/funding) | 原始周期、下期净收与累计值 | [资金费](FUNDING.md) |
| 双币 | [/dual](https://51taoli.com/dual) | 同所/跨所自由组合与比值历史 | [双币](DUAL.md) |
| 趋势 / 回测 | 行情行内入口 | 保留具体路线，查看曲线与计算 | [历史与回测](HISTORY-AND-BACKTEST.md) |
| 公告 | [/information?tab=announcements](https://51taoli.com/information?tab=announcements) | 正式消息与来源 | [资讯](INFORMATION.md) |
| 充提 | [/information?tab=deposit-withdraw](https://51taoli.com/information?tab=deposit-withdraw) | 币种及网络状态 | [资讯](INFORMATION.md) |
| 借贷 | [/information?tab=lending](https://51taoli.com/information?tab=lending) | 借入成本、出借信息和公开额度 | [资讯](INFORMATION.md) |
| 监控 | [/monitor](https://51taoli.com/monitor) | 条件提醒和通知记录 | [监控](MONITORING.md) |
| 订阅 | [/subscription](https://51taoli.com/subscription) | Free / Starter / Pro | [订阅](SUBSCRIPTION.md) |
| 账户 | [/account](https://51taoli.com/account) | 会员、兑换和通知设置 | [账户 FAQ](FAQ.md#account) |
| 推广 | [/promote](https://51taoli.com/promote) | 邀请、积分和订阅码 | [邀请与权益](SUBSCRIPTION.md) |
| 社区 | [/community](https://51taoli.com/community) | 13 篇独立图文指南、官方群和公告 | [官网文章索引](https://51taoli.com/community) · [Telegram](TELEGRAM.md) |
| 下载 | [/download](https://51taoli.com/download) | 个人交易端安装教程 | [交易端](TRADER.md) |
| 个人交易端入口 | [/trading](https://51taoli.com/trading) | 填写自己节点的 HTTPS 地址 | [交易端](TRADER.md) |

## 页面之间怎么走？

```mermaid
flowchart LR
    A[首页发现资产] --> B[行情选路线]
    B --> C[资产详情与趋势]
    C --> D[回测与成本]
    B --> E[资金费与资讯]
    D --> F[监控]
    E --> F
    D --> G[自己的交易节点]
```

旧「交易看板」现在使用行情入口；旧指数相关入口已调整至双币或行情。旧策略目录不再作为当前可订阅功能。
