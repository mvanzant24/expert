from datetime import date

from reseller.analyze_sales import load, report, sell_through, suggest

TODAY = date(2026, 12, 5)
HEADER = "title,brand,category,price,original listed date,likes,sold date,sold price,cost\n"
ROWS = [
    "Fleece jacket,Patagonia,Jackets,54,2026-09-01,9,2026-09-10,50,5",   # sold in 9 days
    "Old blue sweater,Gap,Sweaters,30,2026-08-01,0,,,4",                 # stale, no likes
    "Liked boots,Nine West,Shoes,60,2026-08-01,7,,,10",                  # stale, likes
    "Tee,Old Navy,Tops,8,2026-08-01,1,,,1",                              # stale, low value
    "Bikini top,Roxy,Swim,25,2026-08-01,0,,,3",                          # stale, seasonal
    "New listing,Zara,Tops,20,2026-12-01,0,,,2",                         # not stale
]


def make(tmp_path):
    p = tmp_path / "sales.csv"
    p.write_text(HEADER + "\n".join(ROWS) + "\n")
    return load(p)


def test_sell_through_and_days(tmp_path):
    items = make(tmp_path)
    assert sell_through(items, TODAY, 30) == 1 / 5  # 5 items are 30+ days old; 1 sold within 30
    assert sell_through(items[-1:], TODAY, 30) is None


def test_decision_tree(tmp_path):
    by = {i["title"]: i for i in make(tmp_path)}
    assert suggest(by["Old blue sweater"], TODAY).startswith("FIX LISTING")
    assert suggest(by["Liked boots"], TODAY).startswith("PRICE")
    assert suggest(by["Tee"], TODAY).startswith("BUNDLE")
    assert suggest(by["Bikini top"], TODAY).startswith("HOLD")


def test_report_lists_only_stale(tmp_path):
    text = report(make(tmp_path), TODAY)
    assert "STALE ITEMS (60+ days unsold): 4" in text
    assert "New listing" not in text
    assert "Patagonia: 1 sold" in text
