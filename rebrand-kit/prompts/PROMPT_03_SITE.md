# PROMPT 03 — Marketing site first: grainy hero, calm content (Astro in `/site`). Owner: Chirantan. 20 Dec, then 26-27 Dec.

Read: CLAUDE.md; `rebrand-kit/reference/research/08_committee_verdict.md` **§6 in full** (this is the spec); `05_visual_effects.md` §4-5; `07_pitch_deck_playbook.md` §e; `02_practitioner_findings.md` (Fulcrum, Zerodha, Groww and Ramp patterns to follow; the crypto dark-neon sites NOT to follow).
Branch: `rebrand/03-site` from `rebrand/main`.

The site is a separate Astro app in `/site`. It cannot break the app, so it is the safest place to start the rebrand.

Do:
1. **Project.**
   - Astro static site in `/site`, importing `rebrand-kit/brand/{tokens,brands,effects}.css` and the Anek fonts.
   - `PUBLIC_BRAND=A` default; B and C switchable by env.
   - Zero client JS except the ripple-ring trigger and the WhatsApp number form. JS ≤30 KB gz.
2. **Page skeleton.** Exactly the 12 sections in 08 §6.2, in that order.
   - Effects appear on **sections 1, 7 and 10 only** (hero, divider band, closing CTA).
   - Everything else is LIGHT and flat.
3. **Hero.** Build exactly to 08 §6.1:
   - Copy: H1, sub, one primary CTA (SIGNATURE fill, DARK text), one secondary text link, trust line.
   - Effect: Recipe A grain over the brand gradient. Direction A adds the fibre tile.
   - Device: the brand device SVG from `rebrand-kit/brand/assets/` animates once (≤1.1 s) and never under reduced motion, Save-Data or `deviceMemory < 4`.
   - The LCP element is the H1 text. No phone mock in the mobile hero.
4. **Ripple chain section (2).** 4 labelled nodes:
   - late invoice → kraft not bought → order slips → CC limit crossed on a date.
   - Red `status-short` on the last node only, with a word. Animates once on scroll-in; static under reduced motion.
5. **Copy honesty.**
   - Every factual claim goes in `site/CLAIMS.md` with its source. Use only numbers marked "use" in `rebrand-kit/DECK_MASTER.md` Part 1.
   - CI fails if a claim lacks a source line.
   - Proof section (6): if there are no real pilots with written consent, render the honest fallback line ("Piloting with box makers in Peenya from January"). No logos, quotes or AI images.
6. **Kannada.**
   - `/kn/` reads from `site/src/i18n/kn.json` with `TODO_NATIVE` markers.
   - No machine translation. The build refuses to publish `/kn/` while any TODO remains.
7. **Pages.**
   - `/for-ca` (cut list #6).
   - Unlinked `/about` for judges: team, why now, contact.
   - Plain-language privacy section (DPDP).
8. **Static hero export.** `npm run export:hero` writes `site/exports/hero-{A,B,C}-1920x1080.jpg` (q85, ≤400 KB) and `hero-*.avif` (≤40 KB, 1200 wide) from the same CSS via Playwright. The deck cover in Canva and email use these, so web and deck share one grain.
9. **Deploy.** Cloudflare Pages from `/site`, with a preview URL per PR.

Exit criteria:
- [ ] Home in English live on a preview URL, in direction A; B and C previews also built (3 URLs for the founders to compare)
- [ ] Lighthouse mobile: LCP ≤2.0 s, CLS ≤0.05, JS ≤30 KB; effects ≤30 KB; hero text contrast ≥4.5:1 at the lightest pixel under the text
- [ ] CLAIMS.md complete; no fake proof; no AI images
- [ ] Hero exports present for A/B/C
- [ ] Run PROMPT 09 on the home page; owner usability and trust ≥3.5 (simulated, internal only)
