"""Read a sales/closet CSV and print what sells, what is stale, and what to do about each stale item.

Usage:  python -m reseller.analyze_sales path/to/sales.csv [--today 2026-12-05]
Works with the Poshmark template (Docs/christmas-2026/stale-inventory-plan.md) or reseller/output/inventory.csv.
"""
import argparse
import csv
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

STALE_DAYS = 60
FEW_LIKES = 2          # this many likes or fewer = "nobody is looking"
LOW_VALUE = 12         # asking price at or under this = bundle or donate
PROFIT_FLOOR = 3.0
SUPPLIES = 0.75
SUMMER_WORDS = ("swim", "bikini", "shorts", "sandal", "tank", "sundress", "linen")
VINTAGE_WORDS = ("vintage", "y2k", "90s", "80s", "retro", "streetwear")
EBAY_BRANDS = ("nike", "lego", "pokemon", "levi", "carhartt", "patagonia", "coach", "north face")  # starter list, edit freely
ALIASES = {
    "listed_date": ("listed_date", "original listed date", "listed date"),
    "sold_date": ("sold_date", "sold date"),
    "sold_price": ("sold_price", "sold price"),
}


def _get(row: dict, key: str) -> str:
    for name in ALIASES.get(key, (key,)):
        if row.get(name) not in (None, ""):
            return str(row[name]).strip()
    return ""


def _num(text: str, default: float = 0.0) -> float:
    try:
        return float(text.replace("$", "").replace(",", ""))
    except ValueError:
        return default


def _day(text: str):
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    return None


def load(path: Path) -> list[dict]:
    items = []
    for row in csv.DictReader(path.open(newline="")):
        row = {k.strip().lower(): v for k, v in row.items() if k}
        status = row.get("status", "").lower()
        sold_on = _day(_get(row, "sold_date"))
        items.append({
            "title": row.get("title", ""), "brand": row.get("brand", "") or "(none)",
            "category": row.get("category", "") or "(none)", "season": row.get("season", "").lower(),
            "price": _num(row.get("price", "")), "cost": _num(row.get("cost", "")),
            "floor": _num(row.get("floor", ""), -1), "likes": int(_num(row.get("likes", ""))),
            "listed": _day(_get(row, "listed_date")), "sold_on": sold_on,
            "sold_price": _num(_get(row, "sold_price")),
            "sold": bool(sold_on) or status == "sold",
        })
    return items


def sell_through(items: list[dict], today: date, window: int):
    """Of items listed at least `window` days ago, the share that sold within `window` days. None if no data."""
    old = [i for i in items if i["listed"] and (today - i["listed"]).days >= window]
    if not old:
        return None
    won = [i for i in old if i["sold"] and i["sold_on"] and (i["sold_on"] - i["listed"]).days <= window]
    return len(won) / len(old)


def days_to_sale(items: list[dict]):
    d = [(i["sold_on"] - i["listed"]).days for i in items if i["sold"] and i["sold_on"] and i["listed"]]
    return sum(d) / len(d) if d else None


def floor_price(i: dict) -> float:
    if i["floor"] >= 0:
        return i["floor"]
    fee = 0.8 if i["price"] >= 15 else 1.0
    return round((i["cost"] + SUPPLIES + PROFIT_FLOOR + (0 if fee == 0.8 else 2.95)) / fee, 2)


def suggest(i: dict, today: date) -> str:
    """The decision tree from Docs/christmas-2026/stale-inventory-plan.md."""
    title = i["title"].lower()
    in_winter = today.month in (11, 12, 1, 2)
    if i["season"] == "summer" or (any(w in title for w in SUMMER_WORDS) and in_winter):
        return "HOLD: seasonal. Store it and relist in spring."
    if i["price"] <= LOW_VALUE:
        return "BUNDLE or DONATE: low value. Make a 3-for-$X lot, or donate or send to ThredUp."
    days = (today - i["listed"]).days
    floor = floor_price(i)
    if i["likes"] <= FEW_LIKES:
        base = "FIX LISTING: no interest. Retake photos (light, full item, flaws), rewrite title with brand + type + size, check category, then relist."
    else:
        new = max(round(i["price"] * 0.9, 2), floor)
        base = f"PRICE: liked but not bought. Drop 10%+ to about ${new:.0f} (floor ${floor:.0f}) and send Offer to Likers."
        if new >= i["price"]:
            base = f"PRICE: already at floor (${floor:.0f}). Bundle, or donate."
    if days >= 90:
        brand = i["brand"].lower()
        if any(w in title for w in VINTAGE_WORDS):
            base += " Also try Depop (vintage/young buyers)."
        elif any(b in brand for b in EBAY_BRANDS):
            base += " Also try eBay (brand buyers search there)."
        else:
            base += " Also try Mercari, or Vinted (list by hand; no seller fee)."
    return base


def pct(x):
    return "n/a (not enough data)" if x is None else f"{x:.0%}"


def report(items: list[dict], today: date) -> str:
    out = [f"Report for {today}  ({len(items)} items)", ""]
    sold = [i for i in items if i["sold"]]
    out.append("SELL-THROUGH (share of items old enough that sold within the window)")
    for w in (30, 60, 90):
        out.append(f"  {w} days: {pct(sell_through(items, today, w))}")
    d = days_to_sale(items)
    out.append(f"AVG DAYS TO SALE: {'n/a' if d is None else f'{d:.0f}'}")
    liked = [i["likes"] for i in sold if i["likes"]]
    out.append(f"AVG LIKES BEFORE A SALE: {'n/a' if not liked else f'{sum(liked) / len(liked):.1f}'}")
    for label, key in (("CATEGORY", "category"), ("BRAND", "brand")):
        groups = defaultdict(list)
        for i in sold:
            groups[i[key]].append(i["sold_price"] or i["price"])
        out += ["", f"TOP {label}S BY SALES (count, avg sold price)"]
        for name, prices in sorted(groups.items(), key=lambda kv: -len(kv[1]))[:5]:
            out.append(f"  {name}: {len(prices)} sold, ${sum(prices) / len(prices):.0f} avg")
        if not groups:
            out.append("  no sold items yet")
    stale = sorted((i for i in items if not i["sold"] and i["listed"] and (today - i["listed"]).days >= STALE_DAYS),
                   key=lambda i: i["listed"])
    out += ["", f"STALE ITEMS ({STALE_DAYS}+ days unsold): {len(stale)}"]
    for i in stale:
        out.append(f"  - {i['title'][:50]} | {(today - i['listed']).days}d | {i['likes']} likes | ${i['price']:.0f}")
        out.append(f"      {suggest(i, today)}")
    return "\n".join(out)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv_path", type=Path, nargs="?", default=Path("reseller/output/inventory.csv"))
    p.add_argument("--today", default=None, help="YYYY-MM-DD (default: today)")
    a = p.parse_args()
    today = _day(a.today) if a.today else date.today()
    print(report(load(a.csv_path), today))


if __name__ == "__main__":
    main()
