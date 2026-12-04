# Listing Automation — Photo In, Listings Out

## What it does
You take the photos. Everything until shipping runs on its own:

```
Phone photos ─► Inbox folder ─► 1. Edit photos  ─► 2. AI description ─► 3. Low-side price ─► 4. Listings for every platform
                (auto-sync)        white bg,           Claude reads           eBay comps,             eBay: auto-published
                                   square, bright      tags, flaws            25th percentile         Others: via crosslister
```

| Step | Automated? | How |
|---|---|---|
| Photo editing | ✅ | Straighten, background removal (optional `rembg`), white square, brightness, sharpen |
| Description | ✅ | Claude reads the photos and tags: title, brand, size, condition, flaws, keywords |
| Pricing | ✅ | 10% under typical Poshmark price, never below your profit floor. See `Docs/pricing-strategy.md` |
| Markdowns | ✅ | `python -m reseller.pipeline markdowns` → price drops for unsold items |
| eBay listing | ✅ | Published through eBay's official API |
| Poshmark, Mercari, Depop, Vinted, Facebook | ⚠️ Mostly | See below |
| Inventory record | ✅ | `output/inventory.csv`, one row per item, with SKU |
| Questionable items | 🛑 Held | Possible fakes, unreadable tags and low-confidence items go to **needs_review**, not live |

## The honest part: other platforms
Poshmark, Mercari, Depop, Vinted and Facebook **have no public listing API**. A bot that posts there breaks their rules and risks your account. The safe way to get closest to zero work:

1. The pipeline auto-publishes to **eBay**.
2. Your crosslister (**Vendoo** or **List Perfectly**) **imports from eBay** and crosslists to the rest. Its auto-delist removes the item everywhere when it sells.
3. Your only step: a bulk "crosslist" click, about once a day for every new item. Check the crosslister's current import and bulk features before you subscribe.

Every item also gets `copy-paste.txt`, a ready-made listing for each platform, as a backup.

## How you use it each day
1. Make one photo album or folder per item on your phone. It syncs (Google Drive, Dropbox or iCloud) to the computer's `inbox/` folder.
2. The watcher picks up a folder once your phone has finished uploading.
3. Check `output/inventory.csv` for anything marked **needs_review**.
4. Crosslist in bulk. Ship what sells.

## One-time setup (have a tech-savvy helper or the software-architect agent do this)
1. Install Python 3.11+, then `pip install -r requirements.txt`. For background removal, also `pip install "rembg[cpu]"`.
2. Claude access: run `ant auth login`, or put `ANTHROPIC_API_KEY` in `.env`.
3. Copy `.env.example` to `.env`.
4. **eBay pricing:** create a free app at developer.ebay.com and fill in `EBAY_CLIENT_ID` / `EBAY_CLIENT_SECRET`. Without it, prices come from the AI estimate (less accurate).
5. **eBay publishing:** get a user token with the sell.inventory scope, create business policies (shipping, payment, returns) and an inventory location in eBay, and host the `output/` photos at a public URL (`PHOTO_PUBLIC_BASE_URL`). **Test with `EBAY_ENV=sandbox` first.**
6. Run it:
   - One item: `python -m reseller.pipeline process inbox/my-item`
   - Always on: `python -m reseller.pipeline watch inbox --publish-ebay`
   - Run it on an always-on computer (a mini PC works).

## Costs (rough)
- Claude: a few cents per item.
- eBay API: free.
- Crosslister: about $30–$60 a month.

## Known limits / to verify
- Pricing uses **active** eBay listings. Sold prices need eBay API access that is hard to get, so prices may run a bit high or low. Spot-check the first 20 items.
- eBay categories sometimes require extra item details. When publishing fails, the item is marked `ebay_failed` with the reason.
- Title limits per platform are in `reseller/listings.py`. Confirm them against each platform's current rules.
- Background removal can clip parts of an item. Turn it off with `REMOVE_BACKGROUND=false` if photos look wrong.
- This first version has not yet been run against live eBay or live Claude. Run a sandbox test before going live.
