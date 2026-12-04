# How to talk to your experts

## Ask one expert (Claude Code)
Type `@`, pick the agent, then your question:

```
@agent-reseller-domain-expert Is a $12 J.Crew wool coat worth listing on Poshmark, or should it go to eBay?
```
```
@agent-tax-finance-advisor What do I need to save this month for my 1099-K?
```

## Ask the whole team
Start with the orchestrator (Céleste). She picks the experts and returns one answer:

```
@agent-orchestrator What should I list first this December, and at what prices? Bring in the right experts.
```

In the web app, choose **Ask the whole team** in the sidebar, or click any expert to talk to just them.

## Four ready-made team prompts

1. **Holiday push**
   ```
   @agent-orchestrator Using Margot (resale), Anouk (data) and Henry (finance), plan my next two weeks of December listings: what to list, prices 10% under Poshmark, markdowns, and the profit I should expect.
   ```
2. **Triple profit without raising prices**
   ```
   @agent-orchestrator Have Julian (product), Margot (resale) and Anouk (data) find the three biggest ways to triple monthly profit while keeping prices fair. Rank by effort vs payoff.
   ```
3. **Safe automation check**
   ```
   @agent-orchestrator Ask Beatrice (legal), Theo (architecture) and Oskar (QA) whether my crosslisting setup breaks any platform rules or could oversell an item. List fixes in order.
   ```
4. **Brand and website**
   ```
   @agent-orchestrator With Sloane (design), Imogen (frontend) and Margot (resale), review the studio website and tell me the five changes that would most attract buyers who value quality and reuse.
   ```

## Make a new expert or skill
```
@agent-agent-builder Create a "photo stylist" agent that critiques my item photos before listing.
```

## Tips
- Give real numbers (what you paid, condition, size). Answers get much better.
- Add documents to `knowledge/<agent-name>/` and the agent will use them next time.
- If an answer is off, say what you expected and ask `@agent-agent-builder` to fix that agent.
