import csv
import json
from pathlib import Path

from PIL import Image

from reseller.config import Settings
from reseller.listings import build_listings, fit
from reseller.photos import edit_photo
from reseller.pipeline import markdowns, process_item, read_cost
from reseller.pricing import markdown_price, percentile, price_item, profit, profit_floor, trim_outliers

DETAILS = {
    "title": "Patagonia Better Sweater Fleece Jacket Womens Medium Navy Blue Full Zip Outdoor Hiking Layer Extra Words",
    "brand": "Patagonia", "category": "Women > Jackets", "item_type": "Fleece jacket", "size": "M",
    "color": "Navy", "material": "Polyester", "condition": "good", "flaws": ["Light pilling on cuffs"],
    "description": "Cozy Patagonia fleece.", "keywords": ["patagonia", "fleece jacket"],
    "search_query": "Patagonia Better Sweater womens M", "poshmark_typical_price": 60,
    "poshmark_comps_found": 8, "estimated_price_low": 40,
    "estimated_price_high": 70, "confidence": "high", "review_reasons": [],
}


class FakeDescriber:
    def __init__(self, details):
        self.details = details

    def describe(self, photos):
        assert photos
        return dict(self.details)


class FakeComps:
    def __init__(self, prices):
        self.prices = prices

    def search_prices(self, query, condition):
        return self.prices


def make_photo(path: Path, size=(400, 600)):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", size, (200, 30, 30)).save(path)
    return path


def test_percentile_and_outliers():
    assert percentile([10, 20, 30, 40, 50], 0.25) == 20
    assert 1000 not in trim_outliers([20, 22, 25, 27, 30, 1000])


def test_price_is_10_percent_under_poshmark():
    r = price_item(DETAILS, Settings(), None, cost=5)
    assert r["market_price"] == 60 and r["price"] == 54 and not r["low_margin"]
    assert "Poshmark" in r["basis"]


def test_falls_back_to_ebay_median_then_estimate():
    no_posh = dict(DETAILS, poshmark_typical_price=0, poshmark_comps_found=0)
    r = price_item(no_posh, Settings(), FakeComps([40, 45, 50, 55, 60]), cost=0)
    assert r["market_price"] == 50 and r["price"] == 45
    r = price_item(no_posh, Settings(), None, cost=0)
    assert r["market_price"] == 55 and "AI estimate" in r["basis"]


def test_profit_floor_always_keeps_small_profit():
    s = Settings()
    for cost in [0, 2, 5, 10, 25, 80]:
        floor = profit_floor(cost, s)
        assert profit(floor, cost, s) >= s.min_profit
        assert profit(floor - 1, cost, s) < s.min_profit or floor - 1 < s.min_price


def test_cheap_item_with_high_cost_gets_floor_and_review_flag():
    cheap = dict(DETAILS, poshmark_typical_price=14, poshmark_comps_found=5)
    r = price_item(cheap, Settings(), None, cost=10)
    assert r["low_margin"] and r["price"] == r["floor"] and r["est_profit"] >= 3


def test_price_item_survives_ebay_error():
    class Broken:
        def search_prices(self, *a):
            raise RuntimeError("down")
    r = price_item(dict(DETAILS, poshmark_comps_found=0), Settings(), Broken(), cost=0)
    assert r["price"] == 50 and "failed" in r["basis"]


def test_markdowns_step_down_but_never_below_floor():
    s = Settings()
    assert markdown_price(50, 20, 5, s) == (50, "hold")
    assert markdown_price(50, 20, 14, s)[0] == 45
    assert markdown_price(50, 20, 30, s)[0] == 40
    assert markdown_price(25, 20, 45, s)[0] == 20
    assert "clearance" in markdown_price(50, 20, 60, s)[1]


def test_read_cost(tmp_path):
    a = tmp_path / "blue sweater $4.50"; a.mkdir()
    b = tmp_path / "jeans"; b.mkdir(); (b / "cost.txt").write_text("6")
    c = tmp_path / "hat 2024"; c.mkdir()
    assert read_cost(a) == 4.5 and read_cost(b) == 6 and read_cost(c) is None


def test_titles_fit_platform_limits():
    listings = build_listings("SKU1", DETAILS, 40)
    assert len(listings["ebay"]["title"]) <= 80
    assert listings["depop"]["title"] == "" and "#patagonia" in listings["depop"]["description"]
    assert "Light pilling" in listings["poshmark"]["description"]
    assert fit("a " * 100, 10).strip() == "a a a a a"


def test_edit_photo_makes_white_square(tmp_path):
    out = edit_photo(make_photo(tmp_path / "in.jpg"), tmp_path / "out.jpg", size=300, remove_background=False)
    img = Image.open(out)
    assert img.size == (300, 300)
    assert img.getpixel((2, 2))[0] > 240  # padded with white


def test_process_item_end_to_end(tmp_path):
    folder = tmp_path / "inbox" / "fleece $5"
    make_photo(folder / "a.jpg"); make_photo(folder / "b.png")
    out = tmp_path / "output"
    s = Settings(); s.remove_background = False; s.photo_size = 200
    r = process_item(folder, s, FakeDescriber(DETAILS), FakeComps([40, 45, 50, 55, 60, 65]), output=out)
    assert r["status"] == "ready" and r["pricing"]["price"] == 54 and r["pricing"]["cost"] == 5
    item = out / r["sku"]
    assert len(list((item / "photos").glob("*.jpg"))) == 2
    assert json.loads((item / "listing.json").read_text())["listings"]["mercari"]["price"] == 54
    rows = list(csv.DictReader((out / "inventory.csv").open()))
    assert rows[0]["sku"] == r["sku"]
    cp = (item / "copy-paste.txt").read_text()
    paste, private = cp.split("PRIVATE - DO NOT PASTE")
    assert "lowest offer to accept" in private and "Cost:" not in paste and "profit" not in paste.lower()
    from datetime import date, timedelta
    md = markdowns(s, out, today=date.today() + timedelta(days=31))
    row = next(csv.DictReader(md.open()))
    assert float(row["new_price"]) == 43


def test_uncertain_items_are_held_for_review_and_not_published(tmp_path):
    folder = tmp_path / "bag"; make_photo(folder / "a.jpg")
    published = []

    class Pub:
        def publish(self, *a):
            published.append(a)
    s = Settings(); s.remove_background = False; s.photo_size = 200
    d = dict(DETAILS, review_reasons=["Possible counterfeit Louis Vuitton"])
    r = process_item(folder, s, FakeDescriber(d), None, Pub(), output=tmp_path / "out")
    assert r["status"] == "needs_review" and not published


def test_free_shipping_adds_label_to_price_and_floor():
    s = Settings()
    d = dict(DETAILS, estimated_weight_oz=20)  # -> $9.50 label
    buyer = price_item(d, s, None, cost=5)
    free = price_item(d, s, None, cost=5, free_shipping=True)
    assert buyer["ship_cost"] == 9.5
    assert free["platforms"]["ebay"]["price"] == buyer["platforms"]["ebay"]["price"] + 10
    assert free["platforms"]["ebay"]["floor"] > buyer["platforms"]["ebay"]["floor"]
    assert free["platforms"]["ebay"]["shipping"] == "seller"


def test_every_platform_keeps_min_profit_in_every_shipping_mode():
    s = Settings()
    for cost in [0, 3, 12, 40]:
        for free in [False, True]:
            for w in [6, 30, 100]:
                r = price_item(dict(DETAILS, estimated_weight_oz=w, poshmark_typical_price=10), s, None, cost, free)
                for name, pl in r["platforms"].items():
                    assert pl["est_profit"] >= s.min_profit, (name, cost, free, w, pl)


def test_facebook_is_local_pickup_with_no_fees_or_shipping():
    r = price_item(DETAILS, Settings(), None, cost=5, free_shipping=True)
    fb = r["platforms"]["facebook"]
    assert fb["shipping"] == "local" and fb["est_profit"] == fb["price"] - 5


def test_ebay_fee_includes_buyer_paid_shipping():
    from reseller.pricing import platform_fee
    p = Settings().fees["platforms"]["ebay"]
    assert round(platform_fee(25, 8, p), 2) == round(33 * 0.136 + 0.40, 2)


def _settings(**kw):
    s = Settings(); s.remove_background = False; s.photo_size = 200
    for k, v in kw.items():
        setattr(s, k, v)
    return s


def test_poshmark_flat_label_buyer_pays_regardless_of_weight():
    for w in [4, 30, 79]:
        pm = price_item(dict(DETAILS, estimated_weight_oz=w), Settings(), None, cost=5)["platforms"]["poshmark"]
        assert pm["you_pay_shipping"] == 0 and pm["price"] == 54


def test_poshmark_shipping_discount_is_absorbed_not_added_to_price():
    s = _settings(poshmark_ship_discount=2.0)
    pm = price_item(DETAILS, s, None, cost=5)["platforms"]["poshmark"]
    assert pm["price"] == 54 and pm["you_pay_shipping"] == 2.0
    assert pm["est_profit"] == round(54 - 54 * 0.20 - 5 - 0.75 - 2.0, 2)
    # Free ship on Poshmark: you cover the full $6.99, price unchanged, floor still protects you
    pm = price_item(dict(DETAILS, poshmark_typical_price=12), Settings(), None, cost=5, free_shipping=True)["platforms"]["poshmark"]
    assert pm["you_pay_shipping"] == 6.99 and pm["est_profit"] >= 3


def test_over_5_lb_is_flagged(tmp_path):
    folder = tmp_path / "lamp"; make_photo(folder / "a.jpg")
    r = process_item(folder, _settings(), FakeDescriber(dict(DETAILS, estimated_weight_oz=96)), output=tmp_path / "o")
    assert r["status"] == "needs_review" and any("5 lb" in x for x in r["details"]["review_reasons"])


def test_summer_items_held_and_folder_tag_overrides(tmp_path):
    out = tmp_path / "o"
    a = tmp_path / "linen shorts"; make_photo(a / "a.jpg")
    r = process_item(a, _settings(), FakeDescriber(dict(DETAILS, season="summer")), output=out)
    assert r["status"] == "hold_for_spring"
    b = tmp_path / "tank top #winter"; make_photo(b / "a.jpg")
    r = process_item(b, _settings(), FakeDescriber(dict(DETAILS, season="summer")), output=out)
    assert r["status"] == "ready" and r["details"]["season"] == "winter"


def test_release_held_items_when_season_no_longer_held(tmp_path):
    from reseller.pipeline import release
    out = tmp_path / "o"
    a = tmp_path / "sandals"; make_photo(a / "a.jpg")
    r = process_item(a, _settings(), FakeDescriber(dict(DETAILS, season="summer")), output=out)
    assert release(_settings(), out) == []                      # still summer-held
    assert release(_settings(hold_seasons=""), out) == [r["sku"]]
    row = next(csv.DictReader((out / "inventory.csv").open()))
    assert row["status"] == "ready"
    assert json.loads((out / r["sku"] / "listing.json").read_text())["status"] == "ready"


def test_holiday_note_until_end_date_and_not_on_local_pickup():
    from datetime import date
    from reseller.pipeline import holiday_note
    s = Settings()
    assert "Dec 15" in holiday_note(s, date(2026, 12, 10)) and holiday_note(s, date(2026, 12, 16)) == ""
    listings = build_listings("S", DETAILS, price_item(DETAILS, s, None, 5), "Order by Dec 15")
    assert "Order by Dec 15" in listings["poshmark"]["description"]
    assert "Order by Dec 15" not in listings["facebook"]["description"]
    assert "guarantee" not in s.holiday_note.lower()


def test_old_inventory_csv_is_upgraded(tmp_path):
    out = tmp_path / "o"; out.mkdir()
    (out / "inventory.csv").write_text("sku,status,title\nOLD1,ready,Old item\n")
    a = tmp_path / "coat"; make_photo(a / "a.jpg")
    process_item(a, _settings(), FakeDescriber(DETAILS), output=out)
    rows = list(csv.DictReader((out / "inventory.csv").open()))
    assert [r["sku"] for r in rows][0] == "OLD1" and "season" in rows[0] and len(rows) == 2


def test_holiday_items_mark_down_faster_and_never_below_floor():
    from datetime import date
    s = Settings(); d = date(2026, 12, 10)
    assert markdown_price(40, 20, 6, s, "holiday", d) == (40, "hold")
    assert markdown_price(40, 20, 7, s, "holiday", d)[0] == 36
    assert markdown_price(40, 20, 14, s, "holiday", d)[0] == 32
    assert markdown_price(22, 20, 14, s, "holiday", d)[0] == 20
    assert markdown_price(40, 20, 7, s, "winter", d) == (40, "hold")   # regular items keep the slower schedule


def test_holiday_items_pulled_on_dec_22_and_released_nov_1(tmp_path):
    from datetime import date
    from reseller.pipeline import release
    s = _settings(); out = tmp_path / "o"
    a = tmp_path / "ornaments #holiday"; make_photo(a / "a.jpg")
    r = process_item(a, s, FakeDescriber(DETAILS), output=out)
    assert r["status"] == "ready"
    rows = list(csv.DictReader((out / "inventory.csv").open()))
    # Dec 21: still selling; Dec 22: pull
    markdowns(s, out, today=date(2026, 12, 21))
    assert next(csv.DictReader((out / "inventory.csv").open()))["status"] == "ready"
    md = next(csv.DictReader(markdowns(s, out, today=date(2026, 12, 22)).open()))
    assert md["action"].startswith("pull_and_store") and float(md["new_price"]) == float(rows[0]["price"])
    assert next(csv.DictReader((out / "inventory.csv").open()))["status"] == "hold_holiday"
    # Not released in summer; released Nov 1
    assert release(s, out, today=date(2027, 7, 1)) == []
    assert release(s, out, today=date(2027, 11, 1)) == [r["sku"]]


def test_new_holiday_items_held_after_pull_date():
    from datetime import date
    s = Settings()
    assert s.season_is_held("holiday", date(2026, 12, 22)) and s.season_is_held("holiday", date(2027, 3, 1))
    assert not s.season_is_held("holiday", date(2026, 12, 21)) and not s.season_is_held("holiday", date(2027, 11, 1))
    assert not s.season_is_held("winter", date(2027, 3, 1))
