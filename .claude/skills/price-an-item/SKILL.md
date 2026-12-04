---
name: price-an-item
description: Price one resale item using the studio's rules (about 10% under typical Poshmark prices, with a profit floor per platform). Use when the owner asks "what should I list this for?" or gives an item, cost and condition.
---
1. Get: brand, item type, size, condition, what the owner paid, and whether shipping is included.
2. Read `Docs/pricing-strategy.md` and `reseller/fees.json` for the current undercut, fees and minimum profit.
3. Find the typical Poshmark price for similar items (sold if available, otherwise listed). Say how many comps you found; if fewer than 3, say the estimate is weak.
4. Price = typical price minus the undercut (default 10%), but never below the floor where profit after fees, cost, supplies and shipping is at least the minimum profit (default $3).
5. Show a small table: platform, price, fee, estimated profit. Poshmark buyers pay the $6.99 label under 5 lb.
6. Give the markdown schedule (14/30/45 days, clearance at 60) and, for holiday items, the December schedule.
7. Never say an item is authentic unless the owner confirms it was verified.
