"""Turn one set of item details into a listing for each platform."""
CONDITION_LABELS = {
    "new_with_tags": "New with tags", "new_without_tags": "New without tags",
    "like_new": "Like new", "good": "Good", "fair": "Fair",
}
EBAY_CONDITIONS = {
    "new_with_tags": "NEW_WITH_TAGS", "new_without_tags": "NEW_WITHOUT_TAGS",
    "like_new": "USED_EXCELLENT", "good": "USED_VERY_GOOD", "fair": "USED_GOOD",
}
# Title limits: verify against each platform's current rules; they change.
PLATFORMS = {
    "ebay": {"title_max": 80, "hashtags": False},
    "poshmark": {"title_max": 80, "hashtags": False},
    "mercari": {"title_max": 80, "hashtags": False},
    "depop": {"title_max": 0, "hashtags": True},   # Depop uses description + hashtags
    "vinted": {"title_max": 100, "hashtags": False},
    "facebook": {"title_max": 100, "hashtags": False},
}


def fit(text: str, limit: int) -> str:
    text = " ".join(text.split())
    if not limit or len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0]
    return cut or text[:limit]


SHIPPING_TEXT = {"seller": "Free shipping!", "local": "Local pickup.", "buyer": ""}


def body(details: dict, hashtags: bool, shipping: str = "buyer", note: str = "") -> str:
    lines = [details["description"].strip(), ""]
    for label, key in [("Brand", "brand"), ("Size", "size"), ("Color", "color"), ("Material", "material")]:
        if details.get(key) and details[key].lower() != "unknown":
            lines.append(f"{label}: {details[key]}")
    lines.append(f"Condition: {CONDITION_LABELS[details['condition']]}")
    if details.get("flaws"):
        lines.append("Flaws: " + "; ".join(details["flaws"]))
    if SHIPPING_TEXT.get(shipping):
        lines.append(SHIPPING_TEXT[shipping])
    if note and shipping != "local":
        lines.append(note)
    if hashtags:
        tags = ["#" + k.replace(" ", "").lower() for k in details.get("keywords", [])[:5]]
        lines += ["", " ".join(tags)]
    return "\n".join(lines).strip()


def build_listings(sku: str, details: dict, pricing, note: str = "") -> dict:
    """`pricing` is the price_item() result (per-platform prices) or a single price for all platforms."""
    out = {}
    for name, rules in PLATFORMS.items():
        plat = pricing["platforms"].get(name, {}) if isinstance(pricing, dict) else {}
        price = plat.get("price", pricing if not isinstance(pricing, dict) else pricing["price"])
        shipping = plat.get("shipping", "buyer")
        out[name] = {
            "sku": sku,
            "title": fit(details["title"], rules["title_max"]) if rules["title_max"] else "",
            "description": body(details, rules["hashtags"], shipping, note),
            "price": price,
            "floor": plat.get("floor"),
            "shipping": shipping,
            "brand": details["brand"],
            "size": details["size"],
            "color": details["color"],
            "category": details["category"],
            "condition": CONDITION_LABELS[details["condition"]],
        }
    return out
