"""Publish a listing to eBay through the official Sell Inventory API."""
import requests

from .listings import EBAY_CONDITIONS


class EbayPublisher:
    def __init__(self, settings):
        self.s = settings
        self.base = settings.ebay_api_base

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self.s.ebay_user_token}", "Content-Type": "application/json",
                "Content-Language": "en-US"}

    def suggest_category(self, query: str) -> str:
        r = requests.get(f"{self.base}/commerce/taxonomy/v1/category_tree/0/get_category_suggestions",
                         headers={"Authorization": f"Bearer {self.s.ebay_user_token}"}, params={"q": query}, timeout=30)
        r.raise_for_status()
        return r.json()["categorySuggestions"][0]["category"]["categoryId"]

    def publish(self, listing: dict, details: dict, image_urls: list[str]) -> dict:
        sku = listing["sku"]
        aspects = {k: [details[k.lower()]] for k in ("Brand", "Size", "Color", "Material")
                   if details.get(k.lower()) and details[k.lower()].lower() != "unknown"}
        item = {
            "availability": {"shipToLocationAvailability": {"quantity": 1}},
            "condition": EBAY_CONDITIONS[details["condition"]],
            "product": {"title": listing["title"], "description": listing["description"],
                        "aspects": aspects, "imageUrls": image_urls[:12]},
        }
        r = requests.put(f"{self.base}/sell/inventory/v1/inventory_item/{sku}", headers=self._headers(), json=item, timeout=30)
        r.raise_for_status()
        offer = {
            "sku": sku, "marketplaceId": "EBAY_US", "format": "FIXED_PRICE", "availableQuantity": 1,
            "categoryId": self.suggest_category(details["search_query"]),
            "listingDescription": listing["description"],
            "merchantLocationKey": self.s.ebay_location_key,
            "listingPolicies": {"fulfillmentPolicyId": self.s.ebay_fulfillment_policy_id,
                                "paymentPolicyId": self.s.ebay_payment_policy_id,
                                "returnPolicyId": self.s.ebay_return_policy_id},
            "pricingSummary": {"price": {"value": f"{listing['price']:.2f}", "currency": "USD"}},
        }
        r = requests.post(f"{self.base}/sell/inventory/v1/offer", headers=self._headers(), json=offer, timeout=30)
        r.raise_for_status()
        offer_id = r.json()["offerId"]
        r = requests.post(f"{self.base}/sell/inventory/v1/offer/{offer_id}/publish", headers=self._headers(), timeout=30)
        r.raise_for_status()
        return {"offer_id": offer_id, "listing_id": r.json().get("listingId")}
