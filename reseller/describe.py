"""Send photos to Claude and get back structured listing details."""
import base64
import io
from pathlib import Path

import anthropic
from PIL import Image

LISTING_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string", "description": "Search-optimized title, max 80 characters: brand, item type, key details, size."},
        "brand": {"type": "string"},
        "category": {"type": "string", "description": "e.g. Women > Tops > Blouses"},
        "item_type": {"type": "string"},
        "size": {"type": "string"},
        "color": {"type": "string"},
        "material": {"type": "string"},
        "condition": {"type": "string", "enum": ["new_with_tags", "new_without_tags", "like_new", "good", "fair"]},
        "flaws": {"type": "array", "items": {"type": "string"}},
        "description": {"type": "string", "description": "Friendly, honest listing description, 3-6 short lines. Mention flaws."},
        "keywords": {"type": "array", "items": {"type": "string"}},
        "search_query": {"type": "string", "description": "Short query to find comparable items on eBay."},
        "poshmark_typical_price": {"type": "number", "description": "Median price of comparable items currently listed on Poshmark (same brand, type, similar condition). 0 if not found."},
        "poshmark_comps_found": {"type": "integer", "description": "How many comparable Poshmark listings the typical price is based on."},
        "season": {"type": "string", "enum": ["winter", "holiday", "summer", "new-year", "all-season"],
                   "description": "When this sells best. holiday = Christmas/holiday-specific items; new-year = activewear, fitness, organization."},
        "estimated_weight_oz": {"type": "number", "description": "Estimated packed shipping weight in ounces, including mailer."},
        "estimated_price_low": {"type": "number"},
        "estimated_price_high": {"type": "number"},
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
        "review_reasons": {"type": "array", "items": {"type": "string"}, "description": "Why a human should check this item (possible counterfeit, unreadable tag, high value, etc.). Empty if none."},
    },
    "required": ["title", "brand", "category", "item_type", "size", "color", "material", "condition", "flaws",
                 "description", "keywords", "search_query", "poshmark_typical_price", "poshmark_comps_found", "season", "estimated_weight_oz", "estimated_price_low", "estimated_price_high",
                 "confidence", "review_reasons"],
    "additionalProperties": False,
}

SYSTEM = (
    "You are an expert reseller writing listings for Poshmark, eBay, Mercari, Depop and Vinted. "
    "Look closely at every photo, including tags and labels. Use 'Unknown' when you can't read a field; never invent "
    "brands, sizes or materials. Be honest about condition and flaws. Flag luxury or high-value items, possible "
    "counterfeits, and anything you are unsure about in review_reasons. Price estimates are used US resale prices. "
    "When web search is available, search poshmark.com for comparable listings (same brand and item type, similar "
    "condition) and report their typical (median) listed price; ignore bundles and obvious outliers."
)


def _image_block(path: Path, max_side: int = 1568) -> dict:
    img = Image.open(path).convert("RGB")
    img.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    data = base64.standard_b64encode(buf.getvalue()).decode("utf-8")
    return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": data}}


class ClaudeDescriber:
    def __init__(self, model: str = "claude-opus-5-5", client: anthropic.Anthropic | None = None,
                 poshmark_search: bool = True):
        self.model = model
        self.client = client or anthropic.Anthropic()
        self.poshmark_search = poshmark_search

    def describe(self, photos: list[Path]) -> dict:
        import json

        content = [_image_block(p) for p in photos[:8]]
        content.append({"type": "text", "text": "Create the listing details for this item."})
        request = dict(
            model=self.model,
            max_tokens=16000,
            system=SYSTEM,
            thinking={"type": "adaptive"},
            output_config={"effort": "medium", "format": {"type": "json_schema", "schema": LISTING_SCHEMA}},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            messages=[{"role": "user", "content": content}],
        )
        if self.poshmark_search:
            request["tools"] = [{"type": "web_search_20260209", "name": "web_search", "max_uses": 3,
                                 "allowed_domains": ["poshmark.com"]}]
        try:
            response = self.client.beta.messages.create(**request)
        except anthropic.BadRequestError:
            if "tools" not in request:
                raise
            request.pop("tools")  # web search unavailable for this account/model: describe without it
            response = self.client.beta.messages.create(**request)
        if response.stop_reason == "refusal":
            raise RuntimeError("Claude declined to describe this item; review it manually.")
        if response.stop_reason == "max_tokens":
            raise RuntimeError("Claude's response was cut off; try again.")
        texts = [b.text for b in response.content if b.type == "text"]
        if not texts:
            raise RuntimeError(f"No listing returned (stop reason: {response.stop_reason}).")
        text = texts[-1]
        return json.loads(text)
