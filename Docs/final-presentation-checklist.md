# Final Presentation — Master Checklist

Due **Monday, Dec 14, 11:59 pm** · 60 pts · Status as of Sat, Dec 12.
Legend: ✅ done · ⚠️ partial / at risk · ❌ not started · ❓ unknown (owner to confirm)

## 1. Live app link — 15 pts (demo) + 5 pts (submission)
| # | Requirement | Status | Notes |
|---|---|---|---|
| 1.1 | Working app | ✅ | `resale-ops-orchestrator`: 15/15 tests pass |
| 1.2 | Public link that opens for **anyone** | ❌ | App is localhost-only Docker. **Biggest gap.** Netlify can't host it (needs a server + Postgres) |
| 1.3 | Link works without your login | ❌ | Needs a demo mode or shared demo password stated in the submission |
| 1.4 | Seeded demo data (items, sales) so it isn't empty | ❌ | No seed script yet |
| 1.5 | No real buyer data or private cost/floor numbers in the public demo | ⚠️ | Use made-up demo data only |

## 2. Agent team (must be shown in demo and explained in paper)
| # | Requirement | Status | Notes |
|---|---|---|---|
| 2.1 | Agent team exists | ✅ | 13 agents in `expert/.claude/agents/` (Céleste orchestrator + 12) |
| 2.2 | Team visibly linked to the latest app | ❌ | New repo has no `.claude/` and no mention of the team |
| 2.3 | Evidence of what the agents built/decided | ⚠️ | Git history, `Docs/`, Christmas plans exist; need 2–3 concrete examples |
| 2.4 | Agent knowledge folders | ⚠️ | `knowledge/*` hold only READMEs |

## 3. Presentation — 15 pts (pitch) + 10 pts (time/delivery)
| # | Pitch beat | Status |
|---|---|---|
| 3.1 | The pain | ❓ |
| 3.2 | A real person (the one-person reseller) | ❓ |
| 3.3 | The after picture | ❓ |
| 3.4 | Live demo: what it does, the agent team, one real use | ❌ (blocked by 1.2) |
| 3.5 | Story with data | ⚠️ No real sales data in repo; use your own numbers or clearly labeled demo data |
| 3.6 | How it makes money | ❓ (Henry/tax-finance agent has SaaS pricing role) |
| 3.7 | Why you win | ❓ |
| 3.8 | Clear ask | ❓ |
| 3.9 | Deck file | ❓ |
| 3.10 | Rehearsed ≤ 7:00 (groups: everyone speaks) | ❌ |
| 3.11 | Backup video recording (in case live demo fails or you can't attend) | ❌ |

## 4. 2-page paper — 15 pts
| # | Must answer | Status |
|---|---|---|
| 4.1 | What problem it solves | ❓ |
| 4.2 | Who it's for | ❓ |
| 4.3 | What the agent team did | ❓ |
| 4.4 | What the app does | ❓ |
| 4.5 | ~2 pages, file ready to upload | ❓ |

## 5. Submission — 5 pts
| # | Item | Status |
|---|---|---|
| 5.1 | Paper uploaded | ❌ |
| 5.2 | Deck or video uploaded | ❌ |
| 5.3 | Live app link (tested in a private/incognito window) | ❌ |
| 5.4 | Group members named in the comment (if a group) | ❓ |
| 5.5 | Each member submits individually | ❓ |

## Critical path (in order)
1. Deploy the app publicly with demo data (container host + Postgres, e.g. Render/Railway/Fly — verify free tier). **Today.**
2. Link the agent team to the app (add `.claude/agents` or a "Built by" page; note it in the README).
3. Draft paper and deck from the same outline (one source, two outputs).
4. Rehearse to 7:00; record a backup video.
5. Submit all three; test the link logged out.

## Defer until after Dec 14
Alembic migrations, pricing/fee-model port, photo → draft listing, eBay connector.
