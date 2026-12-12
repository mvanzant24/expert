# 3. Architecture: static Netlify site + Functions

## Layout (same pattern as the Second Atelier static site)
```
beach-day/                 ← Netlify "Base directory"
  netlify.toml             ← publish = "site", no build command, security headers
  package.json             ← only for the functions' dependencies (@anthropic-ai/sdk, @netlify/blobs)
  site/                    ← served as-is (no bundler)
    index.html  app.js  styles.css  sw.js  manifest.webmanifest
    beaches.json  scoring.json  icons/
    console/index.html  console/console.js   ← Agent Console (password-gated)
    agents.json            ← generated list of agents (name, model, personality); NO prompts
  netlify/functions/       ← server-side only
    agents.mjs  chat.mjs  propose.mjs  approve.mjs  job-background.mjs  job-status.mjs
  netlify/lib/             ← shared: auth, allow-list, GitHub client, agent loader
  tests/                   ← unit tests for scoring + functions (node --test)
  .claude/agents/*.md      ← the agent team the Console lists (source of truth)
```

`netlify.toml` (based on the existing template):
```toml
[build]
  publish = "site"
  command = ""            # no build step; Netlify still installs package.json deps for functions
[functions]
  directory = "netlify/functions"
  node_bundler = "esbuild"
  included_files = [".claude/agents/*.md"]   # so functions can read the agent files (verify option)
[[headers]]
  for = "/*"
  [headers.values]
    X-Content-Type-Options = "nosniff"
    X-Frame-Options = "DENY"
    Referrer-Policy = "strict-origin-when-cross-origin"
    Permissions-Policy = "camera=(), microphone=(), geolocation=(self)"   # self only if "nearest beach" ships
    Content-Security-Policy = "default-src 'self'; connect-src 'self' https://api.open-meteo.com https://marine-api.open-meteo.com; img-src 'self' data:; style-src 'self'; script-src 'self'; frame-ancestors 'none'"
[[headers]]
  for = "/sw.js"
  [headers.values]
    Cache-Control = "no-cache"
```

## How data flows
1. **Forecast:** the browser calls Open-Meteo directly (no key) and scores the result in `app.js`. **(verify that Open-Meteo allows cross-origin requests; it is widely used from browsers)** If it ever doesn't, add a small `forecast.mjs` proxy function using Netlify's cache headers.
2. **Agent Console:** the browser calls `/api/*` functions only. The functions talk to Claude and GitHub, and the keys never leave them.

## Netlify facts that shape the design (official docs)
| Limit | Value | Design consequence |
|---|---|---|
| Synchronous function | **60 s, not configurable** | Chat must **stream**. Long work must not run in a normal request. |
| Streamed response payload | **20 MB** | Plenty for chat |
| Background function | **15 min**, returns 202 right away; request/response payload **256 KB** | Long agent jobs (e.g. "write the change set") run here. Their results are written to **Netlify Blobs**. |
| Rate limiting | `config.rateLimit = { windowLimit, windowSize (≤180 s), aggregateBy: ["ip","domain"] }` **in the function file** (not `netlify.toml`); needs a `path` | Put a limit on every `/api/*` function |

- **Functions v2 style:** `export default async (req, context) => new Response(...)` with `export const config = { path: "/api/chat", rateLimit: {...} }`.
- **Background functions:** the file name ends in `-background` (e.g. `job-background.mjs`). The caller gets `202` and polls `/api/job-status?id=…`, which reads from Blobs.
- **Netlify Blobs:** `import { getStore } from "@netlify/blobs"` gives a key-value store per site, with no setup. Use it for job status and results, pending proposals, and rate/lockout counters. **(verify API details on the Blobs page)**
- **Environment variables:** set them in the Netlify UI (Site configuration → Environment variables) and scope them to **Functions** only. Never put them in `netlify.toml` or in client code. Needed: `ANTHROPIC_API_KEY`, `GITHUB_TOKEN`, `GITHUB_REPO` (`owner/name`), `GITHUB_BRANCH` (`main`), `CONSOLE_PASSWORD_HASH`, `SESSION_SECRET`.
- **Redeploy:** a commit to the linked branch triggers a Netlify build and deploy automatically. A Build Hook URL is an optional manual trigger; keep it secret.

## Claude API facts (from the official Claude API reference)
- **Model `claude-opus-5-5`** ($4 / $20 per million tokens, 1M-token context). Use each agent's own `model:` line where set (`sonnet` → `claude-sonnet-5-5`, `haiku` → `claude-haiku-5-5`).
- **Messages API** (`POST /v1/messages`) through the official SDK `@anthropic-ai/sdk`. Use **streaming** (`client.messages.stream(...)` → `finalMessage()`) for chat so a reply never hits the 60 s limit.
- **Thinking and effort:** use `thinking: {type: "adaptive"}`. Thinking can't be turned off on Opus 5.5; set `output_config: {effort: "medium"}` for chat and `"high"` for code proposals.
- **Prefill is not allowed** on current models. For structured proposals, use structured outputs (`output_config.format` with a JSON schema) or a strict tool.
- **Forced `tool_choice` (`any` / `tool`) returns a 400 on Opus 5.5.** Use `auto`, `strict: true`, and a clear instruction.
- **Refusals:** check `stop_reason === "refusal"`. Opt in to server-side fallbacks with the `betas: ["server-side-fallback-2026-07-01"]` header and `fallbacks: "default"`.
- **Prompt caching:** put the stable agent prompt plus project context first, with `cache_control`, to cut cost on repeated chats.

## Sources
- Netlify Functions configuration (limits table): https://docs.netlify.com/build/functions/configuration/
- Netlify Background Functions: https://docs.netlify.com/build/functions/background-functions/
- Netlify rate limiting: https://docs.netlify.com/manage/security/secure-access-to-sites/rate-limiting/
- Netlify Functions API (`config.rateLimit`): https://docs.netlify.com/build/functions/api/
- Netlify Blobs: https://docs.netlify.com/build/data-and-storage/netlify-blobs/
- Claude API docs: https://platform.claude.com/docs (Messages, models, streaming, tool use)
