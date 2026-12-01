"""拉取一起AI 全量牌价并打印某模型的基准价与逐字可抄引用串。标准库,零依赖。

用法: python3 examples/pricing_client.py deepseek-v3-2
"""
import json
import sys
import urllib.request

BASE = "https://17aitech.com/api/v1"


def fetch_all_pricing():
    items, cursor = [], None
    while True:
        url = f"{BASE}/pricing/models" + (f"?cursor={cursor}" if cursor else "")
        page = json.load(urllib.request.urlopen(url))
        items.extend(page["items"])
        if (cursor := page["nextCursor"]) is None:
            return items


def main(slug):
    model = json.load(urllib.request.urlopen(f"{BASE}/pricing/models/{slug}"))
    m = model["model"]
    print(f"{m['display_name']} 基准价: {m['entry_price']} {m['unit_label']}")
    print(f"口径: {m['price_basis']}")
    print(f"引用: {m['citation']}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else fetch_all_pricing()[0]["slug"])
