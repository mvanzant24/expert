# 2. Making Beach Day installable (PWA)

## What the browser needs
From MDN, *Making PWAs installable*: the web app manifest **must** include:
- `name` or `short_name`
- `icons`, including 192px and 512px PNGs
- `start_url`
- `display` and/or `display_override`: use `"standalone"`
- `prefer_related_applications`: leave it out or set it to `false`

You also need:
- **HTTPS.** Netlify provides it by default.
- **A linked manifest:** `<link rel="manifest" href="/manifest.webmanifest">`
- **A service worker with a `fetch` handler.** Chromium needs it to show the install prompt, and it also gives you offline support.

Suggested `site/manifest.webmanifest`:
```json
{
  "name": "Beach Day — South Florida",
  "short_name": "Beach Day",
  "id": "/",
  "start_url": "/?source=pwa",
  "scope": "/",
  "display": "standalone",
  "background_color": "#FFF8EE",
  "theme_color": "#0E7C86",
  "icons": [
    { "src": "/icons/icon-192.png", "sizes": "192x192", "type": "image/png" },
    { "src": "/icons/icon-512.png", "sizes": "512x512", "type": "image/png" },
    { "src": "/icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable" }
  ]
}
```
For iPhone, also add `<link rel="apple-touch-icon" href="/icons/apple-touch-icon.png">` (180×180) and `<meta name="theme-color">`.

## Android vs iPhone
| | Android (Chrome) | iPhone/iPad (Safari, iOS 16.4+) |
|---|---|---|
| Install | Install prompt, or your own **Install** button via `beforeinstallprompt` | **Manual only:** Share → **Add to Home Screen**. There is no `beforeinstallprompt`. Since iOS 16.4, other browsers can also offer Add to Home Screen. |
| What the app should do | Show an Install button when the event fires | Detect iOS Safari when not already installed (`navigator.standalone !== true`) and show a short "Share → Add to Home Screen" hint; let people dismiss it |
| Push notifications | Yes | Only once the app is on the Home Screen and the user taps a button to allow it (WebKit, iOS 16.4) |
| Storage | Normal | Home Screen apps keep data better than Safari tabs, but iOS can still clear cached data from apps that go unused. Treat the cache as disposable. |
| In-app browsers (Instagram, chat apps) | Often can't install | Usually can't install. Tell users to open the link in Safari. |

## Offline service worker (plain JS, no build step)
- **Precache the app shell:** `index.html`, CSS, JS, `beaches.json`, `scoring.json`, icons. Give the cache a version number in its name and delete old caches in `activate`.
- **Open-Meteo responses: stale-while-revalidate.** Show the cached copy right away, refresh in the background, and display "Updated 10:42 AM".
- **Never cache `/api/*`.** That's the Agent Console. Network only.
- **Updates:** when a new service worker is waiting, show a "New version — Reload" banner. Don't force `skipWaiting` silently in the middle of a session.

## When you'd need a native wrapper (Capacitor)
A PWA covers v1: forecasts, offline, home-screen icon, and (optionally) push. Consider **Capacitor** (which wraps the same web code in a native shell) only if you need:
- **A listing in the App Store or Google Play** for discovery or credibility. Apple reviews thin web wrappers under its "minimum functionality" guideline, so the app must offer real value. **(verify the current App Review Guidelines)**
- **Features iOS doesn't give web apps:** background location (for "nearest beach as you drive"), scheduled local notifications without a server, widgets, deeper OS integration.
- **Dependable push** for users who will never add the app to their Home Screen.

Cost of going native: Apple ($99/yr) and Google developer accounts, store reviews, and two release pipelines. **Recommendation: stay a PWA for v1** and revisit after real usage.

## Sources
- MDN, Making PWAs installable: https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable
- MDN, Web app manifest: https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest
- WebKit, Web Push for Web Apps on iOS and iPadOS (16.4): https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/
- iOS PWA limits overview (secondary source): https://www.mobiloud.com/blog/progressive-web-apps-ios/
