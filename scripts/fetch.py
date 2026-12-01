#!/usr/bin/env python3
"""拉取一起AI 开放数据快照:data/pricing.json / data/index.json / data/meta.json。

标准库实现,零依赖;数据面契约见 https://17aitech.com/api/v1/openapi.json。
数据面未上线(meta 404)时优雅退出(exit 0),避免仓库在上线前挂红。

用法: python3 scripts/fetch.py
"""

import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://17aitech.com/api/v1"
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
UA = "ai-pricing-dataset/1.0 (+https://github.com/domonic18/ai-pricing-dataset)"
TIMEOUT = 120
MAX_PAGES = 200  # 分页保险丝:正常几十页以内,超出视为 nextCursor 异常
MIN_ITEMS = 10  # 快照完整性下限:低于此数疑似上游截断,拒收不覆盖


def get_json(path):
    req = urllib.request.Request(
        f"{BASE}{path}",
        headers={"User-Agent": UA, "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.load(resp)


def fetch_all_pricing():
    items, cursor, pages = [], None, 0
    while True:
        # 路径带尾斜杠:站点 trailingSlash 对无斜杠路径回 308,urllib 不自动跟
        page = get_json("/pricing/models/" + (f"?cursor={cursor}" if cursor else ""))
        items.extend(page["items"])
        cursor = page.get("nextCursor")
        pages += 1
        if cursor is None:
            return items
        if pages >= MAX_PAGES:
            raise RuntimeError(f"分页超过 {MAX_PAGES} 页仍未取尽,疑似 nextCursor 异常")


def require(cond, message):
    if not cond:
        raise RuntimeError(f"快照校验不过:{message}")


def validate_pricing(items):
    require(len(items) >= MIN_ITEMS, f"牌价行数 {len(items)} < {MIN_ITEMS},疑似上游截断")
    keys = {"slug", "display_name", "entry_price", "citation"}
    for it in items:
        missing = keys - it.keys()
        require(not missing, f"{it.get('slug', '?')} 缺字段 {sorted(missing)}")


def validate_index(payload):
    require(isinstance(payload.get("series"), list), "index.series 不是数组")
    require(isinstance(payload.get("models"), list), "index.models 不是数组")


def write_json(name, payload):
    target = DATA / name
    target.write_text(
        json.dumps(payload, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(f"  写入 {target.relative_to(ROOT)}")


def main():
    DATA.mkdir(exist_ok=True)
    snapshot_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    # 预检:数据面未上线时优雅退出,仓库不挂红
    try:
        meta = get_json("/meta/")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print("数据面 /api/v1/meta 尚未上线,本轮跳过(不上报失败)。")
            return 0
        raise

    pricing = fetch_all_pricing()
    validate_pricing(pricing)
    write_json("pricing.json", {"snapshot_at": snapshot_at, "count": len(pricing), "items": pricing})

    index = get_json("/index/daily/")
    validate_index(index)
    write_json("index.json", {"snapshot_at": snapshot_at, **index})

    write_json("meta.json", {"snapshot_at": snapshot_at, **meta})
    print(f"快照完成:{len(pricing)} 行牌价,截至 {snapshot_at}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
