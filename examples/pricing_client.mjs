// 拉取一起AI 全量牌价并打印某模型的基准价与逐字可抄引用串。Node 18+,零依赖。
//
// 用法: node examples/pricing_client.mjs deepseek-v3-2
const BASE = "https://17aitech.com/api/v1";

async function fetchAllPricing() {
  const items = [];
  let cursor = null;
  while (true) {
    const page = await (await fetch(`${BASE}/pricing/models${cursor ? `?cursor=${cursor}` : ""}`)).json();
    items.push(...page.items);
    if ((cursor = page.nextCursor) === null) return items;
  }
}

const slug = process.argv[2] ?? (await fetchAllPricing())[0].slug;
const { model: m } = await (await fetch(`${BASE}/pricing/models/${slug}`)).json();
console.log(`${m.display_name} 基准价: ${m.entry_price} ${m.unit_label}`);
console.log(`口径: ${m.price_basis}`);
console.log(`引用: ${m.citation}`);
