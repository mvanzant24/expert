# Christmas 2026: Fast Poshmark Listing Workflow Interview

_Written Dec 5, 2026 by Julian (Product Lead). Based on `Docs/specs/december-2026-selling-priorities.md` and `Docs/listing-automation.md`._

**Legend:** ⚠️ = not verified yet. Check before relying on it.

---

## Purpose

The "arrives by Christmas" window closes around **Dec 17** (USPS Ground Advantage cutoff, lower 48). Small gifts, accessories and NWT items should be live **by Dec 12**, Christmas decor **by Dec 8 or skip** (see the December spec, sections 2 and 3).

The proposed flow is:

```
Phone photo -> Photoroom (clean background) -> AI description + price -> list on Poshmark
```

Before anything is built or set up, we need to know what problem we are actually solving: how many items, how much time, and which step slows the owner down most. This interview answers that in as few questions as possible.

**How to use it:** ask Round 1 tonight (about 5 minutes). Rounds 2 and 3 can wait until the first batch is listed.

**Privacy note:** this repo is public. In the Answers section, write ranges or "yes/no", not exact item costs, store names, addresses or buyer details. Keep real costs in your private bookkeeping, not here.

---

## Round 1: Ask tonight (4 questions)

**Q1. How many items are waiting to be listed, and what kinds?**
- Why it matters: tells us whether tonight is a 10-item job or a 100-item job, and which items to do first (December priorities: coats, boots, small gifts, NWT).
- Example answers: under 20 / 20-50 / 50-100 / over 100. Mostly coats and boots / mostly accessories / mostly sweaters / mixed / some Christmas decor.

**Q2. How much time do you have tonight to photograph and list?**
- Why it matters: sets a realistic target for tonight and tells us whether to start with photos only or full listings.
- Example answers: under 1 hour / 1-2 hours / 2-4 hours / just photos tonight, listing tomorrow.

**Q3. Which Photoroom plan do you have, and have you used batch editing?**
- Why it matters: editing one photo at a time is slow. Batch editing (many photos at once) may need the paid plan. ⚠️ Check current Photoroom plan features in the app.
- Example answers: free / Pro / not installed yet. Used batch: yes / no / didn't know it existed.

**Q4. Where do you want the AI description and price to show up?**
- Why it matters: decides the whole setup. Phone means copy-paste straight into the Poshmark app. Computer means the existing pipeline (`copy-paste.txt` per item).
- Example answers: on my phone, ready to copy-paste / on the computer / a simple list I can print / don't mind, whatever is fastest.

---

## Round 2: After the first batch (4 questions)

**Q5. Where and how do you take photos?**
- Why it matters: good light and a fixed spot make Photoroom and the AI more accurate, and cut retakes.
- Example answers: phone model ___; daylight by a window / a lamp or ring light / no set spot; hanger / flat lay / mannequin.

**Q6. How much do you want to check before an item goes live?**
- Why it matters: full review is safest but slowest. The pipeline already holds possible fakes and unclear tags as `needs_review`.
- Example answers: check every listing / check only price / check only flagged items / spot-check 1 in 10.

**Q7. Do you know what you paid for each item, and is the $3 minimum profit still right?**
- Why it matters: the AI price must never go below your floor. Without the cost, we can't check it.
- Example answers: I track every cost / I know roughly per bag or lot / I don't track it. Floor: $3 is fine / raise it to ___ for December.

**Q8. Do you want a crosslister such as Vendoo now, or Poshmark only for December?**
- Why it matters: a crosslister adds eBay, Mercari and others and delists automatically when something sells, but costs about $30-60 a month ⚠️ and takes setup time during the busiest weeks.
- Example answers: yes, start now / after Christmas / Poshmark only for now / not sure, explain it.

---

## Round 3: Later (2 questions)

**Q9. What shipping supplies do you have, and which days can you drop off packages?**
- Why it matters: December means shipping within 1 business day, and the last Ground Advantage drop is Dec 17. Heavy coats and boots need weighing (Poshmark charges overweight upgrades to the seller).
- Example answers: plenty of mailers and boxes / running low; drop off daily / every other day / weekends only; I have a scale / no scale.

**Q10. Which part of the work do you hate doing most?**
- Why it matters: that is where automation saves the most time and keeps you going through December.
- Example answers: editing photos / writing descriptions / pricing / typing listings into the app / sharing and offers / packing and shipping / bookkeeping.

---

## Answers

_Fill in after each round. Ranges and yes/no only (public repo)._

| # | Answer | Date |
|---|---|---|
| Q1 | | |
| Q2 | | |
| Q3 | | |
| Q4 | | |
| Q5 | | |
| Q6 | | |
| Q7 | | |
| Q8 | | |
| Q9 | | |
| Q10 | | |

**Decision after Round 1:** _(to fill: tonight's target number of items and the chosen setup)_

---

## Out of scope

- Bots or auto-posting, sharing or offers on Poshmark. This breaks Poshmark's rules and risks the account (December spec, section 6).
- Building new software before Round 1 answers are in.
