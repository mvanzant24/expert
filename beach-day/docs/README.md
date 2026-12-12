# Beach Day — research docs

Context for the expert-agent team that will build **Beach Day**. You pick a South Florida beach, and the app tells you whether today and the next few days are good beach days. It is a mobile-friendly, installable web app (PWA) on Netlify, using the free Open-Meteo forecast and marine APIs (no API key). The app also has an **Agent Console**: you can chat with the project's agents, and their code changes are committed only after a person clicks **Approve**.

Researched 2026-12-12. Each file lists its sources. Items marked **(verify)** could not be checked against the official page from this research session and must be confirmed before you build on them.

| # | Topic | File |
|---|---|---|
| 1 | Use case and how to score a "beach day" | [01-use-case-and-scoring.md](01-use-case-and-scoring.md) |
| 2 | PWA installability on iPhone and Android, and when you'd need Capacitor | [02-pwa-installability.md](02-pwa-installability.md) |
| 3 | Architecture: static Netlify site plus Functions | [03-architecture.md](03-architecture.md) |
| 4 | Agent Console: chat, propose, approve, commit, redeploy, plus its security | [04-agent-console-and-security.md](04-agent-console-and-security.md) |
| 5 | Testing and accessibility | [05-testing-and-accessibility.md](05-testing-and-accessibility.md) |

## Decisions in one place
- **Structure follows the existing Second Atelier static site:** a `site/` folder served as-is, a `netlify.toml` with `publish = "site"` and no build step, and the same security headers. Functions live in `netlify/functions/`. This project sits under `beach-day/` in this repo, so set **Base directory = `beach-day`** in Netlify.
- **The browser calls Open-Meteo directly.** No key is needed, and the service worker caches responses for offline use. Only the Agent Console uses Functions.
- **Claude is called only from a Netlify Function.** `ANTHROPIC_API_KEY` and `GITHUB_TOKEN` live in Netlify environment variables and are never sent to the browser.
- **Nothing is committed without a person clicking Approve.** Commits use a fine-grained token limited to this one repo (Contents: read/write) and an allow-list of paths agents may change. Netlify redeploys automatically on each push.
- **Use a PWA, not a native app, for v1.** Add Capacitor only if the App Store or Play Store, or native-only features, become a requirement.

## Sources the research could not open
- The official pages on `open-meteo.com` couldn't be read directly. Marine API details come from a search excerpt of the official page. Forecast API variable names come from prior knowledge and are marked **(verify)**.
- The page the owner pointed to, `https://mcp-api.netlify.app/`, couldn't be opened, so nothing here comes from it.
