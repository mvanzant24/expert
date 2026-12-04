# Website Design Direction

_December 4, 2026. For the frontend-developer. Written in plain language for the owner too._

**Markers:** **(verify)** means I could not confirm it. Check it before launch.

---

## 1. Brand essence

### Positioning (what we stand for)

We find well-made clothing, shoes, bags and home pieces in thrift stores, estate sales and small consignment shops, and pass them on at fair prices. The look is coastal-preppy (crisp whites, soft pastels, sunshine) with a quiet, bookish confidence: no logos shouting, just good fabric and good design. Every piece is already made, so buying it means one less new thing produced. We'd rather you buy one good thing than five you'll toss. Real wool, real leather and solid stitching often cost less here than new, lower-quality versions do at the mall.

**The value line, said without naming anyone:** _"Better made than most new things, for a fraction of the price."_ Never name or knock other stores or brands.

### Name options

| # | Name | Why it works | Quick web check (Dec 4, 2026) |
|---|---|---|---|
| 1 | **Worth & Found** (recommended) | "Worth" hints at value and nods to Palm Beach's famous shopping street without saying it. "Found" is the thrift story. Sounds like an old bookshop. | No shop by this name found |
| 2 | **Palo & Palm** | Says the two places outright: Palo Alto and Palm Beach. Short and memorable. | No resale shop found. "Palm" is very common in fashion names, so the trademark risk is higher. |
| 3 | **Second Palm** | Second life plus coastal. Simple. | No business found |
| 4 | **Found & Kept** | "Finders keepers," made grown-up. Says "keep it, don't toss it." | No exact match. Many similar "Found ..." resale shops exist, so it's crowded. |
| 5 | **The Quiet Find** | Matches the "quiet luxury" mood. | No exact match, but "The Find" is a common resale shop name and "The Quiet Collection" exists on Etsy. Crowded. |

Rejected: **Twice Found** is already a resale boutique in Lancaster, PA.

**Recommendation: Worth & Found.** It carries both halves of the brand (value and discovery), works as a logo set in a serif, and doesn't tie you to a city you may not live in.

**Still needed before you print anything:**
- A proper **trademark search** (USPTO, plus state filings) by an attorney or filing service. A web search is not a trademark check. "Worth" was also the name of a historic Paris couture house, so ask the attorney about that specifically. **(verify)**
- Check that the **domain** and the **Instagram and Poshmark handles** are free. **(verify)**

---

## 2. Visual system

### Color palette

Mostly white and sand. Pastels are backgrounds only. Cardinal and evergreen are small accents, used sparingly.

| Role | Name | Hex | Use |
|---|---|---|---|
| Page background | Shell | `#FBF8F3` | Main background (warm off-white) |
| Card / photo background | White | `#FFFFFF` | Matches the pipeline's white product photos |
| Alt section background | Sand | `#F1EAE0` | Alternating sections, footer |
| Pastel accent 1 | Bougainvillea | `#F4C9C4` | Hero band, "New this week" strip. **Never for text.** |
| Pastel accent 2 | Lagoon | `#BFE3DF` | Journal and About sections. **Never for text.** |
| Main text | Ink (navy) | `#1B2A3A` | Headings and body text |
| Secondary text | Driftwood | `#5B6470` | Sizes, brands, captions, form borders |
| Accent 1 | Cardinal | `#8B1E24` | Price drops, the "Buy" button. Use sparingly. (Deliberately not Stanford's official red, to avoid any hint of affiliation.) |
| Accent 2 | Evergreen | `#1E4D3A` | Links, focus rings, secondary buttons |
| Hairline | Linen | `#DDD5C9` | Dividers only (decorative, not for text or form borders) |

### Contrast ratios (WCAG AA needs 4.5:1 for normal text, 3:1 for large text and form borders)

| Text color | On background | Ratio | Passes AA? |
|---|---|---|---|
| Ink `#1B2A3A` | Shell `#FBF8F3` | 13.8 : 1 | Yes (also AAA) |
| Ink | White | 14.6 : 1 | Yes (AAA) |
| Ink | Sand `#F1EAE0` | 12.2 : 1 | Yes (AAA) |
| Ink | Bougainvillea `#F4C9C4` | 9.7 : 1 | Yes (AAA) |
| Ink | Lagoon `#BFE3DF` | 10.6 : 1 | Yes (AAA) |
| Driftwood `#5B6470` | Shell | 5.7 : 1 | Yes |
| Driftwood | White | 6.0 : 1 | Yes |
| Driftwood | Sand | 5.0 : 1 | Yes |
| Cardinal `#8B1E24` | Shell | 8.6 : 1 | Yes (AAA) |
| Cardinal | Sand | 7.6 : 1 | Yes (AAA) |
| White text | on Cardinal button | 9.1 : 1 | Yes (AAA) |
| Evergreen `#1E4D3A` | Shell | 9.1 : 1 | Yes (AAA) |
| White text | on Evergreen button | 9.6 : 1 | Yes (AAA) |

_Calculated with the WCAG 2.x formula. The frontend-developer should re-check with a contrast tool after building._

**Rules:** never put text in a pastel color. Never put Driftwood text on a pastel. Don't use color alone to mean "sold" or "price drop"; always add a word.

### Typography (Google Fonts)

| Use | Font | Weight | Size (mobile / desktop) |
|---|---|---|---|
| Logo, H1, H2 | **Cormorant Garamond** | 600 (SemiBold) | H1 36 / 56 px, H2 28 / 40 px |
| H3, card titles | **Inter** | 500 | 16 / 18 px |
| Body | **Inter** | 400 | 16 / 17 px, line height 1.6 |
| Small labels (size, brand) | **Inter** | 500, letter-spacing 0.04em, uppercase | 12 / 13 px |
| Prices | **Inter** | 600, tabular numbers | 16 / 18 px |

- Cormorant is elegant but thin at small sizes. **Use it only at 24 px and up.** Everything small is Inter.
- Backup pairing if Cormorant feels too delicate: **Libre Caslon Text** + **Inter**.
- Load only the weights listed above to keep the site fast.

### Photography

- **Product photos:** use the pipeline's white-background square shots as-is. Cards sit on white, so photos blend into the card with no visible edge. Clean and consistent, like a catalog.
- **Lifestyle photos (home, About, Journal):** light, airy, natural daylight. Linen, wicker, a rattan chair, sun on a wood floor, a stack of books, a bike against a wall. Soft shadows, no harsh flash. Warm white balance.
- **Mix rule:** grids are always white-background product shots. Lifestyle photos appear only in full-width bands between grid sections (one per screen at most).
- **Optional later:** one "styled" photo per hero item (worn, or placed in a room) as the second image on the item page.
- **No** stock photos of thrift-store signs or logos. No photos of other stores' shelves or tags.

### Spacing and layout

- 8 px base grid. Spacing steps: 4, 8, 16, 24, 32, 48, 64, 96.
- Mobile side margins 16 px; desktop max content width 1200 px.
- Lots of white space. Sections separated by 64 px (mobile) or 96 px (desktop).
- Corners: 2 px on cards and photos (nearly square, feels tailored). Buttons 2 px too.

### Buttons

| Type | Look | Use |
|---|---|---|
| Primary | Cardinal fill, white text, Inter 500, 48 px tall, full width on mobile | "Buy on Poshmark" (one per screen) |
| Secondary | Evergreen 1.5 px outline, Evergreen text, transparent fill | "See all finds", "Other places to buy" |
| Text link | Evergreen, underlined | Inline links |
| Disabled / Sold | Sand fill, Driftwood text, no hover | "Sold" |

- Minimum tap target 48 x 48 px.
- Focus ring: 2 px Evergreen outline, 2 px offset. Never remove it.

### Item cards

- White background, no border, no shadow. A 1 px Linen line appears on hover (desktop only).
- Square photo (1:1). Second photo shows on hover (desktop only).
- Under the photo: BRAND (small caps label) / Short title (1 line, cut with "...") / Size · Price.
- Badges on the photo's top-left corner, at most one: "New with tags", "Price drop", "Local pickup", "Sold".

### Icons

- Thin line icons, 1.5 px stroke, rounded ends. **Lucide** (free, open source) fits.
- Needed: search, filter, close, heart (save, later), share, chevron, map pin (local pickup), ruler (measurements), info.
- No brand logos, ever, including marketplace logos unless their brand rules allow it **(verify Poshmark's brand guidelines before using its logo)**. Words like "Buy on Poshmark" are fine.

---

## 3. Site map and how buying works

```mermaid
graph TD
  H[Home] --> S[Shop the Finds]
  H --> A[Our Story]
  H --> J[The Find journal - optional]
  S --> I[Item page]
  I --> P[Buy on Poshmark - opens Poshmark]
  I --> O[Also on eBay / Mercari / Depop]
  I --> F[Local pickup - Facebook listing]
  H --> E[Email sign-up: new finds weekly]
  H --> L[Footer: How buying works, FAQ, Privacy, Contact]
```

### Pages

| Page | Purpose | Must have |
|---|---|---|
| **Home** | Show the vibe and the newest finds in 5 seconds | Hero, New this week (8 items), shop by category, short story band, email sign-up |
| **Shop the Finds** | Browse everything for sale | Grid, filters, sort, sold items hidden by default |
| **Item page** | Decide and buy | Photos, price, size, condition, flaws, measurements, Buy button |
| **Our Story** | Why we do this | Thrift-to-treasure story, how we choose items, how buying works |
| **The Find (journal)** | Optional. Styling notes, "find of the week" | Add later. Only if the owner wants to write once a month or more |
| **How buying works** | Answer "why does this go to Poshmark?" | 3 steps, shipping, returns (Poshmark's rules), contact |

### Filters on Shop

- **Category:** Women, Men, Kids, Shoes, Bags & Accessories, Home
- **Size:** chips (XS-XL, numeric sizes, shoe sizes). Remember the last size picked on this device ("My size").
- **Brand:** searchable list, sorted by count
- **Price:** Under $25, $25-50, $50-100, $100+
- **Season:** Winter, Holiday, Year-round. (Map the pipeline's `new-year` to "Year-round" or a "Fresh start" collection in January. Hide summer items while they're on hold.)
- **Condition:** New with tags, Like new, Gently worn
- **Sort:** Newest (default), Price low to high, Price high to low

Mobile: one "Filter" button opens a bottom sheet. Applied filters show as removable chips above the grid. Show the result count on the "Show 42 finds" button.

### How buying works: recommendation

| Option | Pros | Cons |
|---|---|---|
| **(a) Each item links to its Poshmark listing** | No checkout to build. No overselling: Poshmark and your crosslister already handle "sold." Poshmark handles payment, label, buyer protection and sales tax. | Poshmark keeps its 20% fee ($2.95 under $15). Buyer leaves your site. |
| **(b) Your own checkout (e.g. Shopify)** | No Poshmark fee. You own the customer relationship and email list. | Monthly fee **(verify current Shopify pricing)**. **Overselling risk**: an item can sell on Poshmark and your site at the same time unless your crosslister auto-delists Shopify too **(verify Vendoo / List Perfectly Shopify support)**. You must handle sales tax **(ask your CPA)**, returns, fraud, customer service, privacy policy. More work per sale. |
| **(c) Hybrid** | Start with (a), add (b) later only for items where the fee hurts most | Two systems to keep in sync |

**My recommendation: start with (a), plan for (c).**

1. **Launch:** the website is a beautiful catalog. Every item has a **"Buy on Poshmark"** button, plus smaller "Also on eBay / Mercari" links. Large home items get **"Local pickup"** linking to the Facebook Marketplace listing. Zero overselling risk, nothing new to manage.
2. **After 3 months:** if the site brings real traffic and email sign-ups, add your own checkout for higher-priced items ($50+), **only if** your crosslister can auto-delist your store. Talk to your CPA about sales tax first.

**Platform rules to respect (important):**
- Linking **from** your site **to** Poshmark is fine. Do **not** put your website link in Poshmark listings or messages, or invite Poshmark buyers to buy off Poshmark. Poshmark bans moving sales off its platform, and other marketplaces have similar rules. **(verify current Poshmark terms)**
- Do not email or market to past Poshmark buyers. They are Poshmark's customers. Your email list must be people who sign up on your site.

---

## 4. Wireframes (mobile-first)

### Home page (mobile)

```
+--------------------------------------+
| [=]     Worth & Found      [search]  |  Sticky header, Shell bg
+--------------------------------------+
| [Bougainvillea band]                 |
|  Well made. Well found.              |  H1, Cormorant
|  Fairly priced.                      |
|  Hand-picked secondhand clothing,    |  Subhead, Inter
|  shoes, bags and home pieces.        |
|  [ Shop the finds ]  (Cardinal)      |
|  [lifestyle photo, 4:5]              |
+--------------------------------------+
|  NEW THIS WEEK            See all >  |
|  +--------+  +--------+              |  2-column grid, 8 items
|  | photo  |  | photo  |              |
|  +--------+  +--------+              |
|  BRAND       BRAND                   |
|  Title...    Title...                |
|  M · $34     8 · $48                 |
|  ... (4 rows)                        |
+--------------------------------------+
|  SHOP BY                             |  Horizontal scroll of
|  (Women)(Men)(Shoes)(Bags)(Home)     |  round-cornered chips
+--------------------------------------+
| [Lagoon band]                        |
|  Already made. Still beautiful.      |  H2
|  2-3 sentences of the story.         |
|  Our story >                         |
+--------------------------------------+
|  SEASONAL EDIT: Winter coats & boots |  Changes monthly
|  [horizontal scroll of cards]        |  (follows selling priorities)
+--------------------------------------+
|  HOW BUYING WORKS                    |
|  1 Pick a find  2 Buy on Poshmark    |
|  3 It ships fast                     |
+--------------------------------------+
|  New finds, once a week.             |  Email sign-up
|  [ email address      ] [Sign up]    |
|  No spam. Unsubscribe anytime.       |
+--------------------------------------+
| [Sand footer] Shop · Our story ·     |
| How buying works · FAQ · Privacy ·   |
| Contact · Instagram                  |
| Not affiliated with any brand shown. |
+--------------------------------------+
```

Desktop: hero splits 50/50 (text left, photo right); New this week becomes 4 columns.

### Item card

```
+------------------+
|[New with tags]   |  One badge max
|                  |
|   white-bg photo |  1:1, lazy-loaded
|                  |
+------------------+
 J.CREW              12px label, Driftwood
 Wool peacoat, navy  16px Inter 500, 1 line
 M · $54             Size Driftwood · price Ink
     $60 crossed     Only if price dropped (Driftwood, strikethrough, + word "Price drop" badge)
```

Whole card is one tap target. Sold card: photo at 60% opacity, "Sold" badge, price hidden.

### Item page (mobile)

```
+--------------------------------------+
| < Back to finds                      |
+--------------------------------------+
| [ photo 1:1, swipe for more ]        |
|  o o o o  (dots + "1 of 6")          |
+--------------------------------------+
| J.CREW                               |
| Wool peacoat, navy                   |  H1 here uses Inter 600, 22px
| $54                                  |
| Size M · Like new                    |
|                                      |
| [ Buy on Poshmark ] (Cardinal, full) |  Primary action, above the fold
| Also on: eBay · Mercari              |  Text links
| Opens Poshmark. Shipping and         |  Small Driftwood note
| returns follow Poshmark's policy.    |
+--------------------------------------+
| THE DETAILS                          |
| Description (from pipeline)          |
| Color: Navy  Material: Wool blend    |
| Condition: Like new                  |
| Flaws: Small pull on left sleeve     |  Always shown if any. Never hidden.
+--------------------------------------+
| MEASUREMENTS (if available)          |  Collapsible
+--------------------------------------+
| WHY WE PICKED IT                     |  Optional 1 line by owner
+--------------------------------------+
| YOU MIGHT ALSO LIKE                  |  4 cards: same size or category
+--------------------------------------+
```

- Sticky bottom bar on scroll: price + "Buy on Poshmark".
- **Taps from home to buying: 2** (card, then Buy). The rest happens in Poshmark.
- Local pickup item: replace the button with **"See local pickup listing"** and show "Local pickup only, [general area]". Never show an address.

---

## 5. Voice and copy

### Tone rules

1. **Warm, short, confident.** Like a friend with great taste, not a salesperson.
2. **Show, don't preach.** Talk about the wool, the stitching, the find. Let sustainability be the quiet reason, not the headline every time.
3. **No guilt.** Never shame anyone for buying new.
4. **No knocking others.** Don't name or compare against other stores or brands.
5. **Honest about flaws.** Say them plainly. It builds trust.
6. **Plain words.** No "curated luxury experience," no "eco-warrior," no "dupe."
7. **Sentence case** for headings and buttons.

### Homepage hero

- **Headline (recommended):** **Well made. Well found. Fairly priced.**
- Alternatives:
  1. Good things, found again.
  2. The good stuff is already made.
  3. Quiet quality, second time around.
- **Subhead:** Hand-picked secondhand clothing, shoes, bags and home pieces, chosen for how they're made and priced to move on to you.

### About page opening

> Some of the best-made things we've ever owned came from thrift stores, estate sales and little consignment shops: a wool coat with real horn buttons, leather boots resoled twice and ready for more, a linen shirt that only gets softer. We started Worth & Found to pass those pieces along at fair prices. We keep our margins small so things move quickly to someone who'll wear them. Everything here already exists. We'd just like it to be loved a while longer.

(The owner should edit the examples to match real finds.)

### Microcopy

| Where | Copy |
|---|---|
| Hero button | Shop the finds |
| Item primary button | Buy on Poshmark |
| Item secondary | Also on eBay · Mercari |
| Under buy button | Opens Poshmark. Shipping and returns follow Poshmark's policy. |
| Local pickup button | See local pickup listing |
| Local badge | Local pickup |
| Filter button | Filter |
| Apply filters | Show 42 finds |
| Clear filters | Clear all |
| Email sign-up | New finds, once a week. / Sign up / No spam. Unsubscribe anytime. |
| Sign-up success | You're in. Watch for new finds on [day]. |
| Badge: price dropped | Price drop |
| Badge: NWT | New with tags |
| **Sold badge** | Sold |
| **Sold item page** | This one found a home. Here are a few like it. |
| **Empty: no filter results** | Nothing in that combo right now. New finds arrive every week. [Clear filters] |
| **Empty: category with no items** | We're out of [Shoes] for the moment. Check back soon, or sign up and we'll tell you when new ones land. |
| **Empty: search** | No finds for "[term]". Try a brand or item type, like "wool coat." |
| Page not found | This page wandered off. [Back to the finds] |
| Error loading | Something went wrong on our end. Try again in a moment. |
| Footer note | Brand names describe items only. We're not affiliated with any brand shown. |

### Condition labels (map from the pipeline)

| Pipeline value | Shown on site |
|---|---|
| `new_with_tags` | New with tags |
| `new_without_tags` | New, no tags |
| `like_new` | Like new |
| `good` | Gently worn |
| `fair` | Well loved (see notes) |

---

## 6. Content guardrails

**Affiliation**
- Don't name Goodwill or any specific thrift or consignment store. Say "thrift stores, estate sales and small consignment shops."
- Brand names appear only as plain text describing the item. No brand logos, no brand fonts, no "official" or "authorized."
- Footer on every page: "Not affiliated with any brand shown."
- Don't use the words "Stanford," "Palo Alto" or "Palm Beach" in branding or copy. The mood borrows from those places; the words would suggest a connection we don't have.

**Sustainability claims**
- No numbers we can't prove ("saves 700 gallons of water," "cuts CO2 by 80%"). Even if they come from studies, they're about averages, not our items.
- Avoid vague green labels: "eco-friendly," "carbon neutral," "zero waste," "sustainable" as a product claim. The US FTC watches environmental claims (its "Green Guides") **(verify current version with an attorney)**.
- Safe, true statements: "Every piece here is pre-owned." "Buying secondhand means nothing new had to be made for you." "Things we can't sell are donated or recycled" (only if true).
- No guilt or shaming copy.

**Authenticity (designer items)**
- Never write "authentic," "guaranteed authentic" or "100% real" on our own site. We are not an authentication service.
- Use: "Checked carefully by us. Buying on Poshmark includes Poshmark's buyer protection, and Poshmark authenticates eligible higher-priced items." **(verify Poshmark's current authentication threshold and wording)**
- The pipeline already holds possible fakes as `needs_review`. **Items marked `needs_review` never appear on the site.**
- If we ever add our own checkout, designer items need a clear return policy for authenticity disputes.

**Prices and shipping**
- Never promise delivery dates. Use the pipeline's softened holiday note wording ("Ships fast. Order by Dec 15 for the best chance...").
- Don't show "was $X at retail" comparisons. Only show our own price drops.

**Private data**
- `listing.json` contains **cost, floor, estimated profit and market price**. These must **never** be published. See the checklist.

---

## 7. Build checklist for the frontend-developer

**Data**
- [ ] Build step reads `output/<SKU>/listing.json` and writes a public `items.json` with a **whitelist** of fields only: SKU, title, brand, category, size, color, material, condition, flaws, description, season, price, status, photos. **Never** copy `pricing.floor`, `cost`, `est_profit`, `market_price`, `review_reasons` or `source_folder`.
- [ ] Show only items with status `ready` or `listed_on_ebay`. Hide `needs_review`, `ebay_failed` and any `hold_*` status.
- [ ] Add a place to store each item's **Poshmark URL** (and eBay, Mercari, Facebook URLs). The pipeline doesn't save these yet. Options: a simple `links.json` per SKU, or a column in `inventory.csv`. Ask the software-architect. Items with no Poshmark URL show "Coming soon" instead of a Buy button.
- [ ] **Sold sync:** the pipeline doesn't know when something sells. Phase 1: a `sold` flag the owner sets (or a sold export from the crosslister). Show sold items for 14 days, then hide them. **This is the biggest open question.** A stale "available" item that's actually sold frustrates buyers.
- [ ] Price shown = the Poshmark price from the pipeline (the button goes there). Apply markdowns from `markdowns.csv`.
- [ ] Photos: serve from `PHOTO_PUBLIC_BASE_URL`, resized (400 px for cards, 1200 px for the item page), WebP, lazy-loaded. Alt text = item title.

**Build**
- [ ] Mobile-first, works at 360 px wide.
- [ ] Design tokens (colors, fonts, spacing) from section 2 in one file.
- [ ] Pages: Home, Shop, Item, Our Story, How buying works, FAQ, Privacy, 404.
- [ ] Filters and sort from section 3, with filter state in the URL so links can be shared.
- [ ] Buy links open in a new tab and are labeled clearly.
- [ ] Email sign-up through a hosted tool (e.g. Mailchimp, Buttondown) with double opt-in. Privacy policy before launch.
- [ ] Basic product structured data for search engines, with availability set to sold or in stock.
- [ ] Privacy-friendly analytics (page views, Buy-button clicks per item).

**Quality**
- [ ] Re-check contrast with a tool. Keyboard and screen-reader test. 48 px tap targets.
- [ ] Page loads in under 2.5 seconds on a mid-range phone.
- [ ] Copy review against section 6 before launch.

**Owner decisions needed**
- [ ] Final name, after the trademark and domain check.
- [ ] Who updates Poshmark links and sold status, and how often.
- [ ] Hosting budget. A static site is very cheap; Shopify has a monthly fee.
- [ ] Whether to write The Find journal (only if posting at least monthly).

---

## Needs checking (summary)

1. Trademark and domain for the chosen name (attorney).
2. Poshmark's rules on off-platform links and logo use.
3. Poshmark's authentication threshold and wording.
4. Shopify pricing and whether Vendoo or List Perfectly can auto-delist a Shopify store.
5. Sales tax duties for your own checkout (CPA).
6. FTC Green Guides wording for sustainability copy (attorney).

## Sources (name checks, Dec 4, 2026)
- [Twice Found Resale Boutique, Lancaster PA (Visit Lancaster City)](https://visitlancastercity.com/business-directory/category/clothing-accessories/twice-found)
- [The Find, Chelsea MI (Ann Arbor Observer)](https://annarborobserver.com/the-find-opens-on-chelseas-middle-st/)
- [The Quiet Collection (Etsy)](https://www.etsy.com/it/shop/TheQuietCollection)
- [Found Secondhand (eBay)](https://www.ebay.com/str/foundsecondhand)
- [Palo Studios (Thingtesting)](https://thingtesting.com/brands/palo-studios)
