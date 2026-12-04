# Team & Roles — Building a Custom Reselling App

_Companion to `reselling-automation-plan.md`. December 2026._

## Read this first

- **Build vs. buy:** Tools like Vendoo already crosslist for about $10–$100 a month. A custom app costs far more and takes months. Build only if you want to **sell the app to other resellers** (a software business) or need something no tool offers.
- **Platform rules decide what you can build.** eBay and Etsy have official developer APIs. Poshmark, Mercari, Depop, Vinted and Facebook Marketplace have **no public listing API**. Automating them breaks their rules and can get accounts banned.
- **"Customer database" warning:** Buyers on Poshmark, eBay and the other sites are the **platform's** customers. Most of these sites ban using buyer data for marketing off their site. You can only market freely to customers you get yourself: your own website, local sales, an email list people sign up for.

---

## Core roles (needed to build it)

| # | Role | What they do | Hire type |
|---|---|---|---|
| 1 | **Founder / Product Owner (you)** | Vision, priorities, final decisions | You |
| 2 | **Reselling Domain Expert** | A high-volume reseller who knows each platform's workflow, fees and pain points. Checks every feature against real use. | Paid advisor, a few hours/month |
| 3 | **Product Manager** | Turns your ideas into specs, keeps the build on track and in budget | Contract or fractional |
| 4 | **UX/UI Designer** | Designs screens. Resellers work on phones, so design mobile-first. | Contract |
| 5 | **Technical Lead / Software Architect** | Picks the technology, designs the system and integrations, reviews code. **Most important hire.** | Fractional CTO or contract |
| 6 | **Backend Developer** | Database, inventory logic, marketplace integrations | Contract or full-time |
| 7 | **Frontend / Mobile Developer** | Web and phone app | Contract or full-time |
| 8 | **Integrations Specialist** | eBay and Etsy APIs, shipping APIs (e.g., Shippo/EasyPost), accounting (QuickBooks), Stripe | Often the backend dev |
| 9 | **QA / Tester** | Catches bugs before users do, especially overselling bugs | Contract, part-time |
| 10 | **DevOps / Cloud Engineer** | Hosting, backups, security, uptime | Fractional, or the tech lead |

## Legal & compliance

| Role | Why |
|---|---|
| **Business attorney** | LLC setup, contracts with developers (**you must own the code**: IP assignment clause), Terms of Service and Privacy Policy |
| **Tech/platform compliance review** | Check each marketplace's API terms and user agreement before building integrations. Avoids bans. |
| **Privacy specialist** | Customer data rules (CCPA and other state privacy laws). Needed if you store customer emails and addresses. |
| **CPA (reseller + SaaS experience)** | Sales tax, 1099-Ks, and SaaS revenue if you sell the app |
| **Trademark filing** | Protect the app or business name (attorney or filing service) |

## Business & analytics

| Role | Why |
|---|---|
| **Data Analyst** | Sell-through rate by platform, profit per item, time-to-sale, pricing trends. Tells you what to source and where to list it. |
| **Business Analyst** | Maps your current workflow step by step, finds where automation saves the most time, writes requirements |
| **Financial advisor / bookkeeper** | Budget, runway, unit economics |
| **Marketing / Growth lead** | Only if you sell the app to others or build your own customer base |
| **Customer Support** | Only if other resellers use the app |
| **Security consultant** | One-time review before launch. You'll be storing marketplace logins and customer data. |

---

## Information you need before hiring anyone

1. **Your workflow written down:** every step from buying an item to shipping it, with the time each step takes.
2. **Volume:** items per week now, and your target.
3. **Platform rules:** each site's terms and API access (eBay Developer Program, Etsy API).
4. **Must-have features vs. nice-to-have.** Start with: inventory with SKU and bin location, crosslisting, auto-delist, profit tracking.
5. **Who it's for:** just you, or a product to sell to other resellers? This changes the cost, team and legal needs.
6. **Budget and timeline.**
7. **Customer data plan:** what you collect, where you store it, and buyer consent.

---

## Recommended lean path (cheaper, lower risk)

1. **Now:** You + a CPA + an attorney (1–2 hours) + a reseller domain advisor.
2. **Validate:** Run the business on Vendoo + My Reseller Genie for 3–6 months and write down what's missing.
3. **Then build:** Hire a fractional CTO and one full-stack developer to build **only the missing pieces**, plugged into tools you already use.
4. **Scale the team** only if the app becomes a product others pay for.
