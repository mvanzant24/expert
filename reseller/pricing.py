"""Pricing strategy: fair price, move inventory fast, always keep a small profit.

1. Market price  = typical Poshmark listed price (Claude searches poshmark.com),
                   else median of active eBay listings, else Claude's estimate.
2. List price    = market price minus the undercut (default 10%).
3. Profit floor  = lowest price that still clears fees + item cost + supplies + minimum profit.
4. Final price   = the higher of 2 and 3. Offers at or above the floor are fine to accept.
5. Markdowns     = unsold items drop on a schedule, never below the floor.
"""
import base64
import math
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


def fee(price: float, s) -> float:
    return s.fee_flat if price < s.fee_flat_below else price * s.fee_rate


def profit(price: float, cost: float, s) -> float:
    return price - fee(price, s) - cost - s.supplies_cost


def profit_floor(cost: float, s) -> float:
    """Lowest whole-dollar price that still earns min_profit after fees, cost and supplies."""
    need = cost + s.supplies_cost + s.min_profit
    low = need + s.fee_flat
    if low < s.fee_flat_below:
        floor = low
    else:
        floor = max(s.fee_flat_below, need / (1 - s.fee_rate))
    return float(max(s.min_price, math.ceil(floor - 1e-9)))


def market_price(details: dict, comps: list[float]) -> tuple[float, str]:
    posh = details.get("poshmark_typical_price") or 0
    if posh > 0 and details.get("poshmark_comps_found", 0) >= 3:
        return float(posh), f"Poshmark typical listed price ({details['poshmark_comps_found']} comps)"
    comps = trim_outliers([c for c in comps if c > 0])
    if len(comps) >= 5:
        return statistics.median(comps), f"eBay median ({len(comps)} active listings)"
    return (details["estimated_price_low"] + details["estimated_price_high"]) / 2, "AI estimate (few comps found)"


def price_item(details: dict, settings, comps_source=None, cost: float | None = None) -> dict:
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
    target = round(market * (1 - s.undercut))
    floor = profit_floor(cost, s)
    price = float(max(target, floor))
    return {
        "price": price,
        "market_price": round(market, 2),
        "basis": basis + note,
        "undercut_pct": round(100 * (1 - price / market), 1) if market else None,
        "floor": floor,                       # accept offers at or above this
        "cost": cost,
        "est_profit": round(profit(price, cost, s), 2),
        "low_margin": floor > target,         # couldn't hit the undercut without losing money
        "comps_count": len(comps),
    }


def markdown_price(original: float, floor: float, days_listed: int, settings) -> tuple[float, str]:
    """Suggested price for an unsold item after `days_listed` days."""
    if days_listed >= settings.clearance_days:
        return floor, "clearance: drop to floor, then bundle, send to ThredUp or donate"
    off = 0.0
    for days, pct in settings.markdowns:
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
