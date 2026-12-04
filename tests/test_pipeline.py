import csv
import json
from pathlib import Path

from PIL import Image

from reseller.config import Settings
from reseller.listings import build_listings, fit
from reseller.photos import edit_photo
from reseller.pipeline import process_item
from reseller.pricing import choose_price, percentile, price_item, trim_outliers

DETAILS = {
    "title": "Patagonia Better Sweater Fleece Jacket Womens Medium Navy Blue Full Zip Outdoor Hiking Layer Extra Words",
    "brand": "Patagonia", "category": "Women > Jackets", "item_type": "Fleece jacket", "size": "M",
    "color": "Navy", "material": "Polyester", "condition": "good", "flaws": ["Light pilling on cuffs"],
    "description": "Cozy Patagonia fleece.", "keywords": ["patagonia", "fleece jacket"],
    "search_query": "Patagonia Better Sweater womens M", "estimated_price_low": 40,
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


def test_price_uses_low_side_of_comps():
    price, basis = choose_price([30, 35, 40, 45, 50, 55, 60], 0, 0, 0.25, 8)
    assert price == 38 and "eBay comps" in basis


def test_price_falls_back_to_estimate_and_respects_minimum():
    assert choose_price([], 40, 80, 0.25, 8)[0] == 50
    assert choose_price([], 1, 2, 0.25, 8)[0] == 8


def test_price_item_survives_ebay_error():
    class Broken:
        def search_prices(self, *a):
            raise RuntimeError("down")
    r = price_item(DETAILS, Settings(), Broken())
    assert r["price"] == 48 and "failed" in r["basis"]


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
    folder = tmp_path / "inbox" / "fleece"
    make_photo(folder / "a.jpg"); make_photo(folder / "b.png")
    out = tmp_path / "output"
    s = Settings(); s.remove_background = False; s.photo_size = 200
    r = process_item(folder, s, FakeDescriber(DETAILS), FakeComps([40, 45, 50, 55, 60, 65]), output=out)
    assert r["status"] == "ready" and r["pricing"]["price"] == 46
    item = out / r["sku"]
    assert len(list((item / "photos").glob("*.jpg"))) == 2
    assert json.loads((item / "listing.json").read_text())["listings"]["mercari"]["price"] == 46
    rows = list(csv.DictReader((out / "inventory.csv").open()))
    assert rows[0]["sku"] == r["sku"]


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
