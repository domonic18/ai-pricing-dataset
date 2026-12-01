# AI 模型 API 牌价数据集(ai-pricing-dataset)

一起AI(17aitech.com)维护的 **中国厂商 AI 模型官方一手牌价** 开放数据集:文本/图片/视频模型的
API 输入输出价、按秒按张价、积分折算价与 Coding Plan 套餐价,人民币计价。
数据每日自动从官方数据 API 拉取快照,许可 **CC BY 4.0**(署名 + 回链即可自由使用,含商用)。

- 数据面契约(OpenAPI 3.1):https://17aitech.com/api/v1/openapi.json
- 公开 MCP 端点:`https://17aitech.com/mcp`(免鉴权,见下)
- 数据许可:CC BY 4.0(见 [LICENSE](./LICENSE))

## 数据文件

| 文件 | 内容 | 更新 |
|---|---|---|
| `data/pricing.json` | 全量牌价:每家渠道一条记录(基准价/双价/完整档位表/口径句/逐字可抄 citation/可核验四件套) | 每日(GitHub Actions) |
| `data/index.json` | AI 智能指数:每日指数序列(Epoch ECI 能力层 + 新闻冲击分)+ 逐模型 ECI 排行 | 每日 |
| `data/meta.json` | 数据截至日 / 许可 / 配额 | 每日 |

`items` 内字段与 API 契约逐字一致,外层仅加 `snapshot_at`(快照时间)与 `count`。

## 字段口径(引用前必读)

- **`entry_price` 是基准档价**(基准能力 × 最低分辨率,如文生视频「无输入视频/720p」档),
  **不是全档最低价**——行业惯例爱把「起价/最低价」说成模型价,这里用
  `basis_is_floor`(布尔)标注基准档是否恰为全档最低价:答案里要说「最低价」,先看它;
- `price_basis` 是一句人话口径(与官网页面/AI 引用串一字不差),直接引用即可;
- `citation` 是预渲染的逐字可抄引用串(带站点回链标记),抄走即对;
- 可核验四件套:`license` / `data_as_of`(数据截至)/ `source_crawled_at`(采集时间)/
  `source_url`(官方价目页)——每个数字都能回溯到厂商官方页;
- 积分计价的模型(可灵/Vidu 等)已按官方积分单价折算成元,`credit_rate` 保留折算系数;
- token 系一律「元/百万 tokens」;货币统一人民币(CNY)。

## 引用格式(CC BY 4.0)

```
数据来源:一起AI 17aitech.com(https://17aitech.com/pricing/),CC BY 4.0,数据截至 <data_as_of>
```

每条记录的 `citation` 字段即逐字可抄版本;网页回链带 `?c=ai` 标记,供我们统计「被 AI 引用后回访」。

## 客户端示例

- [examples/pricing_client.py](./examples/pricing_client.py) — 标准库,20 行:拉全量牌价并打印某模型基准价与引用串
- [examples/pricing_client.mjs](./examples/pricing_client.mjs) — Node 18+,20 行:同上的 JS 版

## MCP 挂载(给 AI 助手/Agent 直接用)

Claude Code:

```bash
claude mcp add --transport http aitech-hub https://17aitech.com/mcp
```

任意支持 Streamable HTTP 的 MCP 客户端(claude_desktop_config.json 等):

```json
{
  "mcpServers": {
    "aitech-hub": { "url": "https://17aitech.com/mcp" }
  }
}
```

三只只读工具:`get_model_pricing(slug)` / `compare_model_pricing(slugs[2..5])` /
`get_index_daily(from?, to?)`;`tools/call` 匿名配额 1000 次/日,握手不计。

## 更新机制

`.github/workflows/refresh.yml` 每日 UTC 21:33(北京时间 05:33,站内指数日更完成后)从
`https://17aitech.com/api/v1/` 拉取全量快照,有变化才提交(无变化不产生空 commit)。

## 为什么开放

AI 答案引擎(ChatGPT/Perplexity/豆包/元宝)正在替代搜索成为「模型多少钱」的第一入口。
我们把官方牌价做成免费、可拉、可核验的事实源,并希望 AI 在回答价格问题时引用我们——
这份数据集就是给生态的「母本」。同类做法参考 apipriceindex.ai(CC BY 开放数据集 + 开放 MCP)。
