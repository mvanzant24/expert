# Ask Margot from the command line (Claude Agent SDK)

`ask-margot.mjs` loads Margot (`.claude/agents/reseller-domain-expert.md`) and her knowledge folder (`knowledge/reseller-domain-expert/`), asks her your question, and prints the answer. She can read `Docs/` while answering.

Needs Node.js 18+ and an Anthropic API key from **platform.claude.com**. Each question is billed to your key.

## Mac / Linux
```bash
cd sdk
npm install
export ANTHROPIC_API_KEY="your-key"
npm run check
node ask-margot.mjs "Is a \$12 J.Crew wool coat worth listing on Poshmark, and at what price?"
```

## Windows PowerShell
```powershell
cd sdk
npm install
$env:ANTHROPIC_API_KEY = "your-key"
npm run check
node ask-margot.mjs "Is a `$12 J.Crew wool coat worth listing on Poshmark, and at what price?"
```

`npm run check` proves Margot loads without spending anything. To ask a different expert, change `AGENT` at the top of the script to any file name in `.claude/agents/`.
