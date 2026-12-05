# Stale Inventory Plan (Poshmark first)

_Anouk, Data Analyst. 5 Dec 2026. We have no sales data yet, so **we don't know yet** whether your sales are on point. This plan gets the data, then tells you what to do with each stale item._
_Read: `Docs/pricing-strategy.md`, `Docs/reselling-automation-plan.md`, `Docs/team-and-roles.md`, `Docs/specs/december-2026-selling-priorities.md`. `knowledge/data-analyst/` has no data yet (README only)._

## 1. Get your data out of Poshmark

What exists today (from Poshmark's help pages via web search; menu names change, so **check what you see on screen**):

| What | Where | What you get |
|---|---|---|
| **Sales Report** (best) | App: Me tab > Seller Tools > Insights > Sales Report. Web: profile picture > Order Activity > Sales Report. Pick a date range, tap **Email Report**. | A CSV link emailed to your Poshmark email. It lists orders marked received in that range. |
| **My Inventory Report** | Seller tools (older name; may be renamed or removed). | Your current listings. Not confirmed it still exists. |
| **Closet Insights** | In the app (2021 blog post; I could not open it to confirm today's features). | On-screen stats only. No download known. |
| **1099-K** | Seller Tools or Seller Hub > Taxes. | Tax form only. Poshmark says it issues it at $20,000 and 200 transactions (2025 tax year). Not useful for this analysis. |

Not verified: exactly which columns the Sales Report has. It probably has sold date, price, fees and title, but **likely not likes or cost**. Don't scrape Poshmark or use bots; it risks your account.

**Steps this weekend:**
1. Request the Sales Report for the last 12 months (several reports if it limits the range).
2. Fill the template below for **unsold** items (no export lists these; copy from your closet) and add likes, cost and listed date to the sold ones. Your bookkeeping tool may already hold cost.
3. Delete buyer names and addresses. Never put them in the repo (it is public).

### CSV template (save as `sales.csv`)
```
title,brand,category,price,original listed date,likes,sold date,sold price,cost
Patagonia Better Sweater M navy,Patagonia,Jackets,54,2026-09-01,9,2026-09-10,50,5
Blue Gap sweater L,Gap,Sweaters,30,2026-08-01,0,,,4
```
Leave `sold date` and `sold price` empty for unsold items. Dates as YYYY-MM-DD. If you only have 30 items, start with those.

## 2. Definitions and metrics

- **Stale** = unsold, listed **60+ days** (matches the clearance day in `Docs/pricing-strategy.md`). Fewer than 3 likes = nobody is looking. 3+ likes = looking but not buying.
- **Sell-through 30/60/90** = of items listed at least N days ago, % that sold within N days. Target 40%+ at 30 days (pricing-strategy.md).
- **Days to sale** = sold date minus listed date, averaged.
- **Likes-to-sale** = average likes a sold item had before it sold (tells you how many likes means "close").
- **Avg sold price** by category and brand. Remember sold price is often below list because of offers.
- **Profit per item** = sold price - Poshmark fee (20%, or $2.95 under $15) - cost - ~$0.75 supplies.

## 3. Diagnosis for each stale item

Follow in order, stop at the first yes:

1. **Seasonal and out of season** (swim, shorts)? **Hold.** Store, relist in spring (`HOLD_SEASONS`).
2. **Low value** (asks about $12 or less, or profit under the $3 floor)? **Bundle or lot**, ThredUp, or **donate**.
3. **Few likes (0-2)?** Problem is being found. **Fix the listing**: new photos (daylight, full item, flaws, tag), title = brand + item + size + color, right category, then relist. Try this before any price drop.
4. **Likes (3+) but no sale?** Problem is price. Drop **10% or more** (markdown steps 14/30/45 days = 10/20/30% off), never below the floor, then send **Offer to Likers** (Poshmark's own tool, allowed).
5. **Already at floor and 90+ days?** Try another platform, listed by hand:
   - **eBay**: brand or collectible items, men's, electronics. Official API, safest.
   - **Mercari**: general clothes, easy second home.
   - **Depop**: vintage, Y2K, streetwear, young buyers.
   - **Vinted**: no seller fee, buyers hunt bargains, so expect low offers. **Vendoo and Vinted:** you said Vendoo does not support it; our `Docs/reselling-automation-plan.md` says it does. Sources disagree and Vinted's rules reportedly changed 8 Oct 2026 to ban unauthorized tools. **Unconfirmed. List Vinted manually.**
   - Large or heavy: **Facebook Marketplace**, local pickup.
6. Still nothing after another 30 days: **donate** and take the deduction (ask the tax advisor).

Note: moving to another platform without a crosslister auto-delist risks selling twice. Delete the Poshmark listing first, or use manual delisting the same day.

## 4. December weekend plan (use Dec 5-6, repeat Dec 12-13)

Shipping cutoff is around Dec 17 (`Docs/specs/december-2026-selling-priorities.md`; USPS service per platform not confirmed), so gift-timed changes must happen early.

- **Sat morning (1 hr):** Request Sales Report, build `sales.csv`, run the script (section 5).
- **Sat (2 hrs):** For the "FIX LISTING" items, reshoot the top 10 by price. Rewrite titles. Relist.
- **Sun (1 hr):** Apply 10-20% drops on "PRICE" items, send Offer to Likers.
- **Sun (30 min):** Bundle or donate-pile the low-value items. Pull summer stock.
- **Dec 22:** pull holiday items per pricing-strategy.md.
- **Week after:** rerun the script. Change one thing at a time so we can tell what worked.

## 5. The script

```
python -m reseller.analyze_sales sales.csv
python -m reseller.analyze_sales reseller/output/inventory.csv   # the pipeline's own file
```
Prints sell-through 30/60/90, days to sale, top categories and brands, the stale list, and a suggested action per item. Code: `reseller/analyze_sales.py`; test: `tests/test_analyze_sales.py`. The thresholds (60 days, 2 likes, $12) are at the top of the file. The eBay brand list is a starter guess; edit it.

## 6. Actions
1. Request the Sales Report today and build the CSV.
2. Fix photos and titles before cutting prices on no-like items.
3. Drop liked items 10%+ and use Offer to Likers.
4. Bundle or donate anything under about $12.
5. Test one other platform with 10 items, by hand, before automating.

## Data gaps
- No real sales data; every number above is a rule, not a finding.
- Sales Report columns unconfirmed. Likes and listed date probably need manual entry.
- Sold prices after offers unknown. Seasonal and eBay brand lists are assumptions.

## Sources
- [Poshmark: download a record of my sales](https://support.poshmark.com/s/article/110742876?language=en_US)
- [Poshmark: download Form 1099-K](https://support.poshmark.com/s/article/How-to-access-1099k?language=en_US)
- [OneShop: Poshmark sales and inventory reports](https://tools.oneshop.com/blog/my-inventory-report-poshmark)
- [Crosslist: Vinted rules for resellers](https://crosslist.com/blog/does-vinted-allow-resellers) (competitor site)
- [Vendoo: Vinted page](https://vendoo.co/marketplaces/vinted-us) (marketing)
