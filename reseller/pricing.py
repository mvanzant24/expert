"""Pricing strategy: fair price, move inventory fast, always keep a small profit.

1. Market price = typical Poshmark listed price (buyer pays shipping there),
                  else median of active eBay listings, else Claude's estimate.
2. Per platform:
   - target = market price minus the undercut (default 10%);
     if YOU pay shipping on that platform, the label cost is added (price includes shipping).
   - floor  = lowest price that still clears that platform's fees + item cost + supplies
              (+ label if you pay it) + minimum profit.
   - price  = the higher of the two. Accept offers at or above the floor.
3. Markdowns: unsold items drop on a schedule, never below the floor.

Shipping modes: "buyer" (buyer pays the label), "seller" (free shipping, you pay),
"local" (pickup, no shipping or supplies).
"""
import base64
import statistics

import requests

CONDITION_FILTER = {
    "new_with_tags": "NEW", "new_without_tags": "NEW",
    "like_new": "USED", "good": "USED", "fair": "USED",
}


def percentile(values: list[float], pct: float) -> float:
    vals = sorted(values)
    if len(vals) == 1:
        return vals[0]
    k = (len(vals) - 1) * pct
    lo, hi = int(k), min(int(k) + 1, len(vals) - 1)
    return vals[lo] + (vals[hi] - vals[lo]) * (k - lo)


def trim_outliers(values: list[float]) -> list[float]:
    """Drop extreme prices (bundles, typos) using the interquartile range."""
    if len(values) < 5:
        return values
    q1, q3 = percentile(values, 0.25), percentile(values, 0.75)
    iqr = q3 - q1
    return [v for v in values if q1 - 1.5 * iqr <= v <= q3 + 1.5 * iqr]


def shipping_cost(weight_oz: float, settings) -> float:
    for max_oz, cost in settings.fees["shipping_rates"]:
        if weight_oz <= max_oz:
            return float(cost)
    return float(settings.fees["shipping_rates"][-1][1])


def platform_fee(price: float, buyer_shipping: float, p: dict) -> float:
    if p["flat_below"] and price < p["flat_below"]:
        return p["flat_fee"]
    base = price + (buyer_shipping if p["fee_on_shipping"] else 0)
    return base * p["rate"] + (p["fixed"] if price > 0 else 0)


def platform_profit(price: float, cost: float, ship: float, mode: str, p: dict, s, you_pay: float | None = None) -> float:
    """`ship` = label cost; `you_pay` = the part you cover (defaults: all of it for "seller", none for "buyer")."""
    if mode == "local":
        return price - platform_fee(price, 0, p) - cost
    if you_pay is None:
        you_pay = ship if mode == "seller" else 0
    buyer_ship = max(0.0, ship - you_pay)
    return price - platform_fee(price, buyer_ship, p) - cost - s.supplies_cost - you_pay


def platform_floor(cost: float, ship: float, mode: str, p: dict, s, you_pay: float | None = None) -> float:
    price = int(s.min_price)
    while platform_profit(price, cost, ship, mode, p, s, you_pay) < s.min_profit and price < 100000:
        price += 1
    return float(price)


# Backwards-compatible helpers (Poshmark, buyer-paid shipping)
def profit(price: float, cost: float, s) -> float:
    return platform_profit(price, cost, 0, "buyer", s.fees["platforms"]["poshmark"], s)


def profit_floor(cost: float, s) -> float:
    return platform_floor(cost, 0, "buyer", s.fees["platforms"]["poshmark"], s)


def market_price(details: dict, comps: list[float]) -> tuple[float, str]:
    posh = details.get("poshmark_typical_price") or 0
    if posh > 0 and details.get("poshmark_comps_found", 0) >= 3:
        return float(posh), f"Poshmark typical listed price ({details['poshmark_comps_found']} comps)"
    comps = trim_outliers([c for c in comps if c > 0])
    if len(comps) >= 5:
        return statistics.median(comps), f"eBay median ({len(comps)} active listings)"
    return (details["estimated_price_low"] + details["estimated_price_high"]) / 2, "AI estimate (few comps found)"


def price_item(details: dict, settings, comps_source=None, cost: float | None = None,
               free_shipping: bool = False) -> dict:
    s = settings
    cost = s.default_item_cost if cost is None else cost
    comps: list[float] = []
    note = ""
    if comps_source is not None:
        try:
            comps = comps_source.search_prices(details["search_query"], details["condition"])
        except Exception as e:  # noqa: BLE001
            note = f" (eBay lookup failed: {e})"
    market, basis = market_price(details, comps)
    weight = float(details.get("estimated_weight_oz") or 16)
    ship = shipping_cost(weight, s)
    base_target = round(market * (1 - s.undercut))

    platforms = {}
    warnings = []
    for name, p in s.fees["platforms"].items():
        mode = p["shipping"]
        if free_shipping and mode == "buyer":
            mode = "seller"
        flat = p.get("flat_label")
        plat_ship = ship
        if flat:
            plat_ship = flat
            if weight > p.get("flat_label_max_oz", 1e9):
                warnings.append(f"Over {p['flat_label_max_oz'] / 16:.0f} lb: {name} needs an upgraded label. Weigh it and check who pays.")
        you_pay = None
        if name == "poshmark" and mode == "buyer" and s.poshmark_ship_discount:
            you_pay = min(s.poshmark_ship_discount, plat_ship)
        # Free shipping is built into the price on most platforms. On Poshmark, shipping is shown
        # separately, so a discount there is a buyer incentive you absorb (the floor still protects you).
        add_to_price = mode == "seller" and not flat
        target = base_target + (round(plat_ship) if add_to_price else 0)
        floor = platform_floor(cost, plat_ship, mode, p, s, you_pay)
        price = float(max(target, floor))
        paid = plat_ship if mode == "seller" else (you_pay or 0)
        platforms[name] = {
            "price": price, "floor": floor, "shipping": mode,
            "you_pay_shipping": round(paid, 2) if mode != "local" else 0,
            "est_profit": round(platform_profit(price, cost, plat_ship, mode, p, s, you_pay), 2),
            "low_margin": floor > target,
        }

    main = platforms["poshmark"]
    return {
        "market_price": round(market, 2), "basis": basis + note, "cost": cost,
        "weight_oz": weight, "ship_cost": ship, "free_shipping": free_shipping,
        "price": main["price"], "floor": main["floor"], "est_profit": main["est_profit"],
        "low_margin": main["low_margin"], "comps_count": len(comps), "platforms": platforms,
        "warnings": warnings,
    }


def markdown_price(original: float, floor: float, days_listed: int, settings,
                   season: str = "", today=None) -> tuple[float, str]:
    """Suggested price for an unsold item after `days_listed` days."""
    holiday = season == "holiday"
    if holiday and today is not None and settings.holiday_off_season(today):
        return original, "pull_and_store: take down now, relist next season at the original price"
    if days_listed >= settings.clearance_days and not holiday:
        return floor, "clearance: drop to floor, then bundle, send to ThredUp or donate"
    off = 0.0
    for days, pct in (settings.holiday_markdowns if holiday else settings.markdowns):
        if days_listed >= days:
            off = pct
    if not off:
        return original, "hold"
    new = max(floor, round(original * (1 - off)))
    return float(new), f"{int(off*100)}% off original" + (" (at profit floor)" if new == floor else "")


class EbayComps:
    def __init__(self, settings):
        self.s = settings
        self._token = None

    def _app_token(self) -> str:
        if self._token:
            return self._token
        auth = base64.b64encode(f"{self.s.ebay_client_id}:{self.s.ebay_client_secret}".encode()).decode()
        r = requests.post(
            f"{self.s.ebay_api_base}/identity/v1/oauth2/token",
            headers={"Authorization": f"Basic {auth}", "Content-Type": "application/x-www-form-urlencoded"},
            data={"grant_type": "client_credentials", "scope": "https://api.ebay.com/oauth/api_scope"},
            timeout=30,
        )
        r.raise_for_status()
        self._token = r.json()["access_token"]
        return self._token

    def search_prices(self, query: str, condition: str) -> list[float]:
        """Prices of ACTIVE eBay listings (sold-price data needs restricted eBay API access)."""
        params = {"q": query, "limit": "50", "filter": f"conditions:{{{CONDITION_FILTER.get(condition, 'USED')}}},buyingOptions:{{FIXED_PRICE}}"}
        r = requests.get(
            f"{self.s.ebay_api_base}/buy/browse/v1/item_summary/search",
            headers={"Authorization": f"Bearer {self._app_token()}", "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"},
            params=params, timeout=30,
        )
        r.raise_for_status()
        return [float(i["price"]["value"]) for i in r.json().get("itemSummaries", []) if i.get("price", {}).get("currency") == "USD"]
