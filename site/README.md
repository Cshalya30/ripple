# Ripple marketing site

A static Astro site (rebrand-kit PROMPT 03). It is separate from the app, so it cannot break it. Brand tokens, grain
tiles, the ₹ font subset and the device drawings come from `../frontend/src/brand/`: one source for the app, the site
and the deck exports.

```bash
cd site && npm ci
npm run dev                       # http://localhost:4321
npm run build                     # claims check + Kannada check + astro build → dist/
npm run audit                     # JS/effect budgets (3D board ≤250 KB, own file), hero contrast at the lightest pixel, CSP, third parties
npm run export:hero               # exports/hero-{A,B,C}-1920x1080.jpg + .avif, public/og-{A,B,C}.jpg (needs Chrome)
npm run export:board              # public/board/still-A.{avif,webp}: the 3D board's designed still (needs Chrome)
PUBLIC_BRAND=B npm run build      # direction B (or C); A is the default
```

## Settings (environment variables)

Only the founders can decide these, so none is invented. Unset values fall back to honest copy.

| Variable | Example | Used for |
|---|---|---|
| `PUBLIC_BRAND` | `A` | Direction: A Kraft Board (default), B Tide & Tangerine, C Saffron Ledger |
| `PUBLIC_WHATSAPP` | `9198XXXXXXXX` | Every "Get your morning message" button opens a WhatsApp chat to this number. The site stores no phone numbers. |
| `PUBLIC_APP_URL` | `https://app.example.in` | Demo link, Terms link, CTA fallback when no WhatsApp number is set |
| `PUBLIC_CONTACT_EMAIL` | `hello@example.in` | /about and the privacy contact |
| `PUBLIC_PRICE` | `1,499` | Monthly price in rupees. Unset: "Free during the Peenya pilot…" |
| `PUBLIC_SITE_URL` | `https://ripple.pages.dev` | Canonical and og:image URLs |

## Rules the build enforces

- **Claims:** every `<Claim id>` (and every `"claim"` in the strings) needs an entry with a `Source:` line in
  `CLAIMS.md`. Claims with `Status: planned` are listed on every build; `CLAIMS_STRICT=1` fails while any remain. Set
  it for the production deploy once the morning send and CA printouts exist.
- **Kannada:** `src/i18n/kn.json` holds every string as `TODO_NATIVE: …`. A native Kannada writer replaces them (no
  machine translation). `/kn/` and the language link appear only when none remain; `KN_REQUIRED=1` fails the build.
- **Effects:** grain only on the hero, the desktop divider band and the closing CTA. Never behind numbers or body text.
- **No fake proof:** the "From Peenya" section shows the pilot line until a unit agrees in writing to be named.

## Deploy on Cloudflare Pages (founders)

1. Cloudflare dashboard → Workers & Pages → Create → Pages → connect GitHub repo `Cshalya30/ripple`.
2. Build settings: framework preset **Astro**, root directory **`site`**, build command **`npm run build`**, output
   directory **`dist`**. Environment variable `NODE_VERSION=22`, plus the settings above.
3. Production branch: `rebrand/main` for now (switch to `main` when the rebrand ships). Every PR then gets its own
   preview URL automatically.
4. For the three-direction comparison, create two more Pages projects from the same repo with `PUBLIC_BRAND=B` and
   `PUBLIC_BRAND=C` (same settings). That gives three URLs to compare.
5. `public/_headers` sets the CSP (no inline script, no third parties), `X-Frame-Options` and `noindex` on `/about`.
