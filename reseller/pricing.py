"""Pricing: comparable eBay listings -> a price on the low side of the market."""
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
    """Drop extreme prices (misc. lots, typos) using the interquartile range."""
    if len(values) < 5:
        return values
    q1, q3 = percentile(values, 0.25), percentile(values, 0.75)
    iqr = q3 - q1
    return [v for v in values if q1 - 1.5 * iqr <= v <= q3 + 1.5 * iqr]


def round_price(price: float) -> float:
    """Round to whole dollars (cleaner offers and the same price on every platform)."""
    return float(max(1, round(price)))


def choose_price(comps: list[float], est_low: float, est_high: float, pct: float, min_price: float) -> tuple[float, str]:
    comps = trim_outliers([c for c in comps if c > 0])
    if len(comps) >= 5:
        return max(min_price, round_price(percentile(comps, pct))), f"eBay comps ({len(comps)} active listings, {int(pct*100)}th percentile)"
    # Fall back to Claude's estimate range, leaning low.
    est = est_low + (est_high - est_low) * pct
    return max(min_price, round_price(est)), "AI estimate (not enough eBay comps)"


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


def price_item(details: dict, settings, comps_source=None) -> dict:
    comps: list[float] = []
    note = ""
    if comps_source is not None:
        try:
            comps = comps_source.search_prices(details["search_query"], details["condition"])
        except Exception as e:  # noqa: BLE001
            note = f" (eBay lookup failed: {e})"
    price, basis = choose_price(comps, details["estimated_price_low"], details["estimated_price_high"],
                                settings.price_percentile, settings.min_price)
    return {
        "price": price,
        "basis": basis + note,
        "comps_count": len(comps),
        "comps_median": round(statistics.median(comps), 2) if comps else None,
    }
