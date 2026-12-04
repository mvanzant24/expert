# Website Design Direction

_December 4, 2026, revision 2 (adds the owner's input: neutrals with pops of color, high-end, a well-traveled designer's eye). For the frontend-developer. Written in plain language for the owner too._

**Markers:** **(verify)** means I could not confirm it. Check it before launch. **[brackets]** are placeholders for the owner to fill in.

---

## 1. Brand essence

### Positioning (what we stand for)

A former designer with years in the business, and a lot of travel, picks pre-owned clothing, shoes, bags and home pieces with a trained eye. Some are found in cities like [Paris and London]; many come from small consignment and thrift shops close to home. What they share is the standard: good cut, good material, good making. Passing them on is our way of giving back, by keeping beautiful, well-made things in circulation rather than making more. The luxury here is the eye, not the markup. Prices stay fair, because the point is for these pieces to be worn.

**The value line, said without naming anyone:** _"Better made than most things sold new, at a fraction of the price."_ Never name or knock other stores or brands.

**Feel:** a travel or design magazine. Calm pages, generous white space, fine lines, beautiful type, a few confident hits of color. Never bargain-bin: no starbursts, no "DEAL!", no countdown timers.

### A tension to manage (please read)

The business model is **fair prices, fast turnover, small profit**. A high-end look can make shoppers expect high prices, or make everyday brands look out of place. My advice:
- Keep the high-end feel in the **design, writing and selection**, not in higher prices. Don't raise prices to match the look; your sell-through depends on them.
- Show prices clearly. Hiding prices reads as expensive and slows sales.
- The site makes a good mid-market piece (a wool coat, leather boots) look as considered as a designer one. That's the designer's eye at work.
- Buyers still check out on Poshmark, which doesn't look high-end. That's fine for now (see section 3).

### Name options (re-evaluated)

**Worth & Found no longer fits as well.** With the new atelier and couture-adjacent feel, "Worth" sits too close to the historic Paris couture house **House of Worth**, whose name still has active trademark records (a company called House of Worth Limited appears in 2025 Australian trademark records). That raises the risk of confusion. I'd move away from it.

| # | Name | Why it works | Quick web check (Dec 4, 2026) |
|---|---|---|---|
| 1 | **Second Atelier** (recommended) | An atelier is a designer's studio. "Second" says second life. Together: a designer's studio for pieces on their second chapter. Tells the owner's story in two words. | No business by this name found |
| 2 | **Atlas & Atelier** | Travel (atlas) plus design (atelier). Editorial and memorable. | No business found. "Atlas" is very common in trademarks, so expect a harder legal check. |
| 3 | **Maison Trouvée** | French for "the found house." Elegant. | No exact match, but vintage dealers named "Trouvé" exist. **Risk:** a French name may suggest the items are French, which conflicts with the provenance rules in section 6. |
| 4 | **Trouvaille** | French for "a lucky find." | **Crowded:** used by shops in Seattle and Toronto and an eBay seller. Not recommended. |
| 5 | **Worth & Found** | Value plus discovery | See the House of Worth concern above. |

Rejected: **Well Traveled** (an eBay vintage store "welltraveledclothiers" exists, and the name suggests each item traveled). **Twice Found** (a resale boutique in Lancaster, PA).

**Recommendation: Second Atelier.** It's English-led, so it doesn't imply French-made goods. It puts the designer background up front and says "pre-owned" gracefully. It also works as a monogram ("SA") on tags, packaging and Instagram.

**Still needed before you print anything:**
- A proper **trademark search** (USPTO and state) by an attorney or filing service. A web search is not a trademark check. **(verify)**
- Check that the **domain** and the **Instagram and Poshmark handles** are free. **(verify)**

---

## 2. Visual system

### Color palette: neutrals with pops of color

About 90% of every screen is neutral: ivory, stone and espresso. The three pops are like a silk scarf on a camel coat. Use **one pop per screen area**, small: a tag, a link underline, a hover state, a single word.

| Role | Name | Hex | Use |
|---|---|---|---|
| Page background | Ivory | `#FAF7F2` | Main background |
| Product photo background | White | `#FFFFFF` | Matches the pipeline's white product photos |
| Alt section background | Stone | `#EDE7DE` | Alternating sections, footer, sold button |
| Fine rules | Greige | `#D9D1C5` | 1 px dividers and hairlines only. Decorative, never text. |
| Main text | Espresso | `#2B211C` | Headings, body text, primary button fill |
| Secondary text | Taupe | `#6B6259` | Brand labels, sizes, captions, form borders |
| **Pop 1** | Riviera Orange | `#EE6A2C` | Tag fills with Espresso text ("New arrival," "The Edit"), small dots and marks. **Never as text on light backgrounds.** |
| Pop 1, text version | Burnt Orange | `#A63E14` | "Price drop" text, the one word you want to pop in a headline |
| **Pop 2** | Paris Blue | `#234A8C` | Links, hover state on buttons, focus rings, journal accents |
| **Pop 3** | Emerald | `#0F5C45` | "Found in" labels, Curator's notes accent, "New with tags" |

Dropped: the pastel pink and aqua from revision 1, and the cardinal red. Three pops is the limit.

### Contrast ratios (WCAG AA: 4.5:1 for normal text; 3:1 for large text and form borders)

| Text color | On background | Ratio | Passes AA? |
|---|---|---|---|
| Espresso `#2B211C` | Ivory `#FAF7F2` | 14.7 : 1 | Yes (AAA) |
| Espresso | White | 15.7 : 1 | Yes (AAA) |
| Espresso | Stone `#EDE7DE` | 12.8 : 1 | Yes (AAA) |
| Ivory text | on Espresso button | 14.7 : 1 | Yes (AAA) |
| Taupe `#6B6259` | Ivory | 5.6 : 1 | Yes |
| Taupe | White | 6.0 : 1 | Yes |
| Taupe | Stone | 4.9 : 1 | Yes |
| Espresso text | on Riviera Orange tag `#EE6A2C` | 5.1 : 1 | Yes |
| Riviera Orange | as text on Ivory | 2.9 : 1 | **No.** Decorative use only. |
| Burnt Orange `#A63E14` | Ivory | 5.9 : 1 | Yes |
| Paris Blue `#234A8C` | Ivory | 8.1 : 1 | Yes (AAA) |
| Paris Blue | Stone | 7.0 : 1 | Yes (AAA) |
| White text | on Paris Blue (button hover) | 8.6 : 1 | Yes (AAA) |
| Emerald `#0F5C45` | Ivory | 7.5 : 1 | Yes (AAA) |
| Emerald | Stone | 6.5 : 1 | Yes |
| White text | on Emerald | 8.0 : 1 | Yes (AAA) |

_Calculated with the WCAG 2.x formula. The frontend-developer should re-check with a contrast tool after building._

**Rules:** never put text in Riviera Orange or Greige. Don't use color alone to mean "sold" or "price drop"; always add a word.

### Typography (Google Fonts)

| Use | Font | Weight | Size (mobile / desktop) |
|---|---|---|---|
| Logo, H1, H2 | **Bodoni Moda** (magazine-style serif with high contrast) | 500 | H1 38 / 64 px, H2 28 / 44 px |
| Curator's notes, pull quotes | **Bodoni Moda Italic** | 400 | 20 / 24 px |
| H3, card titles | **Inter** | 500 | 15 / 16 px |
| Body | **Inter** | 400 | 16 / 17 px, line height 1.65 |
| Small labels (brand, "Found in") | **Inter** | 500, uppercase, letter-spacing 0.12em | 11 / 12 px |
| Prices | **Inter** | 500, tabular numbers | 15 / 16 px |

- Bodoni's thin strokes vanish at small sizes. **Use it only at 20 px and up.** Everything small is Inter.
- Softer alternative if Bodoni feels too fashion-magazine: **Cormorant Garamond** 600 + Inter.
- Load only the weights listed to keep the site fast.

### Photography

- **Product photos:** use the pipeline's white-background squares as-is. They sit on white cards and look like a museum or catalog shot.
- **Editorial photos (hero, About, Journal):** natural light, real places, a sense of travel. A stack of books and a passport, a hotel windowsill, a market stall, a studio table with swatches and sketches. Muted, warm color with one colorful object in frame (echoing the pops).
- **Truth rule:** travel photos illustrate the curator's story. **Never pair a travel photo with a specific item** unless that item was found there (see section 6).
- **Mix rule:** product grids are always white-background shots. Editorial photos appear only in full-width bands between sections.
- **Optional later:** one styled photo (worn, or placed in a room) as the second image for featured pieces.
- No stock photos of landmarks (Eiffel Tower and so on). It reads as touristy, not well-traveled. Use the owner's own travel photos.

### Spacing and layout

- 8 px base grid. Steps: 4, 8, 16, 24, 32, 48, 64, 96, 128.
- Mobile side margins 20 px; desktop max width 1240 px.
- **White space is the luxury signal.** Sections separated by 80 px (mobile) or 128 px (desktop).
- Fine 1 px Greige rules between sections and under section labels, like a magazine.
- Square corners (0 px) on photos and buttons. Tailored, not bubbly.

### Buttons

| Type | Look | Use |
|---|---|---|
| Primary | Espresso fill, Ivory text, Inter 500, uppercase, letter-spacing 0.1em, 48 px tall, full width on mobile. **Hover/press: Paris Blue fill.** | "Buy on Poshmark" (one per screen) |
| Secondary | 1 px Espresso outline, Espresso text. Hover: Paris Blue text and outline. | "Shop the collection," "Read the journal" |
| Text link | Espresso text with 1 px underline; hover turns Paris Blue | Inline links |
| Sold | Stone fill, Taupe text, no hover | "Sold" |

- Minimum tap target 48 x 48 px.
- Focus ring: 2 px Paris Blue outline, 2 px offset. Never remove it.

### Item cards

- White photo, no border, no shadow, square corners.
- Second photo shows on hover (desktop).
- Under the photo: BRAND (small label, Taupe) / Short title (1 line) / Size · Price.
- **Optional "Found in" line** in Emerald small caps, only if filled in (see section 6).
- At most one tag on the photo: "New arrival" (Riviera Orange fill), "New with tags" (Emerald fill, white text), "Price drop" (Burnt Orange text on Ivory), "Local pickup," "Sold."

### Icons

- Thin line icons, 1 px stroke. **Lucide** (free, open source) fits.
- Needed: search, filter, close, share, chevron, map pin (local pickup and "Found in"), ruler (measurements), info.
- No brand logos, including marketplace logos unless their brand rules allow it **(verify Poshmark's brand guidelines)**. Words like "Buy on Poshmark" are fine.

---

## 3. Site map and how buying works

```mermaid
graph TD
  H[Home] --> S[The Collection]
  H --> E[The Edit - curator's monthly picks]
  H --> A[Our Story]
  H --> J[From Our Travels - journal]
  S --> I[Item page]
  E --> I
  J --> I
  I --> P[Buy on Poshmark]
  I --> O[Also on eBay / Mercari / Depop]
  I --> F[Local pickup - Facebook listing]
  H --> L[Footer: How buying works, FAQ, Privacy, Contact]
```

### Pages

| Page | Purpose | Must have |
|---|---|---|
| **Home** | Set the mood and show new pieces in 5 seconds | Hero, New arrivals, The Edit, story band, From Our Travels, email sign-up |
| **The Collection** (shop) | Browse everything for sale | Grid, filters, sort, sold items hidden by default |
| **The Edit** | A monthly selection of 6 to 12 pieces with a one-line curator's note each | Changes monthly. Follows the selling priorities (e.g. winter coats and boots in December). |
| **Item page** | Decide and buy | Photos, price, size, condition, flaws, measurements, curator's note (optional), Buy button |
| **Our Story** | The designer-turned-curator story | Opening below, how pieces are chosen, how buying works |
| **From Our Travels** (journal) | Short pieces about trips, shops, design | Optional, monthly at most. Only link items actually found on that trip. |
| **How buying works** | Answer "why does this go to Poshmark?" | 3 steps, shipping, returns (Poshmark's rules), contact |

### Filters on The Collection

- **Category:** Women, Men, Shoes, Bags & Accessories, Home (Kids only if you carry enough)
- **Size:** chips. Remember the last size picked on this device ("My size").
- **Designer / brand:** searchable list
- **Price:** Under $25, $25–50, $50–100, $100+
- **Season:** Winter, Holiday, Year-round (map the pipeline's `new-year` to Year-round; hide held summer items)
- **Condition:** New with tags, Like new, Gently worn
- **Sort:** Newest (default), Price low to high, Price high to low

Mobile: one "Filter" button opens a bottom sheet. Applied filters show as removable chips. The apply button shows the count: "Show 42 pieces."

### How buying works: recommendation (unchanged)

| Option | Pros | Cons |
|---|---|---|
| **(a) Each item links to its Poshmark listing** | No checkout to build. No overselling: Poshmark and your crosslister already handle "sold." Poshmark handles payment, label, buyer protection and sales tax. | Poshmark keeps 20% ($2.95 under $15). Buyer leaves your site, and Poshmark doesn't look high-end. |
| **(b) Your own checkout (e.g. Shopify)** | No Poshmark fee. A fully branded experience. You own the customer list. | Monthly fee **(verify Shopify pricing)**. **Overselling risk** unless your crosslister auto-delists your store **(verify Vendoo / List Perfectly Shopify support)**. You handle sales tax **(ask your CPA)**, returns, fraud and customer service. |
| **(c) Hybrid** | Start with (a), add (b) for higher-priced pieces | Two systems to keep in sync |

**Recommendation: start with (a), plan for (c).** The high-end clientele makes (c) more attractive later: a branded checkout for $100+ designer pieces is where the 20% fee hurts most and the experience matters most. Add it only once the site brings real traffic **and** your crosslister can auto-delist your own store.

**Platform rules (important):**
- Linking **from** your site **to** Poshmark is fine. Do **not** put your website link in Poshmark listings or messages, or invite Poshmark buyers to buy off Poshmark. **(verify current Poshmark terms)**
- Don't email or market to past Poshmark buyers. Your email list must be people who sign up on your site.

---

## 4. Wireframes (mobile-first)

### Home page (mobile)

```
+--------------------------------------+
| [=]     SECOND ATELIER     [search]  |  Sticky header, Ivory, 1px Greige rule below
+--------------------------------------+
|  [full-bleed editorial photo, 4:5]   |  Owner's own travel or studio photo
|                                      |
|  Chosen with a designer's eye.       |  H1, Bodoni Moda
|  Pre-owned clothing, shoes, bags     |  Subhead, Inter
|  and home pieces, found from         |
|  [cities] to the little shops        |
|  close to home.                      |
|  [ SHOP THE COLLECTION ] (Espresso)  |
+--------------------------------------+
|  NEW ARRIVALS              View all  |  Label + 1px rule
|  +--------+  +--------+              |  2-column grid, 8 items
|  | photo  |  | photo  |              |
|  +--------+  +--------+              |
|  BRAND       BRAND                   |
|  Title       Title                   |
|  M · $54     8 · $48                 |
+--------------------------------------+
| [Stone band]                         |
|  THE EDIT · DECEMBER                 |  Small label, Riviera Orange dot
|  Coats worth keeping.                |  H2, Bodoni Moda
|  "Three wool coats I'd wear          |  Curator's note, Bodoni italic
|   myself this winter."  - [Name]     |
|  [horizontal scroll: 6 cards,        |
|   each with a one-line note]         |
|  [ SEE THE EDIT ]                    |
+--------------------------------------+
|  OUR STORY                           |
|  [studio photo, 3:2]                 |
|  After [years] as a designer, I      |  2-3 sentences from About
|  started passing on the pieces I     |
|  couldn't stop noticing...           |
|  Read our story                      |  Text link
+--------------------------------------+
|  FROM OUR TRAVELS                    |  Journal
|  [photo] A morning at [market]       |  3 stacked cards: photo,
|  [photo] What a designer looks for   |  title, 1-line teaser
|  [photo] ...                         |
|  Read the journal                    |
+--------------------------------------+
|  HOW BUYING WORKS                    |
|  1 Choose a piece                    |
|  2 Buy securely on Poshmark          |
|  3 It ships to you                   |
+--------------------------------------+
|  New arrivals, once a week.          |  Email sign-up
|  [ email address ] [ SIGN UP ]       |
|  No spam. Unsubscribe anytime.       |
+--------------------------------------+
| [Stone footer] Collection · The Edit |
| · Our Story · Journal · How buying   |
| works · FAQ · Privacy · Contact      |
| Brand names describe items only.     |
| Not affiliated with any brand shown. |
+--------------------------------------+
```

Desktop: hero text overlays the left third of a wide photo (or sits beside it); New arrivals becomes 4 columns; The Edit shows as a 3-column grid with notes under each piece.

If the owner won't keep the journal going, hide that section. An abandoned journal looks worse than none.

### Item card

```
+------------------+
|[New arrival]     |  One tag max
|                  |
|   white-bg photo |  1:1, lazy-loaded
|                  |
+------------------+
 MAX MARA            11px label, Taupe
 Camel wool coat     15px Inter 500, 1 line
 M · $120            Size Taupe · price Espresso
 FOUND IN LONDON     Optional. Emerald. Only if true.
```

Sold card: photo at 60% opacity, "Sold" tag, price hidden.

### Item page (mobile)

```
+--------------------------------------+
| < The Collection                     |
+--------------------------------------+
| [ photo 1:1, swipe for more ]        |
|  1 / 6                               |
+--------------------------------------+
| MAX MARA                             |
| Camel wool coat                      |  Inter 500, 22px
| $120                                 |
| Size M · Like new                    |
| FOUND IN LONDON (optional, Emerald)  |
|                                      |
| [ BUY ON POSHMARK ] (Espresso, full) |
| Also on eBay · Mercari               |
| Opens Poshmark. Shipping and returns |  Small Taupe note
| follow Poshmark's policy.            |
+--------------------------------------+
| CURATOR'S NOTE (optional)            |
| "The kind of coat that outlives      |  Bodoni italic, Emerald rule
|  trends. Look at the hand-finished   |  on the left
|  lapel."                             |
+--------------------------------------+
| THE DETAILS                          |
| Description (from pipeline)          |
| Color · Material · Condition         |
| Flaws: Small pull on left sleeve     |  Always shown if any
+--------------------------------------+
| MEASUREMENTS (collapsible)           |
+--------------------------------------+
| YOU MAY ALSO LIKE                    |  4 cards
+--------------------------------------+
```

- Sticky bottom bar on scroll: price + "Buy on Poshmark."
- **Taps from home to buying: 2** (card, then Buy).
- Local pickup items: the button becomes "See local pickup listing," plus "Local pickup only, [general area]." Never show an address.

---

## 5. Voice and copy

### Tone rules

1. **Editorial, warm, assured.** Like a design magazine writer who's also your well-dressed friend. Short sentences.
2. **Talk about the making.** Fabric, cut, construction, finish. That's the designer's eye.
3. **Travel is the curator's story, not a sales claim.** "I've spent years looking at clothes in [cities]" is fine. "Parisian chic jacket" is not, unless it came from Paris.
4. **Giving back, quietly.** "Keeping beautiful things in circulation." No guilt, no lectures, no shaming anyone for buying new.
5. **No bargain language.** Not "steal," "deal," "cheap," "dupe," "score." Say "fairly priced" or just show the price.
6. **No knocking others.** Never name or compare against stores or brands.
7. **Honest about flaws.** Plainly stated. Trust is part of luxury.
8. Sentence case for headings. Uppercase only for small labels and buttons.

### Homepage hero

- **Headline (recommended):** **Chosen with a designer's eye.**
- Alternatives:
  1. A designer's eye. A well-traveled closet.
  2. Beautiful things, kept in circulation.
  3. Made well. Found well. Passed on.
- **Subhead:** Pre-owned clothing, shoes, bags and home pieces, found from [cities] to the little shops close to home, and passed on at fair prices.
  - Use "[cities]" only for places where you've genuinely sourced pieces. If unsure, use: "found near and far."

### About page opening (owner fills in the brackets; nothing here should be invented)

> I spent [years in design] as a [type of designer, e.g. fashion / interior / textile designer], [one true detail, e.g. working with ___ / designing for ___]. That work trained my eye for the things most people never notice: the weight of a fabric, a seam finished by hand, a shape that still looks right decades later. Traveling through [cities] taught me that the most beautiful pieces are often already out there, waiting in a consignment shop in [city] or on a thrift rack near home. Second Atelier is how I give back: I find those pieces, choose only the ones worth keeping, and pass them on at fair prices, so well-made things stay in circulation instead of new ones being made.

Do not publish until every bracket is filled with something true. Don't name past employers or clients without checking any confidentiality agreements **(verify with the owner)**.

### Microcopy

| Where | Copy |
|---|---|
| Hero button | Shop the collection |
| Item primary button | Buy on Poshmark |
| Item secondary | Also on eBay · Mercari |
| Under buy button | Opens Poshmark. Shipping and returns follow Poshmark's policy. |
| Local pickup button | See local pickup listing |
| "Found in" label | Found in [City] |
| Curator's note label | Curator's note |
| The Edit label | The Edit · [Month] |
| Filter button / apply | Filter / Show 42 pieces |
| Clear filters | Clear all |
| Email sign-up | New arrivals, once a week. / Sign up / No spam. Unsubscribe anytime. |
| Sign-up success | Welcome. Watch for new arrivals on [day]. |
| Tags | New arrival · New with tags · Price drop · Local pickup · Sold |
| **Sold item page** | This piece has found its next home. A few others you may like: |
| **Empty: no filter results** | Nothing matches just now. New pieces arrive every week. [Clear filters] |
| **Empty: category** | Our [Shoes] are all spoken for at the moment. Sign up and we'll tell you when new ones arrive. |
| **Empty: search** | Nothing for "[term]" yet. Try a designer or a piece, like "wool coat." |
| Page not found | This page has wandered off. [Back to the collection] |
| Error loading | Something went wrong on our end. Please try again in a moment. |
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

**Truthful provenance (new, important)**
- **Never imply an item came from Paris, London or anywhere else unless it did.** The travel story belongs to the curator and the brand, not to each item.
- **"Found in" is an optional per-item field.** Fill it in only when it's true, from the owner's own knowledge. Leave it blank otherwise. Blank is normal and shows nothing.
- The AI description step must **never** fill in "Found in" or mention cities, travel or origin. It can't know where something was bought. (The pipeline doesn't do this today; keep it that way.)
- "Found in" means where **you** acquired it. It is not "Made in." Only state "Made in [country]" if the label says so.
- No travel words in item titles or descriptions ("Parisian," "London-sourced," "European find") unless that item's "Found in" is filled and matches.
- Journal posts and The Edit link only to items actually found where the story says.
- Travel photos are never used as an item's product photo.
- City placeholders in the hero and About copy ([cities]) must be places the owner has really sourced pieces.

**Affiliation**
- Don't name Goodwill or any specific thrift or consignment store. Say "consignment and thrift shops."
- Brand names appear only as plain text describing the item. No logos, brand fonts, "official" or "authorized."
- Footer on every page: "Not affiliated with any brand shown."
- Don't use place names like "Palm Beach," "Palo Alto" or "Stanford" in branding. The mood borrows from them; the words would suggest a connection we don't have.
- The owner's design background: state it truthfully. Don't name past employers or clients without permission.

**Sustainability ("giving back") claims**
- No numbers we can't prove ("saves 700 gallons of water," "cuts CO2 by 80%").
- Avoid vague green labels as product claims: "eco-friendly," "carbon neutral," "zero waste." The US FTC watches environmental claims (its "Green Guides") **(verify current version with an attorney)**.
- Safe, true statements: "Every piece here is pre-owned." "Buying pre-owned means nothing new had to be made for you." "Keeping well-made things in circulation."
- If "giving back" ever means donating money or items to a charity, say exactly what and how much, and check the rules for charity claims first **(verify)**. Otherwise, keep "giving back" about circulation, not charity.

**Authenticity (designer items)**
- Never write "authentic," "guaranteed authentic" or "100% real" on our own site. A designer's eye is not an authentication service.
- Use: "Every piece is inspected by us. Buying on Poshmark includes Poshmark's buyer protection, and Poshmark authenticates eligible higher-priced items." **(verify Poshmark's current authentication threshold and wording)**
- Items marked `needs_review` by the pipeline (including possible fakes) **never** appear on the site.
- If you add your own checkout, designer items need a clear return policy for authenticity disputes, and possibly a third-party authentication service for high-value pieces **(verify options and cost)**.

**Prices and shipping**
- Never promise delivery dates. Use the pipeline's softened holiday wording.
- No "retail was $X" comparisons. Only show our own price drops.

**Private data**
- `listing.json` contains **cost, floor, estimated profit and market price**. These must **never** be published.

---

## 7. Build checklist for the frontend-developer

**Data**
- [ ] Build step reads `output/<SKU>/listing.json` and writes a public `items.json` with a **whitelist** of fields only: SKU, title, brand, category, size, color, material, condition, flaws, description, season, price, status, photos. **Never** copy `pricing.floor`, `cost`, `est_profit`, `market_price`, `review_reasons` or `source_folder`.
- [ ] Show only items with status `ready` or `listed_on_ebay`. Hide `needs_review`, `ebay_failed` and any `hold_*` status.
- [ ] A small **owner-edited file per item** (e.g. `output/<SKU>/site.json`, or columns in `inventory.csv`; ask the software-architect) for fields the pipeline doesn't create:
  - `links`: Poshmark, eBay, Mercari, Facebook URLs. No Poshmark URL means "Coming soon" instead of a Buy button.
  - `found_in` (optional, blank by default, **owner-entered only**)
  - `curator_note` (optional, one line, owner-written)
  - `edit` (optional, e.g. `2026-12` to place it in The Edit)
  - `sold` flag
- [ ] **Sold sync** is the biggest open question: the pipeline doesn't know when something sells. Phase 1: the owner sets `sold`, or use a sold export from the crosslister. Show sold items for 14 days, then hide them.
- [ ] Price shown = the pipeline's Poshmark price, with markdowns from `markdowns.csv`.
- [ ] Photos from `PHOTO_PUBLIC_BASE_URL`, resized (400 px cards, 1200 px item page), WebP, lazy-loaded. Alt text = item title.

**Build**
- [ ] Mobile-first, works at 360 px wide.
- [ ] Design tokens (colors, fonts, spacing) from section 2 in one file.
- [ ] Pages: Home, The Collection, The Edit, Item, Our Story, From Our Travels (can launch empty and hidden), How buying works, FAQ, Privacy, 404.
- [ ] Journal: simple Markdown posts the owner can write, each able to embed item cards by SKU.
- [ ] Filters and sort from section 3, with filter state in the URL.
- [ ] Buy links open in a new tab and are labeled clearly.
- [ ] Email sign-up through a hosted tool with double opt-in. Privacy policy before launch.
- [ ] Product structured data for search engines, with availability set to sold or in stock.
- [ ] Privacy-friendly analytics (page views, Buy-button clicks per item).

**Quality**
- [ ] Re-check contrast with a tool. Keyboard and screen-reader test. 48 px tap targets.
- [ ] Page loads in under 2.5 seconds on a mid-range phone (Bodoni and Inter: load only the listed weights).
- [ ] Copy review against section 6 before launch, especially provenance.

**Owner decisions and inputs needed**
- [ ] Final name, after the trademark and domain check.
- [ ] About page facts: years in design, type of design, cities, one true career detail.
- [ ] 3 to 6 of your own travel or studio photos for the hero, About and journal.
- [ ] Who updates links, sold status, "Found in" and curator's notes, and how often. Curator's notes take time; write them only for The Edit and standout pieces, so the volume model isn't slowed down.
- [ ] Hosting budget. A static site is very cheap; Shopify has a monthly fee.
- [ ] Whether to keep the journal going (monthly at least, or hide it).

---

## Needs checking (summary)

1. Trademark and domain for the chosen name (attorney). Includes the House of Worth question if you keep Worth & Found.
2. Poshmark's rules on off-platform links and logo use.
3. Poshmark's authentication threshold and wording.
4. Shopify pricing, and whether Vendoo or List Perfectly can auto-delist a Shopify store.
5. Sales tax duties for your own checkout (CPA).
6. FTC Green Guides wording for "giving back" and sustainability copy (attorney).
7. Any confidentiality limits on naming past design employers or clients.

## Sources (name checks, Dec 4, 2026)
- [House of Worth (Wikipedia)](https://en.wikipedia.org/wiki/House_of_Worth)
- [House of Worth Limited trademarks (Justia)](https://trademarks.justia.com/owners/house-of-worth-limited-2121405)
- [Australian trademark record for House of Worth Limited (IP Australia)](https://search.ipaustralia.gov.au/trademarks/search/view/102178)
- [Trouvé, vintage furniture (Annie Sloan stockist page)](https://www.anniesloan.com/stockists/trouve)
- [Trouve dealer (1stdibs)](https://www.1stdibs.com/dealers/trouve)
- [Trouvaille, Seattle (Seattle Met)](https://www.seattlemet.com/style-and-shopping/articles/making-the-most-of-seattles-vintage-shops-august-2012)
- [Trouvaille, Toronto (NUVO)](https://nuvomagazine.com/style/trouvaille-toronto)
- [Trouvaille (eBay seller)](https://www.ebay.com/usr/trouvailleshop)
- [Well Traveled Clothiers (eBay)](https://www.ebay.com/str/welltraveledclothiers/Computers-Tablets-Networking/_i.html)
- [Twice Found Resale Boutique, Lancaster PA (Visit Lancaster City)](https://visitlancastercity.com/business-directory/category/clothing-accessories/twice-found)
