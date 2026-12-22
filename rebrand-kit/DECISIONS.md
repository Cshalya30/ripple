# Decisions (locked unless the founders change them)

## Locked by evidence
1. **Segment on every surface: small corrugated box / carton makers on bank CC limits, Peenya first.** No textile, no "all MSMEs".
2. **The core idea is the ripple chain:** late invoice → kraft not bought → order slips → CC limit crossed on a date → two moves (chase X, hold order Y). It is the Today screen, the site's second section, and deck slide 2.
3. **Light "Ledger" theme is default.** Current dark/amber look becomes "Night". (Owner, CA, banker seats all rejected the dark login.)
4. **Anek type family** (Latin, Kannada, Devanagari, Tamil). No monospace on owner/CA/banker screens.
5. **Money:** `en-IN` grouping always, exact rupees, never "k", true minus with a word ("Short by ₹1,39,550"). Note: `kn-IN` gives Western grouping, so always format with `en-IN` and keep 0-9 digits.
6. **Five app destinations:** Today · Collect & Pay · Orders & Stock · Bank & CA · Ask Munim. Engine is reached via "See why".
7. **No developer text on owner screens:** no run IDs, seeds, schema, "simulation", "Monte Carlo", "Day 0 of 90", "AI service not configured". Provenance reads "From your Tally export 15 Dec 09:10".
8. **Honest labels:** schedule and shortfall = calculation; probability = simulation over each buyer's past delays; Munim = wording only, never produces numbers. Never "AI-powered" to owners.
9. **No dark patterns** (CCPA 2023 guidelines): no pulsing red, no false urgency, no confirm-shaming.
10. **Kannada before Tamil/Hindi** for Peenya. Every owner string signed by a native speaker. No runtime machine translation.
11. **Real photos only, with written consent.** No AI images, no stock, no fake logos or testimonials.
12. **WhatsApp morning message (8:30) is the primary product surface;** the web app is where you go when you tap "See why".

## Open (founders decide)
- **Name.** Panel split. Recommendation: "Ripple (working name)" through 5 Feb; lawyer friend runs IP India public search on classes 9, 36, 42 for Ripple and for candidates (e.g. Nadi, Plyline); decide before the first paid pilot. Ripple Labs (XRP) owns RIPPLE marks abroad; Indian position unverified.
- **Logo.** Flute mark (corrugated cross-section) spec in `reference/personas/run_C_design.md` §B.2. Build it only after the name decision, or build it name-agnostic now.
- **Price** shown on site (needs survey data from the survey thread first).
- **Hosting region** for the app (Bengaluru host vs Railway) — Parthiv.

## Added 17 Dec (kit v2)
13. **Brand direction default = A Kraft Board** (committee 133.8/155). B Tide & Tangerine and C Saffron Ledger stay one env change away (`VITE_BRAND`, `PUBLIC_BRAND`). Founders pick after seeing `/_brand` and the 3 site previews. Record the pick here.
14. **Grain is a bookend, not wallpaper.** Effects on site hero, one divider band, closing CTA, app login hero, and deck cover/divider/closing only. Never behind numbers, tables, charts or long text.
15. **SIGNATURE is never text on LIGHT** (fails AA in all three). Buttons = SIGNATURE fill + DARK text.
16. **Website first.** The site (`/site`, Astro) is built before app screens because it can't break the app.
17. **Rollback:** tag `pre-rebrand`, PRs into `rebrand/main` only, one merge commit to `main` at PROMPT 10, `VITE_BRAND=legacy`, additive migrations, `ripple-legacy` deploy. See ROLLBACK.md.
18. **Fonts:** Anek family for every direction, for script coverage (Kannada/Devanagari/Tamil) and one less decision. Research 08 lists alternatives per direction; revisit only after 5 Feb.
