# 功能入口地图

[打开官网](https://51taoli.com/) · [47 家交易所](https://51taoli.com/exchanges/) · [界面图鉴](INTERFACE.md)

## 从目的找页面

| 功能 | 官网入口 | 适合做什么 | 文档 |
| --- | --- | --- | --- |
| 价差主榜（首页） | [/](https://51taoli.com/) | 47 家交易所跨所价差筛选、强信号、历史榜单与路线入口 | [主榜与 47 所](MARKETS.md) |
| 路线详情与 20 档滑点 | `/arbitrage/?slug=<slug>`（主榜行内进入） | 查看三图联动历史曲线与免登录 20 档吃单滑点净收益试算 | [历史与滑点试算](HISTORY-AND-BACKTEST.md) |
| 资金费主榜 | [/funding](https://51taoli.com/funding/) | 双腿配对与单所极值、原始周期、下期净收与 1/3/7d 累计 | [资金费](FUNDING.md) |
| 47 家交易所目录 | [/exchanges](https://51taoli.com/exchanges/) | 对比 T1–T5 全 47 所状态、盘口档位、费率与带入能力 | [主榜与 47 所](MARKETS.md) |
| 公告抽屉 | [/?drawer=announcements](https://51taoli.com/?drawer=announcements) | 交易所上币、下架、维护与风控公告 | [资讯](INFORMATION.md) |
| 充提抽屉 | [/?drawer=transfers](https://51taoli.com/?drawer=transfers) | 跨所币种及网络充提状态与暂停提示 | [资讯](INFORMATION.md) |
| 监控中心 | [/monitor](https://51taoli.com/monitor/) | 条件提醒（Starter 25 条 / Pro 200 条）与触发记录 | [监控](MONITORING.md) |
| 开放接口（MCP / API / RSS） | [/mcp-api](https://51taoli.com/mcp-api/) | 免费 5 工具 / Starter 7 工具 / Pro 8 工具 MCP、REST API、3 路 RSS 与个人 Key 管理 | [开放平台说明](../README.zh-CN.md) |
| 订阅方案 | [/subscription](https://51taoli.com/subscription/) | Free / Starter / Pro 三档透明对比与在线结账 | [订阅](SUBSCRIPTION.md) |
| 账户与通知 | [/account](https://51taoli.com/account/) | 会员状态、兑换码、Telegram / 飞书通知绑定 | [账户 FAQ](FAQ.md#account) |
| 站内积分 | [/promote](https://51taoli.com/promote/) | 实付 1:1 积分台账与月卡兑换码管理 | [订阅与积分](SUBSCRIPTION.md) |
| 套利实战手册 | [/guides](https://51taoli.com/guides/) | 官网图文分步指南与官方社群入口 | [文档目录](README.md) · [Telegram](TELEGRAM.md) |
| 交易端下载 | [/download](https://51taoli.com/download/) | 独立个人交易端 6 步安装教程 | [交易端](TRADER.md) |
| 个人交易端接入 | [/trading](https://51taoli.com/trading/) | 保存私有 HTTPS 节点地址与查看 42 所一键带入白名单 | [交易端](TRADER.md) |

## 页面之间怎么走？

```mermaid
flowchart LR
    A[首页主榜 47 所筛选] --> B[路线详情与 20 档滑点试算]
    A --> C[资金费主榜]
    A --> D[公告与充提抽屉]
    B --> E[实时监控提醒]
    C --> E
    B --> F[42 所一键带入个人交易端]
```

## 旧入口调整说明

- 原独立行情列表页已统一合并（301 跳转）至[首页主榜](https://51taoli.com/)；
- 原跨币种双币研究工作区、独立条件回测页与独立网页借贷行情页已正式下线，详见[历史归档](history/README.md)；
- 原 S01–S50 策略目录不再作为当前可订阅功能，持续观察路线请统一使用[监控中心](https://51taoli.com/monitor/)。
