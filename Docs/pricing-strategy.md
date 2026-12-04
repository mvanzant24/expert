# Pricing Strategy: Fair Price, Fast Turnover, Small Profit

**Goal:** move as much inventory as possible at a fair price without ever losing money on an item.

## How every item is priced
1. **Market price:** Claude searches poshmark.com for similar listings (same brand, type and condition) and takes the typical (median) listed price. If it finds fewer than 3, it uses the median of eBay listings, then its own estimate.
2. **List price:** market price **minus 10%**.
3. **Profit floor:** the lowest price that still earns **$3** after Poshmark's fee, what you paid, and about $0.75 in supplies.
4. **Final price:** the higher of 2 and 3.
5. **Lowest offer to accept:** the floor. It's printed on every listing's `copy-paste.txt`. Use it as your crosslister's auto-accept or minimum offer.

**Example:** a fleece that typically lists at $60 on Poshmark, and you paid $5.
List at **$54**. Floor $11. Profit at $54 ≈ $54 − $10.80 fee − $5 − $0.75 = **$37.45**.

**When the math doesn't work:** if the floor is above the 10%-under price (cheap item, high cost), it lists at the floor and is flagged **needs_review**, with a suggestion to bundle it, send it to ThredUp, or donate it.

## Shipping: included or not
Each platform gets its own price, because fees and shipping differ:

| Platform | Default shipping | Seller fee (verify) |
|---|---|---|
| Poshmark (main) | Buyer pays the **$6.99 flat label** (any item under 5 lb) | $2.95 under $15, 20% at $15+ |
| eBay | Buyer pays | ~13.6% + $0.40, **including shipping** |
| Mercari | Buyer pays | 10%, including shipping |
| Depop | Buyer pays | ~3.3% + $0.45 processing |
| Vinted | Buyer pays | None (buyer pays a fee) |
| Facebook | Local pickup | None for local |

- **Buyer pays shipping (default):** price = 10% under Poshmark. The floor covers that platform's fee, which on some platforms is charged on shipping too.
- **Poshmark shipping discounts:** set `POSHMARK_SHIP_DISCOUNT` (e.g. `2` = you cover $2 of the $6.99). It is **not** added to the price. It's a buyer incentive you absorb, and the floor still protects your $3. Poshmark's own shipping promos cost you nothing and need no setting.
- **Over 5 lb on Poshmark:** flagged for review. It needs an upgraded label; confirm who pays before listing.
- **Free shipping:** put **`free ship`** in the folder name (e.g. `blue sweater $4 free ship`). On eBay, Mercari, Depop and Vinted the label cost is added to the price and the floor. On Poshmark you cover the full $6.99 and the price stays the same. Your $3+ is protected everywhere.
- **Label cost:** Claude estimates the packed weight from the photos, and a weight table converts it to a label price.
- **Change defaults:** edit `reseller/fees.json`. For example, set a platform's `"shipping"` to `"seller"` to always offer free shipping there, or update a fee when it changes.

Every item's `copy-paste.txt` shows each platform's price, lowest offer to accept, shipping mode and estimated profit.

## Seasons and the holiday note
- Claude tags each item `winter`, `holiday`, `summer`, `new-year` or `all-season`. Override it in the folder name: `tank top #winter`.
- Seasons in `HOLD_SEASONS` (default `summer`) are fully processed (photos, description, price) but **held** with status `hold_for_spring`.
- In spring, set `HOLD_SEASONS=` (or `winter`) and run `python -m reseller.pipeline release`. Held items become ready, and their markdown clock starts that day.
- Until `HOLIDAY_NOTE_UNTIL` (Dec 15), shipped listings get: *"Ships fast. Order by Dec 15 for the best chance of delivery before Christmas."* It never promises a delivery date. Turn it off by setting `HOLIDAY_NOTE=` to nothing.

## Tell it what you paid
Put the cost in the photo folder name: `blue sweater $4`. Or add a `cost.txt` file containing `4`. If you skip it, it assumes `DEFAULT_ITEM_COST` (set this to your average sourcing cost).

## Markdowns for items that don't sell
Run `python -m reseller.pipeline markdowns` once a week. It writes `output/markdowns.csv` for a bulk price edit in your crosslister.

| Days listed | Price |
|---|---|
| 0–13 | List price |
| 14 | 10% off |
| 30 | 20% off |
| 45 | 30% off |
| 60+ | Floor, then bundle, ThredUp or donate |

None of these ever go below the floor.

**Christmas/holiday items** (tagged `holiday`) move faster:

| When | What happens |
|---|---|
| 7 days listed | 10% off |
| 14 days listed | 20% off |
| **Dec 22** | `pull_and_store`: take them down and store them. Inventory marks them `hold_holiday` at their original price |
| Dec 22 – Oct 31 | New holiday items are processed but held |
| **Nov 1** | `python -m reseller.pipeline release` brings them back at the original price |

Settings: `HOLIDAY_MARKDOWN_STEPS`, `HOLIDAY_PULL_DATE` (12-22) and `HOLIDAY_RELIST_DATE` (11-01).

## Tuning knobs (in `.env`)
| Setting | Default | Turn it… |
|---|---|---|
| `UNDERCUT` | 0.10 | Up to sell faster, down to earn more |
| `MIN_PROFIT` | 3 | Up if small sales aren't worth your time |
| `DEFAULT_ITEM_COST` | 0 | Set to your average cost per item |
| `MARKDOWN_STEPS` | 14:0.10,30:0.20,45:0.30 | Shorter days = faster clearing |
| `CLEARANCE_DAYS` | 60 | When to give up and clear it |
| `reseller/fees.json` | see table above | When fees or label rates change |

## How to fine-tune (the important part)
Change **one** setting every 2–4 weeks and measure. Ask the data-analyst agent to track:
- **Sell-through rate:** % of items listed that sold within 30 days. Target 40%+ for a volume model.
- **Average days to sale.**
- **Average profit per item** and **profit per hour.**

| If… | Then… |
|---|---|
| Sell-through is under 30% | Raise `UNDERCUT` to 0.15, or shorten the markdown days |
| Items sell within days, sell-through 60%+ | You're leaving money on the table: lower `UNDERCUT` to 0.05 |
| Lots of $3–5 profit sales | Raise `MIN_PROFIT`, or bundle cheap items |

## Caveats
- **Poshmark prices are asking prices, not sold prices.** Many Poshmark items sell 10–30% under list through offers. Your list price is already lower, so offers will come in near your floor. That's fine for a volume model, but watch it.
- **Fees and label rates are estimates from third-party guides (Dec 2026).** Check them against each platform's fee page and your real label costs, then update `fees.json`.
- **Weight is estimated from photos.** Heavy or bulky items can be off; weigh anything over 2 lb.
- **Poshmark comps come from Claude's web search.** It may be unavailable on some accounts, in which case the code falls back to eBay and then Claude's own estimate. Spot-check the first 20 items.
