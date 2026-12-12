# 5. Testing and accessibility

## Testing
| Layer | What | How |
|---|---|---|
| Scoring | Each penalty band, the thunderstorm cap, best-3-hour window, verdict boundaries (44/45, 64/65, 79/80), missing data (marine API returns `null` near land) | `node --test` with **fixed JSON fixtures** saved from real Open-Meteo responses; no network in tests |
| Data fetch | Both APIs called with the right params and units; one failing → app shows forecast without waves and says so | Mock `fetch` |
| Service worker | App shell precached; offline load shows last forecast + "Updated …"; old caches deleted; `/api/*` never cached | Playwright with `context.setOffline(true)` |
| PWA install | Manifest valid, icons load, SW registered | Lighthouse PWA/installability checks in Chrome DevTools; manual test on a real iPhone (Add to Home Screen) and Android |
| Functions | Password gate (wrong pw → 401, lockout after 5), cookie flags, CSRF, rate-limit config present, **allow-list** (rejects `../`, `netlify.toml`, `.github/`, oversize), approve is idempotent, stale `sha` → clear error, **no secret in any response** | `node --test` with fake Claude and GitHub clients (inject clients so no network/keys needed) |
| End-to-end | Pick beach → see 5+ days; console: login → chat streams → propose → diff → approve calls GitHub once | Playwright against `netlify dev` with mocked upstreams |
| Live smoke (manual, after deploy) | One real forecast; one real chat; one approved change to `docs/` | Checklist in README |

Run `npm test` before every deploy; agents' proposals that touch code must include/update tests.

## Accessibility (WCAG 2.2 AA)
- **Don't rely on color alone:** verdict = word + icon + color ("Great ☀︎"). Contrast ≥ 4.5:1 for text, 3:1 for large text and UI parts — check the teal/sand palette.
- **Structure:** one `<h1>`; each day is a list item/`<article>` with a heading; hourly strip is a `<table>` or list with real text, not just a chart; units spelled for screen readers ("12 miles per hour").
- **Controls:** beach picker is a native `<select>` (or accessible combobox); targets ≥ 24×24 CSS px (aim 44×44); visible focus; full keyboard use.
- **Live updates:** "Updated 10:42" and verdict changes in a polite `aria-live` region; streaming chat uses `aria-live="polite"` without announcing every token (announce on completion).
- **Motion & zoom:** honor `prefers-reduced-motion`; no horizontal scroll at 320px / 400% zoom; don't disable pinch zoom.
- **Install hint & dialogs:** dismissible, focus-trapped, labelled; Approve dialog states exactly which files change.
- **Language:** plain words ("Windy, rough surf — better tomorrow 9–11am"); safety note always visible: "Check beach flags and lifeguards; this app doesn't measure rip currents."
- **Tools:** axe DevTools / `@axe-core/playwright` in e2e, Lighthouse accessibility, and a VoiceOver (iPhone) + TalkBack (Android) pass.

## Sources
- WCAG 2.2: https://www.w3.org/TR/WCAG22/ (verify specific success criteria when implementing)
- MDN PWA guides (doc 2); Netlify Dev for local testing: https://docs.netlify.com/cli/local-development/ (verify)
