"""Settings, read from environment variables (see .env.example)."""
import json
import os
from functools import cached_property
from pathlib import Path
from dataclasses import dataclass, field


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


@dataclass
class Settings:
    # ---- Pricing strategy: "fair price, move volume, small profit" ----
    # List this much below the typical Poshmark listed price (0.10 = 10% under).
    undercut: float = float(_env("UNDERCUT", "0.10"))
    # Never price so low that profit after fees, cost and supplies falls below this.
    min_profit: float = float(_env("MIN_PROFIT", "3"))
    default_item_cost: float = float(_env("DEFAULT_ITEM_COST", "0"))  # if you didn't enter what you paid
    supplies_cost: float = float(_env("SUPPLIES_COST", "0.75"))        # mailer, tape, label
    # Per-platform fees, who pays shipping, and label costs by weight: reseller/fees.json
    fees_file: str = _env("FEES_FILE", str(Path(__file__).with_name("fees.json")))
    min_price: float = float(_env("MIN_PRICE", "8"))
    # Markdowns for items that haven't sold: "days:percent off the original price"
    markdown_steps: str = _env("MARKDOWN_STEPS", "14:0.10,30:0.20,45:0.30")
    clearance_days: int = int(_env("CLEARANCE_DAYS", "60"))  # then bundle / ThredUp / donate
    # Christmas/holiday items: faster markdowns, then pull and store until next season.
    holiday_markdown_steps: str = _env("HOLIDAY_MARKDOWN_STEPS", "7:0.10,14:0.20")
    holiday_pull_date: str = _env("HOLIDAY_PULL_DATE", "12-22")     # month-day, every year
    holiday_relist_date: str = _env("HOLIDAY_RELIST_DATE", "11-01")  # month-day, every year
    # Poshmark shipping discount you offer buyers (dollars off the $6.99 label, paid by you). 0 = none.
    poshmark_ship_discount: float = float(_env("POSHMARK_SHIP_DISCOUNT", "0"))
    # Seasons: items tagged with these seasons are saved but held, not published.
    hold_seasons: str = _env("HOLD_SEASONS", "summer")
    # Holiday shipping note added to listings until (and including) this date. Empty text = off.
    holiday_note: str = _env("HOLIDAY_NOTE", "Ships fast. Order by Dec 15 for the best chance of delivery before Christmas.")
    holiday_note_until: str = _env("HOLIDAY_NOTE_UNTIL", "2026-12-15")
    # Let Claude search poshmark.com for comparable listings
    poshmark_web_search: bool = _env("POSHMARK_WEB_SEARCH", "true").lower() == "true"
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

    @cached_property
    def fees(self) -> dict:
        return json.loads(Path(self.fees_file).read_text())

    @property
    def held_seasons(self) -> set[str]:
        return {x.strip().lower() for x in self.hold_seasons.split(",") if x.strip()}

    @staticmethod
    def _steps(text: str) -> list[tuple[int, float]]:
        steps = [tuple(x.split(":")) for x in text.split(",") if x.strip()]
        return sorted((int(d), float(off)) for d, off in steps)

    @property
    def markdowns(self) -> list[tuple[int, float]]:
        return self._steps(self.markdown_steps)

    @property
    def holiday_markdowns(self) -> list[tuple[int, float]]:
        return self._steps(self.holiday_markdown_steps)

    def holiday_off_season(self, today) -> bool:
        """True between the pull date (Dec 22) and the relist date (Nov 1)."""
        md = (today.month, today.day)
        pull = tuple(int(x) for x in self.holiday_pull_date.split("-"))
        relist = tuple(int(x) for x in self.holiday_relist_date.split("-"))
        if pull > relist:  # window wraps over New Year
            return md >= pull or md < relist
        return pull <= md < relist

    def season_is_held(self, season: str, today) -> bool:
        return season in self.held_seasons or (season == "holiday" and self.holiday_off_season(today))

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
