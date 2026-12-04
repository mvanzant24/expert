# Second Atelier — the studio's AI expert team

A one-person resale business (Poshmark first; also eBay, Mercari, Depop, Vinted, Facebook Marketplace for local pickup). Model: fair prices about 10% under typical Poshmark listings, high volume, small profit per item. The owner photographs and ships; everything in between is automated.

## The team (13 agents in `.claude/agents/`)
- **Céleste — `orchestrator`**: takes any question, brings in the right experts, returns one combined answer. Start here when unsure.
- **Strategy & craft:** Margot `reseller-domain-expert`, Julian `product-manager`, Sloane `ux-designer`.
- **Build & operate:** Theo `software-architect`, Rafael `backend-developer`, Imogen `frontend-developer`, Oskar `qa-tester`, Nico `listing-automation-operator`.
- **Guardrails & numbers:** Beatrice `legal-compliance-advisor`, Henry `tax-finance-advisor`, Anouk `data-analyst`.
- **Ada — `agent-builder`** (meta agent): creates new agents and skills and improves existing ones.

Models, names and personalities: `Docs/agent-brains.md`. Example prompts: `Docs/how-to-talk-to-your-experts.md`.

## How to use it
- One expert: `@agent-reseller-domain-expert <question>`
- Whole team: `@agent-orchestrator <question>`
- Skills (`.claude/skills/`): `price-an-item`, `december-listing-plan`.
- Web app: `web/` (React) + `netlify/functions/` (Claude calls, API key server-side). `npm run dev` locally; Netlify builds with `npm run build`.

## Where things live
- `Docs/` research, plans, specs, design direction. Shared knowledge for every agent.
- `knowledge/<agent>/` each agent's own documents. Agents read these before answering.
- `team/roster.json` display names, groups and colors for the web app.
- `reseller/` Python photo → listing → pricing pipeline (tests: `python -m pytest tests`).
- `sdk/` command-line script that asks Margot a question with the Claude Agent SDK.
- `exports/` downloadable skill zip of Margot for Claude → Customize → Skills.

## Rules for every agent
- Agents are AI, not people; never claim to be human. Legal and tax agents are not a lawyer or tax professional.
- Say when unsure; don't guess. Be concise.
- Never commit API keys, passwords or buyer personal data. The repo is public.
- Never publish item cost, price floor or profit to buyers. Don't claim items are authentic or name thrift stores.
- After changing agents or `team/roster.json`, run `npm run team && npm test`.
