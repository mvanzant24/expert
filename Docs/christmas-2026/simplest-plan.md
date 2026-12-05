# Christmas 2026: Simplest Path from Phone Photo to Poshmark Listing

_Theo (software architect, AI), 2026-12-05. Plain-language plan. Items marked **(check)** are not confirmed._

**Goal:** 1-2 phone photos → Photoroom → AI title, description and price → listed on Poshmark, fast.

## 1. What blocks this today

| # | Gap | Why it matters |
|---|---|---|
| 1 | The pipeline (`reseller/pipeline.py`) runs only on a computer, from photo folders. | Nothing works from the phone alone. |
| 2 | No phone entry point. The web app (`web/`, `netlify/functions/ask.mjs`) is text chat only; it cannot take photos. | You can't snap and send. |
| 3 | The pipeline has never run against live Claude (`Docs/listing-automation.md`, "Known limits"). | Must be tested on a few items before you trust it. |
| 4 | Result lands in `output/<SKU>/copy-paste.txt` on the computer. | You need to read it on your phone. |
| 5 | Poshmark has no public listing API. | The last step is always you, pasting into the Poshmark app. |
| 6 | Photoroom output gets edited again by the pipeline (`REMOVE_BACKGROUND=true` in `.env.example`). | Can clip or degrade already-clean photos. |

## 2a. Tonight: no new code

**Path: Photoroom → Google Drive folder → pipeline `watch` on the computer → read copy-paste text on the phone.**

One-time setup (about 1 hour, with a helper):
1. On the computer: install Python, `pip install -r requirements.txt`, put `ANTHROPIC_API_KEY` in `.env` (never in git). Set `REMOVE_BACKGROUND=false` (Photoroom already did it).
2. Install Google Drive for desktop. Make a Drive folder `Resale/inbox`. Run the pipeline **from inside** `Resale/` so `output/` also syncs to Drive.
3. Start it: `python -m reseller.pipeline watch inbox` (no `--publish-ebay` tonight).
4. **Test 3 items first.** Check title, condition, flaws and price by eye before going further.

Per item:
1. Take 1-2 photos (front, plus tag/label). Edit in Photoroom.
2. Save to a new folder in Drive `Resale/inbox`, named like `black wool coat $6` (the `$6` is what you paid; it sets the profit floor).
3. Wait about 2-3 minutes (the watcher waits 90 seconds for uploads to finish, then calls Claude).
4. In the Drive app, open `Resale/output/<newest SKU>/copy-paste.txt`. Copy the POSHMARK title, description and price into the Poshmark app. Photos come from your camera roll.
5. Anything with review reasons: check `output/inventory.csv` (status `needs_review`) before listing.

Fallback if the computer setup isn't done tonight: open the Claude app on your phone, attach the photo, and ask Margot (skill zip in `exports/`) to write the listing and price it with the `price-an-item` rules. Slower per item, but zero setup.

Weak points: the computer must stay on; creating a folder per item on the phone is fiddly; Drive sync can lag **(check on your phone)**.

## 2b. Next week: one small build

**A phone-friendly "Add item" page in the existing Netlify app.**

- Open the site on your phone → tap "Add item" → pick 1-2 Photoroom photos → optional: what you paid.
- The server function sends the photos to Claude (vision) with the same instructions and schema as `reseller/describe.py`, then applies the same pricing rules as `reseller/pricing.py` and `reseller/fees.json`.
- Shows: title, description, price, lowest offer to accept, Poshmark category, each with a **Copy** button.
- Nothing is saved on the server; no buyer data; the Claude key stays in Netlify's environment variables; the existing `APP_PASSWORD` protects the page.

**Effort:** about 2-3 developer days (Rafael backend, Imogen page, Oskar testing). The main work is porting the pricing math from Python to JavaScript, with tests showing both give the same prices.

**Cost per item (Claude API):** Claude Opus 5.5 is $4 per million input tokens and $20 per million output (Anthropic price list, cached 2026-11-03). Two photos plus instructions plus Poshmark web search results plus the answer is roughly **$0.10-0.20 per item**, about **$15-30 per 150 items**. Web search adds about $0.01 per search **(check current rate)**. Measure the real cost on the first 20 items.

**Risks (what breaks first):**
1. **Timeouts.** Claude with web search can take 30-60 seconds; regular Netlify functions stop sooner **(check limit)**. Fix: stream the answer the way `ask.mjs` already does.
2. **Upload size.** Phone photos are large; Netlify limits request size (about 6 MB, **check**). Fix: shrink photos in the browser before upload.
3. **Price drift.** Two copies of pricing rules (Python and JS) can drift. Fix: shared test cases.
4. **Wrong facts.** AI can misread a tag or size. You still glance before listing; low-confidence items get a warning.
5. **Header setting** `Permissions-Policy: camera=()` in `netlify.toml` may block in-page camera; picking from the photo library should still work **(check on your phone)**.

## 3. What stays manual, and why

| Step | Why it stays manual |
|---|---|
| Final tap to list on Poshmark (paste text, add photos, pick category) | No public Poshmark API. Bots or auto-posters break Poshmark's terms and risk your closet. |
| Crosslisting to Mercari, Depop, Facebook | Same reason. Use Vendoo (Starter $14.99, auto-delist, imports your Poshmark closet). Note: no Vinted support. |
| Packing and shipping | Physical. Poshmark emails the prepaid label; just print and pack. |
| Checking flagged items | Possible fakes, unreadable tags, high value. Never claim an item is authentic. |

**Recommendation:** run the tonight path for this week's batch. Build the "Add item" page next week only if the folder routine feels slow. Add Vendoo once you have 30+ Poshmark listings worth crosslisting.

_Sources: `Docs/listing-automation.md`, `Docs/reselling-automation-plan.md`, `Docs/team-and-roles.md`, `reseller/pipeline.py`, `reseller/describe.py`, `reseller/pricing.py`, `reseller/listings.py`, `netlify/functions/ask.mjs`, `netlify.toml`, `.env.example`, `.claude/skills/price-an-item/SKILL.md`. `knowledge/software-architect/` holds only a README, so it added nothing here._
