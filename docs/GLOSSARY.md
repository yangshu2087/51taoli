# 中英术语表

[按关键词找答案](SEARCH.md) · [公式与路线](CONCEPTS.md)

| 中文 | English / 缩写 | 一句话理解 |
| --- | --- | --- |
| 51套利研究组 | 51taoli | 本项目的公开品牌身份 |
| 47 家交易所分级 | T1–T5 Venue Tiers | 行情端覆盖的 47 所（45 合约 + 31 现货）按核心度与类型分为 T1–T5 五级 |
| 套利路线 | Arbitrage route | 指定产品、交易所和多空方向的两条腿 |
| 跨交易所 | Cross-exchange | 两条腿来自不同交易所 |
| 做多腿 | Long leg | 路线中的第一条腿 |
| 做空腿 | Short leg | 路线中的第二条腿 |
| 加密现货 | Spot / S | 加密货币现货产品 |
| 合约 | Futures / Perpetuals / F | 期货或永续等衍生品 |
| TradFi/RWA 腿 | TradFi/RWA / T | 传统市场或 RWA 现货类腿 |
| 买一 / 卖一 | Bid / Ask | 当前最优买价与卖价 |
| 最优买卖报价 | BBO | Best Bid and Offer |
| 开差 | Opening spread | 多腿 ask 与空腿 bid 的对称百分比差 |
| 清差 | Closing cost spread | 多腿 bid 与空腿 ask 的对称百分比差，保留正负号 |
| 期现基差 | Spot-futures basis | 现货与合约的价格关系 |
| 资金费率 | Funding rate | 永续多空之间按规则结算的费率 |
| 原始周期 | Native funding interval | 交易所本来的结算间隔（如 1h / 4h / 8h） |
| 净资金费 | Net funding | 按腿的方向与结算口径合并的资金费 |
| 简单年化 | Simple annualized estimate | 当前费率按周期单利外推，不是复利 APY |
| 持仓量 | Open interest / OI | 尚未平仓合约的规模指标 |
| 标记价 | Mark price | 交易所用于相关风险计算的参考价格 |
| 指数价 | Index price | 交易所公布的指数参考值 |
| 指数偏离 | Mark-index deviation | 标记价相对指数价的百分比偏离 |
| 20 档滑点试算 | 20-level slippage simulation | 按目标下单金额逐档模拟双腿吃单均价与基础费率后的净空间（免登录免费开放） |
| 滑点 | Slippage | 实际吃单均价相对盘口参考价的差异 |
| 盘口深度 | Order-book depth | 不同价格档位可见的挂单数量 |
| 监控 | Monitor / Alert | 按条件观察并推送提醒，不自动交易（Starter 25 条 / Pro 200 条） |
| 充提 | Deposit / Withdrawal status | 交易所币种与网络的充值、提现开关状态 |
| 个人交易端 | Self-hosted trading terminal | 运行在自己服务器上的独立节点（42 所支持带入、5 所仅观察；带入不自动下单，实盘以权限为准） |
| 暂无 | Unavailable / Missing (`null`) | 缺少当前可用事实，绝不代表零 |

详细计算以[核心概念](CONCEPTS.md)、[资金费](FUNDING.md)和[历史与 20 档滑点试算](HISTORY-AND-BACKTEST.md)为准。
