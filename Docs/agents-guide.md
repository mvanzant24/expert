# Your AI Team — How to Use the Agents

These agents live in `.claude/agents/`. Claude Code loads them automatically whenever you work in this repo. Claude picks the right one, or you can name it: _"Use the data-analyst agent to analyze my Poshmark sales CSV."_

| Agent | Role | Can edit code? |
|---|---|---|
| `reseller-domain-expert` | Platform know-how, fees, pricing, sourcing | Docs only |
| `product-manager` | Specs, priorities, workflow mapping | Docs only |
| `software-architect` | Tech choices, system design, security, code review | Yes |
| `backend-developer` | Database, inventory, integrations, auto-delist | Yes |
| `frontend-developer` | App screens (mobile-first) | Yes |
| `ux-designer` | Flows, screen designs, copy | Docs only |
| `qa-tester` | Tests, bug hunting, security checks | Yes |
| `legal-compliance-advisor` | Terms of service, privacy, contracts (not a lawyer) | Docs only |
| `tax-finance-advisor` | Bookkeeping, taxes, budgets (not a CPA) | Docs + scripts |
| `data-analyst` | Sales and profit analysis, recommendations | Docs + scripts |
| `listing-automation-operator` | Runs the photo-to-listing pipeline, handles review and eBay errors | Yes |
| `orchestrator` | Céleste: routes any question to the right experts and returns one combined answer | No (delegates) |
| `agent-builder` | Ada (meta agent): creates new agents and skills and improves existing ones | Yes |

## Suggested first tasks
1. **reseller-domain-expert:** "Build a current fee and rules comparison for every platform I plan to use."
2. **product-manager:** "Interview me about my workflow, then write it up in Docs."
3. **legal-compliance-advisor:** "Check each marketplace's terms on crosslisting tools and automation."
4. **data-analyst:** "Here is my Poshmark sales export. What sells best and what's stale?"
5. **software-architect:** Only after steps 1–3: "Propose the simplest build plan for what's missing."

## Limits
- The legal and tax agents do research, not professional advice. Have a real attorney and CPA confirm anything important.
- Agents can't log into your marketplace accounts unless you set that up. Give them exports (CSV files) instead.
