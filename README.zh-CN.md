<p align="center"><img src="assets/brand/51taoli-logo-horizontal.jpg" alt="51taoli · 51套利 MCP 与 API 开放平台" width="440"></p>

# 51taoli｜51套利 · 全市场套利 MCP、REST API 与行情情报平台

**免注册 30 秒连接你的 AI 助手，实时发现 12 所跨所价差、原始周期资金费与 V2 强信号；升级订阅解锁全市场 3,000+ 币精确查询、资产风控情报与 Telegram / 飞书实时监控提醒。**

[**打开 API / MCP 入口 →**](https://51taoli.com/mcp-api) · [**开始看行情 →**](https://51taoli.com/markets) · [**查看订阅方案 →**](https://51taoli.com/subscription) · [**English Main README**](README.md)

> **免费层帮你发现机会，付费层帮你判断机会，主动推送帮你持续跟踪机会。**  
> 严守**只读**边界：仅提供研究、分析与提醒，绝不代为下单、绝不收集交易所私钥、AI 查询绝不自动写入监控。

---

## 30 秒零门槛接入 AI（免费免 Key）

### 1. 一键复制给 AI 的提示词（Claude / Cursor / Codex / ChatGPT 通用）

> 连接 https://mcp.51taoli.com/mcp，先用 get_data_status 检查时效，再用 scan_top_opportunities 和 scan_funding_arbitrage 各查前三条，列出交易所、开差或原始周期资金费、时间及详情/收益计算/建监控链接。缺失写暂无，不执行交易。若不能连接，请指导我配置 MCP。

### 2. 远程免安装 Streamable HTTP MCP 配置命令

- **免费公开端点（免注册、免 Key）：** `https://mcp.51taoli.com/mcp`
- **付费专业端点（Starter / Pro 个人 Bearer Key）：** `https://api.51taoli.com/developer/mcp`

| 客户端 | 免费公开配置（免 Key） | 付费专业配置（Starter / Pro） |
| --- | --- | --- |
| **Claude Code** | `claude mcp add --transport http taoli https://mcp.51taoli.com/mcp` | `claude mcp add --transport http taoli https://api.51taoli.com/developer/mcp --header "Authorization: Bearer <YOUR_KEY>"` |
| **Codex CLI** | `codex mcp add taoli --url https://mcp.51taoli.com/mcp` | `codex mcp add taoli --url https://api.51taoli.com/developer/mcp --bearer-token-env-var TAOLI_API_KEY` |
| **Cursor**（`mcp.json`） | `{"mcpServers":{"taoli":{"url":"https://mcp.51taoli.com/mcp"}}}` | `{"mcpServers":{"taoli":{"url":"https://api.51taoli.com/developer/mcp","headers":{"Authorization":"Bearer <YOUR_KEY>"}}}}` |
| **通用 Streamable HTTP** | `{"type":"streamable-http","url":"https://mcp.51taoli.com/mcp"}` | `{"type":"streamable-http","url":"https://api.51taoli.com/developer/mcp","headers":{"Authorization":"Bearer <YOUR_KEY>"}}` |

> **ChatGPT 说明：** 在支持自定义 MCP 的开发者模式中创建应用，填入 `https://mcp.51taoli.com/mcp` 并选择无认证；切勿将付费 Bearer Key 直接粘贴到对话内容中。

---

## 3 条可直接运行的免费公开查询命令

免费接口运行在 Cloudflare 边缘层，消费低延迟共享快照（**不人为延迟**），每条结果均携带直达官网的绝对链接（查看详情、收益计算、预填建监控）：

```bash
# 1. 查询当前 Top 跨所开差机会（Top 200 与 V2 强信号摘要）
curl -sS "https://mcp.51taoli.com/v1/opportunities?limit=5"

# 2. 查询极值资金费套利组合（保留交易所原始结算周期）
curl -sS "https://mcp.51taoli.com/v1/funding?limit=5"

# 3. 查询 V2 高门槛强信号与精简风控摘要
curl -sS "https://mcp.51taoli.com/v1/signals?limit=5"
```

如果你已拥有 Starter / Pro 密钥，可查询全市场 3,000+ 币精确路线（注意 `/developer/v1/routes` 的资产参数名是 `asset`，不是 `symbol`）：

```bash
curl -sS "https://api.51taoli.com/developer/v1/routes?asset=BTC&limit=5" \
  -H "Authorization: Bearer $TAOLI_API_KEY"
```

更多可直接运行的免费/付费双模式脚本见：[`examples/query.sh`](examples/query.sh)、[`examples/query.py`](examples/query.py)、[`examples/query.ts`](examples/query.ts) 与 [`examples/n8n.json`](examples/n8n.json)。

---

## 3 条免费频道化 RSS 订阅源

免注册、边缘缓存 30–60 秒，可直接接入任意 RSS 阅读器、n8n 或 Discord / Telegram 社群自动播报：

| 频道 | RSS 地址 | 播报内容 |
| --- | --- | --- |
| **V2 强信号** | `https://mcp.51taoli.com/rss/signals.xml` | 高门槛开清差强信号、短时突升与 15 分钟指数偏离 |
| **极值资金费** | `https://mcp.51taoli.com/rss/funding.xml` | 按原始周期计算的极值资金费与跨所资金费套利组合 |
| **核心风控摘要** | `https://mcp.51taoli.com/rss/risk.xml` | 取自公开 `signals` 快照的精简核心风控提示 |

可直接导入 [`examples/n8n.json`](examples/n8n.json) 模板，几分钟内搭建带去重的 RSS → 社群自动播报机器人。

---

## 套餐权益、日配额与商业合作对比

**网页研究 + 实时监控推送 + REST API / Remote MCP 合并在一份订阅内，无需重复付费：**

| 权益维度 | Free 免费公开（$0） | Starter 入门版（$19/月 · $199/年） | Pro 专业版（$99/月 · $999/年） | 商业再分发（$299+/月起） |
| --- | --- | --- | --- | --- |
| **核心定位** | 零门槛发现机会 | 自动盯盘 + AI 辅助研判 | 全市场扫描 + 多路自动化 | 商用再分发授权 + SLA |
| **网页行情与研究** | 游客看 12 所 Top 200；登录看基础全市场 | 全部研究页、20 档深度、回测、双币、公告/充提/借贷 | 同 Starter 全部网页研究权益 | 按合同约定 |
| **Remote MCP & REST API** | 免 Key 边缘层：`get_data_status`、`scan_top_opportunities`、`scan_funding_arbitrage`（Top 200 与 V2 摘要，不人为延迟） | 个人 Key：全市场 3,000+ 币精确查（`search_routes` / `get_route`）、官方 1/3/7d `get_settled_funding`、单资产 `get_asset_risk_intel` | 专业 Key：解锁全市场 `scan_top_opportunities` / `scan_funding_arbitrage`、历史榜 `get_history_rankings`、批量 `get_asset_risk_intel` | 高频 / 白标 / 商用接口 |
| **速率与 UTC 日配额** | 边缘公平使用限流 | **20 次/分钟 · 1,500 次/UTC 日** | **60 次/分钟 · 15,000 次/UTC 日** | 合同定制 |
| **主动推送与监控** | 3 条公开 RSS + 公共精选 Telegram 频道 | **10 监控项 · 2 推送目标**（Telegram `@taoli51_bot` 私聊与每日摘要 + 飞书） | **100 监控项 · 5 推送目标**（Telegram + 飞书 + 二期通用签名 Webhook） | 合同定制 |
| **支付与附加权益** | — | Stripe 月/年付、兑换码、邀请返佣 | 年付赠送 10 张 Starter 月卡 | 对公 / 商务签约 |

- **配额口径说明：** 上述分钟与 UTC 自然日数值均为**个人上限**，受公平使用原则与全局容量保护机制约束。
- **商业再分发合作（$299+/月起）：** 如需将 51taoli 行情、快照或 RSS 信号二次分发至第三方付费软件、机器人、社群收费服务、白标终端或商业 SaaS，须另行签署商业授权合同，详见 [51taoli.com/subscription#commercial](https://51taoli.com/subscription#commercial)。

---

## 本仓库文件索引

`51taoli-public` 是 51taoli 唯一的旗舰开源接入仓库：

| 文件 | 用途 |
| --- | --- |
| [`llms.txt`](llms.txt) | 面向 AI Agent 的精简机器可读站点与接口引导 |
| [`openapi.yaml`](openapi.yaml) | 标准 OpenAPI 3.1 规范，完整覆盖免费边缘层与付费专业层 |
| [`mcp/server-card.json`](mcp/server-card.json) | 适配 Glama / mcp.so / Official MCP Registry 的 MCP 目录卡片 |
| [`examples/query.py`](examples/query.py) | 可直接运行的 Python 示例（支持免费 / 付费环境变量切换） |
| [`examples/query.ts`](examples/query.ts) | 可直接运行的 TypeScript / Node 20+ 示例（支持免费 / 付费切换） |
| [`examples/query.sh`](examples/query.sh) | 可直接运行的 Shell / curl 快速调用脚本 |
| [`examples/n8n.json`](examples/n8n.json) | 可直接导入的 n8n 工作流模板（RSS → Telegram / Discord 社群播报） |
| [`recipes/funding-arbitrage.md`](recipes/funding-arbitrage.md) | 实战指南：原始周期资金费套利发现与 1/3/7 天官方结算核验 |
| [`recipes/spread-alert.md`](recipes/spread-alert.md) | 实战指南：V2 强信号开差发现与一键回站预填建监控 |
| [`recipes/risk.md`](recipes/risk.md) | 实战指南：AI 交易前风控清单（公告、充提暂停、杠杆借币核对） |
| [`docs/README.md`](docs/README.md) | 完整产品功能图鉴、计算公式、常见问题与术语表 |

---

## 覆盖市场与产品闭环

![51taoli 首页：资产概览、历史榜单和跨交易所路线卡片](assets/screenshots/opportunities.jpg)

- **现行正式行情范围（七所）：** **Binance（币安）、OKX（欧易）、Bybit、Bitget、Gate、Hyperliquid、Aster**（其中公告、充提与借贷等辅助风控资讯主要覆盖前五所）。
- **分阶段扩展来源（五所）：** **HTX、KuCoin、Lighter、Lighter RH、Arcus** 正按产品目录与核验进度分阶段接入，不默认等同于全量正式覆盖；具体可筛选范围以官网实时页面为准。
- **七类路线：** `FF`（合约对合约）、`SF` / `FS`（现货对合约）、`SS`（现货对现货）、`TF` / `FT` / `TT`（涉及 TradFi/RWA 现货腿）。
- **研究与执行分离：** 行情端专注发现、研判与提醒；如需执行交易，请按需在自己的服务器上部署独立自托管个人交易端（[`51taoli-trader`](https://51taoli.com/download)）。

---

## 开源边界、许可与合规声明

- **开源与闭源边界：** 本仓库仅公开接入规范、调用示例、实战指南与产品文档。核心 12 所数据采集集群、索引与套利引擎、风控计算实现、会员计费与生产部署配置**完全闭源**。
- **代码许可与数据授权分离：** [`examples/`](examples/query.py) 下的示例代码按 **MIT License** 开源，但**明确不包含 51taoli 行情数据、快照、RSS 或接口返回内容的商业再分发授权**。商业用途与二次分发请洽谈商业授权（$299+/月起，[合作入口](https://51taoli.com/subscription#commercial)）。
- **只读不下单承诺：** 所有 MCP 工具与 REST 接口均为**严格只读**，不执行任何交易，不索取或保存交易所私钥；AI 返回的建监控链接仅用于回站**预填表单**，必须由用户本人核对并点击确认后才生效。
- **数据诚实与风险提示：**
  - **缺失不等于零：** 接口返回 `null`、`N/A` 或「暂无」表示数据缺失或已过期，绝不代表费率为零、成本为零或无风险。
  - **公开借币额度不代表个人可借额度：** 交易所公开的杠杆可借池与参考利率仅作研究参考，不代表你个人账户实际可借额度与最终利率。
  - **报价与历史不构成收益承诺：** 开差、清差、下期预估净资金费与历史榜单均为快照或历史回算结果，不等于实盘可执行利润。
- **安全反馈：** 切勿在公开 Issue 或社群中发送 API Key、交易所密钥或隐私凭证，详见 [`SECURITY.md`](SECURITY.md)。

---

## 官方入口

- **官网与开放平台：** [51taoli.com](https://51taoli.com) · [51taoli.com/mcp-api](https://51taoli.com/mcp-api) · [51taoli.com/subscription](https://51taoli.com/subscription)
- **社群与小助手：** [官方社群 (@taoli51)](https://t.me/taoli51) · [官方公告 (@news_51taoli)](https://t.me/news_51taoli) · [问答与提醒机器人 (@taoli51_bot)](https://t.me/taoli51_bot)
- **文档与反馈：** [全部中文文档](docs/README.md) · [数据与暂无说明](docs/DATA-PRINCIPLES.md) · [GitHub Issues](https://github.com/yangshu2087/51taoli/issues/new/choose)
