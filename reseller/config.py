"""Settings, read from environment variables (see .env.example)."""
import os
from dataclasses import dataclass, field


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


@dataclass
class Settings:
    # Pricing: which point of the comparable-price range to list at.
    # 0.25 = 25th percentile (the "relatively low" side). Lower = sells faster.
    price_percentile: float = float(_env("PRICE_PERCENTILE", "0.25"))
    min_price: float = float(_env("MIN_PRICE", "8"))
    # Claude
    claude_model: str = _env("CLAUDE_MODEL", "claude-opus-5-5")
    # eBay (optional). Without these, pricing falls back to Claude's estimate
    # and eBay publishing is skipped.
    ebay_env: str = _env("EBAY_ENV", "production")  # or "sandbox"
    ebay_client_id: str = _env("EBAY_CLIENT_ID")
    ebay_client_secret: str = _env("EBAY_CLIENT_SECRET")
    ebay_user_token: str = _env("EBAY_USER_TOKEN")  # OAuth user token, sell.inventory scope
    ebay_fulfillment_policy_id: str = _env("EBAY_FULFILLMENT_POLICY_ID")
    ebay_payment_policy_id: str = _env("EBAY_PAYMENT_POLICY_ID")
    ebay_return_policy_id: str = _env("EBAY_RETURN_POLICY_ID")
    ebay_location_key: str = _env("EBAY_LOCATION_KEY")
    # eBay needs photos at public URLs. Point this at wherever output photos
    # are hosted (e.g. a public cloud-storage bucket synced from ./output).
    photo_public_base_url: str = _env("PHOTO_PUBLIC_BASE_URL")
    # Photo editing
    remove_background: bool = _env("REMOVE_BACKGROUND", "true").lower() == "true"
    photo_size: int = int(_env("PHOTO_SIZE", "1600"))

    @property
    def ebay_api_base(self) -> str:
        return "https://api.sandbox.ebay.com" if self.ebay_env == "sandbox" else "https://api.ebay.com"

    @property
    def ebay_can_price(self) -> bool:
        return bool(self.ebay_client_id and self.ebay_client_secret)

    @property
    def ebay_can_publish(self) -> bool:
        return all([
            self.ebay_user_token, self.ebay_fulfillment_policy_id, self.ebay_payment_policy_id,
            self.ebay_return_policy_id, self.ebay_location_key, self.photo_public_base_url,
        ])
