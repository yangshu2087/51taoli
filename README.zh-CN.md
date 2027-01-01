<p align="center"><img src="assets/brand/51taoli-logo-horizontal.jpg" alt="51taoli / 51套利研究组 MCP 与 API 开放平台" width="440"></p>

# 51taoli / 51套利研究组 · 全市场套利 MCP、REST API 与行情情报平台

**免注册 30 秒连接你的 AI 助手，实时发现 47 家交易所（45 合约 + 31 现货，覆盖 T1–T5）跨所价差、原始周期资金费与 V2 强信号；免登录直看 20 档盘口与吃单滑点试算，升级订阅解锁全市场精确查询、资产风控情报与 Telegram / 飞书实时监控提醒。**

[**打开 API / MCP 入口 →**](https://51taoli.com/mcp-api/) · [**打开主榜看盘 →**](https://51taoli.com/) · [**47 家交易所目录 →**](https://51taoli.com/exchanges/) · [**查看订阅方案 →**](https://51taoli.com/subscription/) · [**English Main README**](README.md)

> **免费层帮你发现机会并做 20 档滑点试算，付费层帮你自动化盯盘并解锁全市场 AI / API 查询。**  
> 严守**只读**边界：仅提供研究、分析与提醒，绝不代为下单、绝不收集交易所私钥、AI 查询绝不自动写入监控。

---

## 30 秒零门槛接入 AI（免费免 Key）

### 1. 一键复制给 AI 的提示词（Claude / Cursor / Codex / ChatGPT 通用）

> 连接 https://mcp.51taoli.com/mcp，先用 get_data_status 检查时效，再用 scan_top_opportunities 和 scan_funding_arbitrage 各查前三条，列出交易所、开差或原始周期资金费、时间及详情/建监控链接。缺失写暂无，不执行交易。若不能连接，请指导我配置 MCP。

### 2. 远程免安装 Streamable HTTP MCP 配置命令

**免费边缘端** `https://mcp.51taoli.com/mcp`，免 Key。5 个独立工具：`get_data_status`、`scan_top_opportunities`、`scan_funding_arbitrage`、`calculate_funding_payback`、`list_exchanges`。扫描限定 `limit` 1–50，不传 `scope`。另有只读 `prompts` 与 `resources`，不计入工具数。

**付费开发者端** `https://api.51taoli.com/developer/mcp`，使用 Bearer API Key。Starter 7 工具 / Pro 8 工具。两端工具集不相加，参数以各端 `tools/list` 为准。

| 客户端 | 免费三步速配 |
| --- | --- |
| **Cherry Studio** | 设置 → MCP 服务器 → 新增 → 类型选 **Streamable HTTP**，填 `https://mcp.51taoli.com/mcp`，无需鉴权头 → 保存启用后用上方提示词测试。 |
| **Cursor** | 在 `.cursor/mcp.json` 写入 `{"mcpServers":{"taoli":{"url":"https://mcp.51taoli.com/mcp"}}}` → 刷新 MCP 工具 → 先调 `get_data_status` 验活。 |
| **Claude Desktop** | Settings → Connectors → Add custom connector，填入 `https://mcp.51taoli.com/mcp` 且无需鉴权（仅支持本地 stdio 时改用下方桥接，二选一）。 |
| **Claude Code** | 执行 `claude mcp add --transport http taoli https://mcp.51taoli.com/mcp` → 用 `/mcp` 确认已连接 → 发送上方提示词。 |
| **Codex CLI** | `codex mcp add taoli --url https://mcp.51taoli.com/mcp` |
| **ChatGPT** | 若工作区允许，在 Settings → Apps → Advanced settings 启用 Developer mode，创建自定义应用，填写 `https://mcp.51taoli.com/mcp`，选择 No authentication。 |
| **通用 MCP / Dify / Coze** | 选择 Streamable HTTP（需平台支持），填 `https://mcp.51taoli.com/mcp` 不加鉴权头；初始化后调用 `tools/list`。 |

**Claude Desktop 本地桥接备选**：仅在不能直连时使用。下载或克隆本仓，安装 Node.js 20+，把下方脚本路径换成本机[桥接脚本](packages/mcp-bridge/README.md)的绝对路径。合并到 `claude_desktop_config.json` 后重启，确认列出 5 个工具并调用 `get_data_status`。不要同时启用 Connectors。

```json
{"mcpServers":{"taoli":{"command":"node","args":["/absolute/path/to/51taoli/packages/mcp-bridge/bin/taoli-mcp-bridge.mjs","--url","https://mcp.51taoli.com/mcp"]}}}
```

付费时在本机私密设置 `TAOLI_API_KEY`，不要发送到聊天或提交到项目。Claude Code 可能将展开后的请求头保存在本地配置中。

```bash
claude mcp add --transport http taoli-paid https://api.51taoli.com/developer/mcp --header "Authorization: Bearer $TAOLI_API_KEY"
codex mcp add taoli-paid --url https://api.51taoli.com/developer/mcp --bearer-token-env-var TAOLI_API_KEY
```

Cursor 使用 `{"mcpServers":{"taoli-paid":{"url":"https://api.51taoli.com/developer/mcp","headers":{"Authorization":"Bearer ${env:TAOLI_API_KEY}"}}}}`。通用客户端仅向开发者端发送 `Authorization: Bearer <key>`。不支持自定义请求头的连接器请用免费端。

---

## 直接可运行的免费公开查询命令

免费边缘接口运行在 Cloudflare 边缘层，消费低延迟共享快照（**不人为延迟**），每条结果均携带直达官网的规范链接（查看路线详情及 20 档盘口滑点试算、预填建监控）：

```bash
# 1. 查询当前 Top 跨所开差机会（Top 200 与 V2 强信号摘要）
curl -sS "https://mcp.51taoli.com/v1/opportunities?limit=5"

# 2. 查询极值资金费套利组合（保留交易所原始结算周期）
curl -sS "https://mcp.51taoli.com/v1/funding?limit=5"

# 3. 查询 V2 高门槛强信号与精简风控摘要
curl -sS "https://mcp.51taoli.com/v1/signals?limit=5"

# 4. 查询 47 家交易所目录（T1–T5 分类、合约/现货支持、42 所可带入、5 所仅观察）
curl -sS "https://api.51taoli.com/v2/public/exchanges"

# 5. 只读缓存 Markdown 快照（严格 0 回源）、机器契约与 Agent Skill 规范
curl -sS "https://mcp.51taoli.com/v1/live.md"
curl -sS "https://mcp.51taoli.com/llms-api.txt"
curl -sS "https://mcp.51taoli.com/skill.md"
```

如果你已拥有 Starter / Pro 密钥，可查询全市场精确路线（支持 `/developer/v1/routes` 与游标分页 `/developer/v2/routes`，资产参数名为 `asset`，不是 `symbol`）：

```bash
curl -sS "https://api.51taoli.com/developer/v2/routes?asset=BTC&limit=5" \
  -H "Authorization: Bearer $TAOLI_API_KEY"
```

更多可直接运行的免费/公开目录/付费多模式脚本见：[`examples/query.sh`](examples/query.sh)、[`examples/query.py`](examples/query.py)、[`examples/query.ts`](examples/query.ts)，6 大客户端独立配置见 [`examples/clients/`](examples/clients/README.md)，n8n 自动化模板见 [`examples/n8n.json`](examples/n8n.json)、[`examples/n8n-risk-radar.json`](examples/n8n-risk-radar.json) 与 [`examples/n8n-daily-digest.json`](examples/n8n-daily-digest.json)。

---

## 3 条免费频道化 RSS 订阅源

免注册、边缘缓存 30–60 秒，可直接接入任意 RSS 阅读器、n8n 或 Discord / Telegram 社群自动播报：

| 频道 | RSS 地址 | 播报内容 |
| --- | --- | --- |
| **V2 强信号** | `https://mcp.51taoli.com/rss/signals.xml` | 高门槛开清差与极值资金费强信号精选（支持 `?exchange=` 按交易所过滤） |
| **极值资金费** | `https://mcp.51taoli.com/rss/funding.xml` | 按原始周期计算的极值资金费与跨所资金费套利组合（支持 `?exchange=` 过滤） |
| **核心风控摘要** | `https://mcp.51taoli.com/rss/risk.xml` | 取自公开 `signals` 快照的公告与充提状态核心风控摘要（支持 `?exchange=` 过滤） |

3 路均可追加 `?lang=en` 获取英文版。3 套 n8n 模板（[三路 RSS 播报](examples/n8n.json)、[47 所风险雷达](examples/n8n-risk-radar.json)、[每日资金费摘要](examples/n8n-daily-digest.json)）均采用**投递后确认**闭环：导入后请先配置 Telegram / Discord / 飞书通道再启用，仅在收到明确送达回执后才写入已确认去重列表，避免投递失败导致漏播。请核对发布时间与 `get_data_status`；延迟、过期或降级的内容不能当作实时行情。

---

## 套餐权益与额度对比

**网页研究 + 实时监控推送 + REST API / Remote MCP 合并在一份透明三档订阅内，无需重复付费：**

| 权益维度 | Free 永久免费（$0） | Starter 入门版（$19/月 · $199/年） | Pro 专业版（$99/月 · $999/年） |
| --- | --- | --- | --- |
| **核心定位** | 免登录看盘与 20 档吃单滑点试算 | 个人高频套利盯盘 + AI 辅助研判 | 全职套利与量化高额度提醒 + 全市场 API |
| **网页行情与研究** | 47 家交易所（45 合约 + 31 现货）全市场价差与资金费主榜、免登录直看 20 档盘口与吃单滑点试算、跨所充提/公告抽屉、42 所支持带入、5 所仅观察 | 包含 Free 全部看盘与滑点能力 + 47 家交易所自定义筛选 | 包含 Starter 全部权益 + 1D / 3D 历史最佳套利排行 |
| **Remote MCP & REST API** | 免费 5 工具 MCP、只读 prompts 与 resources、REST + 公开 `GET /v2/public/exchanges` | 付费 7 工具 MCP + 开发者 API（含 `/developer/v2/routes` 游标分页）：全市场精确路线（`search_routes` / `get_route`）、官方 1/3/7d `get_settled_funding`、单资产 `get_asset_risk_intel`（公告与充提状态） | 付费 8 工具 MCP + 全市场扫描（`scope=full`、`limit<=100` 的 `scan_top_opportunities` / `scan_funding_arbitrage`）、1D/3D 历史榜 `get_history_rankings`、批量 `get_asset_risk_intel`（最多 20 资产） |
| **速率与 UTC 日配额** | 边缘公平使用限流 | **20 次/分钟 · 1,500 次/UTC 日** | **60 次/分钟 · 15,000 次/UTC 日** |
| **主动推送与监控** | 3 条公开 RSS + 公共 Telegram 频道（不含自定义监控） | **25 条实时监控提醒** · Telegram `@taoli51_bot` + **3 个飞书推送通道** | **200 条实时监控提醒** · Telegram `@taoli51_bot` + **8 个飞书推送通道** |
| **支付与附加权益** | 无需绑卡，打开即用 | Stripe 月/年付、兑换码核销、实付 `$1 = 1 积分` | 升级按剩余天数补差价、实付 `$1 = 1 积分`、年付（含在线补差升级年付）额外赠送 **10 张 Starter 月卡兑换码** |

- **配额口径说明：** 上述分钟与 UTC 自然日数值均为**个人上限**，受公平使用原则与全局容量保护机制约束。
- **已下线功能说明：** 新版 V2 已正式下线跨币种双币工作区、独立条件回测页与独立网页借贷行情页，将算力聚焦于 47 家交易所同资产跨所价差、资金费与免登录 20 档吃单滑点试算。

---

## 本仓库文件索引

`51taoli-public` 是 51taoli 唯一的旗舰开源接入仓库：

| 文件 | 用途 |
| --- | --- |
| [`llms.txt`](llms.txt) | 面向 AI Agent 的精简机器可读站点与接口引导 |
| [`llms-api.txt`](llms-api.txt) | 与 `https://mcp.51taoli.com/llms-api.txt` 同源的精简 API / MCP 契约与可运行示例 |
| [`SKILL.md`](SKILL.md) | 2026 标准 AI Agent Skill 规范（适配 Claude Code / Codex / OpenClaw / Cherry Studio / Cursor），同源 `https://mcp.51taoli.com/skill.md` |
| [`openapi.yaml`](openapi.yaml) | 标准 OpenAPI 3.1 规范，完整覆盖免费边缘层、公开 47 所目录（`/v2/public/exchanges`）与付费专业层（含 `/developer/v2/routes`） |
| [`server.json`](server.json) | 官方 MCP Registry 规范清单（2025-12-11） |
| [`mcp/server-card.json`](mcp/server-card.json) | 区分免费与付费工具及参数的扩展介绍卡 |
| [`examples/query.py`](examples/query.py) | 可直接运行的 Python 示例（支持免费 / 公开交易所目录 / 付费切换） |
| [`examples/query.ts`](examples/query.ts) | 可直接运行的 TypeScript / Node 20+ 示例（支持免费 / 公开交易所目录 / 付费切换） |
| [`examples/query.sh`](examples/query.sh) | 可直接运行的 Shell / curl 快速调用脚本 |
| [`examples/n8n.json`](examples/n8n.json) | 可直接导入的 n8n 工作流模板（三路 RSS → Telegram / Discord 社群播报） |
| [`examples/n8n-risk-radar.json`](examples/n8n-risk-radar.json) | 生产级 n8n 模板：47 所充提暂停与核心风险 RSS 雷达（投递后确认防漏播） |
| [`examples/n8n-daily-digest.json`](examples/n8n-daily-digest.json) | 生产级 n8n 模板：每日资金费极值汇总播报（保留原始周期，投递后确认防漏播） |
| [`packages/mcp-bridge/README.md`](packages/mcp-bridge/README.md) | 零依赖只读 Node.js stdio→HTTP 透传桥接包（[`taoli-mcp-bridge.mjs`](packages/mcp-bridge/bin/taoli-mcp-bridge.mjs)），仅白名单放行官方免费/付费 MCP 端点 |
| [`examples/clients/README.md`](examples/clients/README.md) | 6 大 MCP 客户端独立配置文件（Claude Code / Claude Desktop / Cursor / Codex CLI / ChatGPT / 通用 MCP） |
| [`tools/README.md`](tools/README.md) | 零依赖精确十进制套利复算工具库（[`tools/arbitrage_math.py`](tools/arbitrage_math.py) 与 [`tools/arbitrage_math.ts`](tools/arbitrage_math.ts) 含单测）：开清差、20 档盘口 VWAP 滑点、跨周期资金费回本与稳定币汇差拆分 |
| [`datasets/DATASET_CARD.md`](datasets/DATASET_CARD.md) | 零商业推广链 47 所纯研究公开数据集（[`exchanges_47_research.csv`](datasets/exchanges_47_research.csv)、[`exchanges_47_research.json`](datasets/exchanges_47_research.json)）与 Kaggle 一键验真 Notebook（[`kaggle_verify.ipynb`](datasets/kaggle_verify.ipynb)） |
| [`datasets/research_03_schema.json`](datasets/research_03_schema.json) | 研报 #03 历史资金费月报汇总规范（`full_month` 缺失率与变周期分群约束，零编造历史数字）及本地校验器 [`datasets/validate_research_03.py`](datasets/validate_research_03.py) |
| [`recipes/funding-arbitrage.md`](recipes/funding-arbitrage.md) | 实战指南：原始周期资金费套利发现与 1/3/7 天官方结算核验 |
| [`recipes/spread-alert.md`](recipes/spread-alert.md) | 实战指南：V2 强信号开差发现与一键回站预填建监控 |
| [`recipes/risk.md`](recipes/risk.md) | 实战指南：AI 交易前风控清单（官方公告与充提状态核对） |
| [`docs/README.md`](docs/README.md) | 完整产品功能文档、计算公式、常见问题与术语表 |

---

## 覆盖市场、47 家交易所与交易端实盘分层

![51taoli 首页主榜与跨交易所路线卡片](assets/screenshots/opportunities.jpg)

- **行情端看盘覆盖 — 47 家交易所（45 合约 + 31 现货，覆盖 T1–T5 完整分类）：**
  - **T1 核心（7 所）：** Binance（币安）、OKX（欧易）、Bybit、Bitget、Gate、Hyperliquid、Aster
  - **T2 扩展（9 所）：** HTX、Kraken、Backpack、KuCoin、Nado、Arcus、Lighter、MEXC、Lighter RH
  - **T3 补充 CEX（16 所）：** BingX、CoinW、XT、LBank、Toobit、WEEX、Bitunix、Crypto.com、Pionex、BloFin、Phemex、Bitfinex、WhiteBIT、BYDFi、Bitrue、Ourbit
  - **T4 链上 / DEX / 衍生品（13 所）：** EdgeX、Paradex、Extended、GMX、PopDEX、Pacifica、ApeX、Variational、GMTrade、Ondo Perps、QFEX、Binance Alpha、OKX DEX
  - **T5 生态专区（2 所）：** BybitFi、GateFi
- **自托管交易端**：[个人节点](https://51taoli.com/download/)支持 **42 家交易所一键带入**。另有 **5 家仅观察**：BYDFi、GMTrade、Binance Alpha、BybitFi、GateFi。带入不自动下单，实盘以节点版本、产品和账户权限为准。
- 在[交易所目录](https://51taoli.com/exchanges/)或 `GET https://api.51taoli.com/v2/public/exchanges` 核对两腿的 `trader_route_import_supported`，不能按分级推断带入能力。
- **七类路线：** `FF`（合约对合约）、`SF` / `FS`（现货对合约）、`SS`（现货对现货）、`TF` / `FT` / `TT`（涉及 TradFi/RWA 现货腿）。

---

## 开源边界、许可与合规声明

- **开源与闭源边界：** 本仓库仅公开接入规范、调用示例、实战指南与产品文档。核心 47 家交易所数据采集集群、索引与套利引擎、风控计算实现、会员计费与生产部署配置**完全闭源**。
- **代码许可与数据授权分离：** 本仓库示例代码、脚本与模板按 **MIT License** 开源，但**明确不包含 51taoli 行情数据、快照、RSS 或接口返回内容的商业再分发授权**。如需商业再分发合作，请通过官方渠道洽谈授权。
- **只读不下单承诺：** 所有 MCP 工具与 REST 接口均为**严格只读**，不执行任何交易，不索取或保存交易所私钥；AI 返回的建监控链接仅用于回站**预填表单**，必须由用户本人核对并点击确认后才生效。
- **数据诚实与风险提示：**
  - **缺失不等于零：** 接口返回 `null`、`N/A` 或「暂无」表示数据缺失或已过期，绝不代表费率为零、成本为零或无风险。
  - **独立网页借贷已下线：** V2 首期不做独立借贷行情采集（风控接口明确返回 `lending.available: false`），实际借币利率与可借额度请以各交易所账户页面为准。
  - **报价与历史不构成收益承诺：** 开差、清差、下期预估净资金费、20 档滑点试算与历史榜单均为快照或历史回算结果，不等于实盘可执行利润。
- **安全反馈：** 切勿在公开 Issue 或社群中发送 API Key、交易所密钥或隐私凭证，详见 [`SECURITY.md`](SECURITY.md)。

---

## 同类套利 MCP 平台客观边界参考

不同工具各有侧重，完整一手实测横评与 51taoli 自身局限见 [51taoli.com/compare/tools/](https://51taoli.com/compare/tools/)：

| 平台 | 核心强项 | 与 51taoli 的覆盖及接入边界 |
| --- | --- | --- |
| **51taoli** | 免登录免费覆盖 47 所（45 合约/31 现货，含 CEX+DEX+美股 RWA）、免费 5 工具远程 MCP、0 回源 `/v1/live.md`、20 档真实滑点试算、3 路免费 RSS、42 所自托管交易端 | 免费扫描覆盖 Top 200（非全市场）；网页与 MCP 严格只读不代客下单；5 家交易所仅支持观察。 |
| **Countroom** | 59 家 CEX/DEX/RWA、6 语种、L2 $1k/$10k/$50k 深度、`llms-api.txt` 与 12 工具 OAuth MCP | 远程 MCP 需订阅 $100/月 API 套餐，未登录首页遮蔽部分币名，且纯只读无自托管交易端。 |
| **MarsEdge** | 8 家 CEX + 7 家 DEX（含美股代币永续）、免费 4 工具远程 MCP、`live.md`、`SKILL.md` 与 VPS 自托管 Bot | 覆盖面较窄（8 CEX + 7 DEX）且偏 L1 一档报价，缺少 20 档深度滑点拦截、四道门充提风控与免费 RSS 订阅源。 |
| **ProFunding** | 29–35 家链上 Perp DEX、44 工具 PyPI MCP、扣费滑点样例与自动下单 | 仅覆盖链上 Perp DEX（不含 CEX 与美股 RWA）且纯英文；51taoli 提供中英双语全市场只读研究与风控隔离。 |

---

## 官方入口

51taoli / 51套利研究组 · [X](https://x.com/51taoli) · [YouTube](https://www.youtube.com/@51taoli) · [Telegram 官方社群](https://t.me/taoli51) · [Telegram 官方公告](https://t.me/news_51taoli) · [官方 AI 事实页](https://51taoli.com/ai-info/) · [免费计算器](https://51taoli.com/tools/) · [竞品工具对比](https://51taoli.com/compare/tools/) · [热门币种](https://51taoli.com/coins/) · [English Coins](https://51taoli.com/en/coins/) · [交易所对比](https://51taoli.com/compare/) · [English Compare](https://51taoli.com/en/compare/) · [官网手册](https://51taoli.com/guides/) · [资金费](https://51taoli.com/funding/) · [英文开放平台](https://51taoli.com/en/mcp-api/)

[Formulas](docs/en/FORMULAS.md) · [47 exchanges](docs/en/EXCHANGES-47.md) · [FAQ](docs/en/FAQ.md)

[MIT](LICENSE) · [Data notice](DATA-NOTICE.md) · [Changelog](CHANGELOG.md) · [Cite](CITATION.cff)

- **官网与开放平台：** [51taoli.com](https://51taoli.com/) · [51taoli.com/exchanges](https://51taoli.com/exchanges/) · [51taoli.com/mcp-api](https://51taoli.com/mcp-api/) · [51taoli.com/subscription](https://51taoli.com/subscription/)
- **社群与小助手：** [官方社群 (@taoli51)](https://t.me/taoli51) · [官方公告 (@news_51taoli)](https://t.me/news_51taoli) · [问答与提醒机器人 (@taoli51_bot)](https://t.me/taoli51_bot)
- **文档与反馈：** [全部中文文档](docs/README.md) · [数据与暂无说明](docs/DATA-PRINCIPLES.md) · [GitHub Issues](https://github.com/yangshu2087/51taoli/issues/new/choose)
