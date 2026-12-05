"""Photo folder in -> edited photos, description, low-side price, listings for every platform out.

Usage:
    python -m reseller.pipeline process inbox/blue-sweater
    python -m reseller.pipeline watch inbox            # runs forever, handles each new item folder
    python -m reseller.pipeline process inbox/x --publish-ebay
"""
import argparse
import csv
import json
import re
import secrets
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

from .config import Settings
from .listings import build_listings
from .photos import edit_all, find_photos
from .pricing import EbayComps, price_item

OUTPUT = Path("output")
CSV_FIELDS = ["sku", "status", "season", "listed_date", "title", "price", "floor", "market_price", "cost", "est_profit",
              "weight_oz", "ship_cost", "free_shipping", "platform_prices", "price_basis", "brand", "size", "color", "condition",
              "category", "photos_folder", "ebay_listing_id", "review_reasons"]


def new_sku() -> str:
    return datetime.now().strftime("R%y%m%d-%H%M%S-") + secrets.token_hex(2).upper()


SEASONS = ("winter", "holiday", "summer", "new-year", "all-season")


def read_season(folder: Path) -> str | None:
    """Override the AI's season with a tag in the folder name, e.g. "denim jacket #winter"."""
    name = folder.name.lower()
    return next((x for x in SEASONS if f"#{x}" in name), None)


def holiday_note(settings: Settings, today=None) -> str:
    today = today or datetime.now().date()
    if not settings.holiday_note or not settings.holiday_note_until:
        return ""
    return settings.holiday_note if today <= datetime.fromisoformat(settings.holiday_note_until).date() else ""


def hold_status(season: str) -> str:
    return "hold_for_spring" if season == "summer" else f"hold_{season}"


def read_free_shipping(folder: Path) -> bool:
    """Put "free ship" in the folder name (or a free_shipping.txt file) to include shipping in the price."""
    return "free ship" in folder.name.lower() or (folder / "free_shipping.txt").exists()


def read_cost(folder: Path) -> float | None:
    """What you paid: put it in the folder name ("blue sweater $4") or in a cost.txt file."""
    f = folder / "cost.txt"
    if f.exists():
        m = re.search(r"(\d+(?:\.\d{1,2})?)", f.read_text())
    else:
        m = re.search(r"\$\s*(\d+(?:\.\d{1,2})?)", folder.name)
    return float(m.group(1)) if m else None


def process_item(folder: Path, settings: Settings, describer, comps_source=None, publisher=None,
                 output: Path = OUTPUT) -> dict:
    photos = find_photos(folder)
    if not photos:
        raise ValueError(f"No photos in {folder}")
    sku = new_sku()
    item_dir = output / sku
    edited = edit_all(photos, item_dir / "photos", settings.photo_size, settings.remove_background)

    details = dict(describer.describe(edited))
    details["review_reasons"] = list(details.get("review_reasons", []))
    details["season"] = read_season(folder) or details.get("season", "all-season")
    pricing = price_item(details, settings, comps_source, read_cost(folder), read_free_shipping(folder))
    listings = build_listings(sku, details, pricing, holiday_note(settings))
    details["review_reasons"].extend(pricing.get("warnings", []))

    if pricing["low_margin"]:
        details["review_reasons"].append(
            f"Low margin: market ~${pricing['market_price']:.0f}, but the profit floor is ${pricing['floor']:.0f}. "
            "Consider bundling, ThredUp or donating.")
    needs_review = details["confidence"] == "low" or bool(details["review_reasons"])
    held = settings.season_is_held(details["season"], datetime.now().date())
    status = "needs_review" if needs_review else hold_status(details["season"]) if held else "ready"
    result = {"sku": sku, "source_folder": str(folder), "details": details, "pricing": pricing,
              "listings": listings, "status": status, "ebay": None}

    if publisher is not None and status == "ready":
        urls = [f"{settings.photo_public_base_url.rstrip('/')}/{sku}/photos/{p.name}" for p in edited]
        try:
            result["ebay"] = publisher.publish(listings["ebay"], details, urls)
            result["status"] = "listed_on_ebay"
        except Exception as e:  # noqa: BLE001
            result["ebay"] = {"error": str(e)}
            result["status"] = "ebay_failed"

    (item_dir / "listing.json").write_text(json.dumps(result, indent=2))
    (item_dir / "copy-paste.txt").write_text(_copy_paste(listings, pricing))
    _append_csv(output / "inventory.csv", result, item_dir)
    return result


def _copy_paste(listings: dict, pricing: dict) -> str:
    """Paste-ready text first; private numbers (cost, floor, profit) in a separate block at the end."""
    order = sorted(listings, key=lambda k: k != "poshmark")  # Poshmark first
    parts = []
    for platform in order:
        l, pl = listings[platform], pricing["platforms"][platform]
        parts += [f"===== {platform.upper()} =====", f"PRICE: ${pl['price']:.0f}"]
        if l["title"]:
            parts += ["TITLE:", l["title"]]
        parts += ["DESCRIPTION:", l["description"], ""]
    parts += ["#" * 44, "PRIVATE - DO NOT PASTE INTO A LISTING", "#" * 44,
              f"Market: ~${pricing['market_price']:.0f} ({pricing['basis']})",
              f"Cost: ${pricing['cost']:.2f}   Est. weight: {pricing['weight_oz']:.0f} oz   Label: ~${pricing['ship_cost']:.2f}"]
    for platform in order:
        pl = pricing["platforms"][platform]
        parts.append(f"{platform}: lowest offer to accept ${pl['floor']:.0f}   shipping {pl['shipping']} "
                     f"(you pay ${pl['you_pay_shipping']:.2f})   est. profit ${pl['est_profit']:.2f}")
    return "\n".join(parts) + "\n"


def _read_rows(path: Path) -> list[dict]:
    return list(csv.DictReader(path.open())) if path.exists() else []


def _write_rows(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore", restval="")
        w.writeheader()
        w.writerows(rows)


def _append_csv(path: Path, r: dict, item_dir: Path) -> None:
    if path.exists():
        with path.open() as f:
            header = next(csv.reader(f), [])
        if header != CSV_FIELDS:  # older file: rewrite it with the new columns
            _write_rows(path, _read_rows(path))
    new = not path.exists()
    with path.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        if new:
            w.writeheader()
        d, eb = r["details"], r["ebay"] or {}
        p = r["pricing"]
        w.writerow({"sku": r["sku"], "status": r["status"], "season": d.get("season", ""), "listed_date": datetime.now().date().isoformat(),
                    "title": r["listings"]["ebay"]["title"], "price": p["price"], "floor": p["floor"],
                    "market_price": p["market_price"], "cost": p["cost"], "est_profit": p["est_profit"],
                    "weight_oz": p["weight_oz"], "ship_cost": p["ship_cost"], "free_shipping": p["free_shipping"],
                    "platform_prices": "; ".join(f"{k} ${v['price']:.0f}" for k, v in p["platforms"].items()),
                    "price_basis": p["basis"], "brand": d["brand"],
                    "size": d["size"], "color": d["color"], "condition": d["condition"], "category": d["category"],
                    "photos_folder": str(item_dir / "photos"), "ebay_listing_id": eb.get("listing_id", ""),
                    "review_reasons": "; ".join(d["review_reasons"])})


def build_services(settings: Settings, publish_ebay: bool):
    from .describe import ClaudeDescriber

    describer = ClaudeDescriber(settings.claude_model, poshmark_search=settings.poshmark_web_search)
    comps = EbayComps(settings) if settings.ebay_can_price else None
    publisher = None
    if publish_ebay:
        if not settings.ebay_can_publish:
            sys.exit("eBay publishing needs the EBAY_* settings and PHOTO_PUBLIC_BASE_URL. See Docs/listing-automation.md.")
        from .ebay_publish import EbayPublisher
        publisher = EbayPublisher(settings)
    return describer, comps, publisher


def _folder_is_settled(folder: Path, seconds: int) -> bool:
    """True once no photo has changed for `seconds` (the phone finished uploading)."""
    photos = find_photos(folder)
    return bool(photos) and time.time() - max(p.stat().st_mtime for p in photos) > seconds


def watch(inbox: Path, settings: Settings, publish_ebay: bool, settle: int = 90, poll: int = 30) -> None:
    describer, comps, publisher = build_services(settings, publish_ebay)
    done_dir = inbox / "_done"
    failed_dir = inbox / "_failed"
    print(f"Watching {inbox} - drop one folder of photos per item.")
    while True:
        for folder in sorted(p for p in inbox.iterdir() if p.is_dir() and not p.name.startswith(("_", "."))):
            if not _folder_is_settled(folder, settle):
                continue
            try:
                r = process_item(folder, settings, describer, comps, publisher)
                print(f"{r['sku']}: {r['status']} - {r['listings']['ebay']['title']} - ${r['pricing']['price']:.0f}")
                dest = done_dir
            except Exception as e:  # noqa: BLE001
                print(f"FAILED {folder.name}: {e}")
                dest = failed_dir
            dest.mkdir(exist_ok=True)
            shutil.move(str(folder), str(dest / folder.name))
        time.sleep(poll)


def markdowns(settings: Settings, output: Path = OUTPUT, today=None) -> Path:
    """Write output/markdowns.csv: price drops for unsold items, ready for a bulk price edit.

    Holiday items mark down faster; from the pull date they are listed as pull_and_store
    and marked hold_holiday in inventory.csv so `release` brings them back next season.
    """
    from .pricing import markdown_price

    today = today or datetime.now().date()
    path = output / "inventory.csv"
    rows = _read_rows(path)
    out = output / "markdowns.csv"
    pulled = False
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sku", "title", "season", "days_listed", "original_price", "new_price", "floor", "action"])
        w.writeheader()
        for r in rows:
            if r["status"] in ("sold", "needs_review") or r["status"].startswith("hold") or not r.get("listed_date"):
                continue
            days = (today - datetime.fromisoformat(r["listed_date"]).date()).days
            season = r.get("season", "")
            new, action = markdown_price(float(r["price"]), float(r["floor"]), days, settings, season, today)
            if action == "hold":
                continue
            w.writerow({"sku": r["sku"], "title": r["title"], "season": season, "days_listed": days,
                        "original_price": r["price"], "new_price": new, "floor": r["floor"], "action": action})
            if action.startswith("pull_and_store"):
                r["status"] = "hold_holiday"
                pulled = True
    if pulled:
        _write_rows(path, rows)
    return out


def release(settings: Settings, output: Path = OUTPUT, publisher=None, today=None) -> list[str]:
    """Release held items whose season is no longer held (summer items in spring, holiday items from Nov 1)."""
    today = today or datetime.now().date()
    path = output / "inventory.csv"
    rows = _read_rows(path)
    released = []
    for row in rows:
        if not row["status"].startswith("hold") or settings.season_is_held(row.get("season", ""), today):
            continue
        item_dir = output / row["sku"]
        data = json.loads((item_dir / "listing.json").read_text())
        status = "ready"
        if publisher is not None:
            photos = sorted((item_dir / "photos").glob("*.jpg"))
            urls = [f"{settings.photo_public_base_url.rstrip('/')}/{row['sku']}/photos/{p.name}" for p in photos]
            try:
                data["ebay"] = publisher.publish(data["listings"]["ebay"], data["details"], urls)
                status = "listed_on_ebay"
                row["ebay_listing_id"] = data["ebay"].get("listing_id", "")
            except Exception as e:  # noqa: BLE001
                data["ebay"] = {"error": str(e)}
                status = "ebay_failed"
        data["status"] = row["status"] = status
        row["listed_date"] = today.isoformat()  # markdown clock starts when it goes live
        (item_dir / "listing.json").write_text(json.dumps(data, indent=2))
        released.append(row["sku"])
    _write_rows(path, rows)
    return released


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="Reseller photo-to-listing pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("process", help="Process one item folder")
    p.add_argument("folder", type=Path)
    w = sub.add_parser("watch", help="Watch an inbox folder forever")
    w.add_argument("inbox", type=Path)
    sub.add_parser("markdowns", help="Suggest price drops for items that haven't sold")
    rl = sub.add_parser("release", help="Release held items whose season is no longer held")
    rl.add_argument("--publish-ebay", action="store_true")
    for sp in (p, w):
        sp.add_argument("--publish-ebay", action="store_true", help="Publish ready items to eBay")
    args = ap.parse_args(argv)
    settings = Settings()
    if args.cmd == "markdowns":
        print(f"Saved {markdowns(settings)}")
        return
    if args.cmd == "release":
        _, _, publisher = build_services(settings, args.publish_ebay) if args.publish_ebay else (None, None, None)
        skus = release(settings, publisher=publisher)
        print(f"Released {len(skus)} item(s): {', '.join(skus) or 'none'}")
        return
    if args.cmd == "process":
        describer, comps, publisher = build_services(settings, args.publish_ebay)
        r = process_item(args.folder, settings, describer, comps, publisher)
        print(json.dumps({k: r[k] for k in ("sku", "status", "pricing")}, indent=2))
        print(f"Listings saved to {OUTPUT / r['sku']}")
    else:
        watch(args.inbox, settings, args.publish_ebay)


if __name__ == "__main__":
    main()
