# Step 2 — Practitioner, expert and inspiration findings (16 Dec 2026)

## A. Teardown of your 11 links (Fulcrum, Groww, Zerodha, Stripe, Ramp, Plaid read live in Chrome with computed styles)

| Site | Type & tokens (measured) | What it does well | Copy for Ripple? |
|---|---|---|---|
| **Fulcrum** (closest analogue: manufacturing ERP for job shops) | Gilroy; ink #292932, accent indigo #3840EA, soft lilac #D7D9FB, peach #FFDED0 | Shows the *real product* on an iPad at a tilt, from operator's view; one claim per section ("Paper is dead", "On-time delivery on autopilot", "Know exact job costs"); founder-owner video testimonial; "Launch 80% faster" onboarding promise with named humans (Brady, Quinn, Betzi); comparison pages vs JobBOSS, ProShop | **Yes, strongest model.** Shop-floor-grounded, named humans, product screenshots, short claims. |
| **Zerodha** | Inter only; ink #424242, blue #387ED1, amber for ₹0 numbers; page only 3.7k px tall | Radical restraint; "No spam or gimmicks"; prices as huge numerals; education (Varsity) as trust | **Yes for tone** — honest, flat, numbers-first, no hype. |
| **Groww** | Custom GrowwSans; ink #353839, mint #04B488 | Isometric illustrations of Indian civic buildings; "Finance simplified, in your language" section; social-proof laurel "Trusted by 2 Cr+" | **Yes for vernacular + warmth.** |
| **Stripe** | Söhne var, H1 300 weight, -0.87px tracking; indigo #533AFD, navy #061B31 | Gradient art, logo wall, modular product cards | Partly — type discipline yes; gradient art no (costly, generic when copied). |
| **Ramp** | Lausanne, H1 64px/400; near-black ink, acid lime CTA | "Time is money. Save both." — one-line value; **"Snap and done" receipts via WhatsApp**; one email field CTA | **Yes:** WhatsApp as the product surface; one CTA. |
| **Plaid** | Cern 600, -2px tracking; teal #0BA299, deep #012E37 | Big stat row (55%, 99.99%, 12,000+); "real-time cash flow data" | Stat row pattern, once you have real stats. |
| **ugly.cash** | Framer, uppercase headlines, video hero | Anti-bank attitude; one block one action per screen on mobile | **No for brand** (crypto, cheeky, US youth). Steal only "one action per screen". |
| **Blackalgo** | Dark, glowing, video bg | Sound on buttons, risk profiles | **No.** Speculative-trading aesthetic signals gambling to a CA or banker. |
| **Goodface / Finup** | Dark-first, neon, radial gradients, 3D | Award bait (CSS Design Awards) | **No for product**; their 8-best list's real lesson: "you don't need to look like fintech to be understood as fintech". |
| **Goodface cost guide** | Landing $6-10k, launch site $10-30k; 2-4 wk landing; discovery 10-15%, design 30-35%, dev 40-50% | — | Budget sanity: you are doing a $10-30k agency job with 2 people + Claude Code. Scope accordingly. |

**Uncomfortable read:** half your inspiration list is consumer crypto/trading in dark neon. That language says "speculation" — the opposite of what a box maker on a CC limit, his CA, and his bank manager need to feel. Your current product is already dark + amber + monospace (a dev-tool look). The rebrand should move *toward* Fulcrum/Zerodha/Groww (light, warm, factual, product-first), not toward Blackalgo.

## B. Pitch-deck practitioners
- **YC (Kevin Hale): legible, simple, obvious.** One idea per slide; big bold type; text at top; caption every chart with its conclusion; avoid screenshots (show simplified product); no transitions, memes, heavy branding. Investors give ~2.5 min. https://www.ycombinator.com/blog/how-to-design-a-better-pitch-deck
- **Khosla Ventures, "Pitch the way VCs think":** declarative one-line slide titles; <25 words/slide; tables ≤7 rows; name the reasons they'd say no and your mitigation; bottom-up market; analogies; backup slides for every expected question. https://www.khoslaventures.com/wp-content/uploads/Khosla-Ventures-Pitch-the-way-VCs-think.pdf
- **Indian VC playbook (YourStory 2026):** deck exists to reduce risk; small real traction beats big claims; never say "no competitors"; LTV ≥3x CAC; delay raising if no traction. https://yourstory.com/2026/01/pitch-deck-playbook-get-funded
- **a16z "Fintech scales vertical SaaS":** embedded finance lifts revenue per SMB customer 2-5x; Mindbody ~$150 software + ~$100 payments per customer/month. This is Ripple's credible long-term story (TReDS/CC-drawdown/invoice finance referral revenue), *not* "AI". https://a16z.com/fintech-scales-vertical-saas/
- **PE vs VC:** PE reads a CIM/management deck for cash flows, margins, customer concentration, management depth; design is "bank-grade boring". Not your audience now — but the CA/banker channel thinks like PE. Make one "banker view" of the product (stock statement, drawing power) look like a document they'd sign.
- **Thiel's 7 questions** (engineering, timing, monopoly, people, distribution, durability, secret) — used in the persona panel.

## C. Product/web design craft
- **Vercel Web Interface Guidelines** (now an agent skill): keyboard-operable, visible focus, hit targets ≥24px (44 on mobile), no zoom blocking, URL holds state, design empty/sparse/dense/error states, explicit image sizes, preload fonts, honour prefers-reduced-motion, never `transition: all`, tint neutrals toward background. https://github.com/vercel-labs/web-interface-guidelines
- **Emil Kowalski motion:** don't animate frequent/keyboard actions; UI motion <300ms; delight only where rarely seen. https://emilkowal.ski/ui/you-dont-need-animations
- **250 SaaS landing pages review:** one primary CTA in hero; benefits right below hero; no AI-generated imagery; one coherent style; 50/30/10/10 colour ratio; real social proof only; fast load. https://uxplanet.org/i-reviewed-250-saas-landing-pages-avoid-these-10-common-design-mistakes-a1a8499e6ee8
- **21st.dev / shadcn**: good for primitives (hero, pricing, FAQ). Risk (likely): everyone ships the same 21st.dev hero; use for structure, not look.
- **Razorpay Blade**: open-source Indian fintech design system; reference for token naming and Indian currency components. https://github.com/razorpay/blade

## D. India-specific
- **Khatabook lessons:** digitise the existing trust ritual (bahi khata), don't replace it; WhatsApp/SMS updates; reminders solve collection; built for tier-2/3 and low bandwidth; word of mouth. https://ameya.substack.com/p/how-khatabook-became-the-premier
- **Performance:** India sits at the bottom of global web performance by geography (HTTP Archive discussion); budget Android + patchy 4G is the baseline. Set a per-screen JS budget (proposed: ≤170 KB gz JS initial for marketing site, LCP <2.5 s on Moto G-class over Fast 4G). (likely, numbers are my proposal based on Alex Russell's performance-inequality work)
- **Numbers:** always Indian grouping (₹1,39,550, lakh/crore words in vernacular), tabular figures, never abbreviate to "k" for owners (current Today page uses "-₹24.8k" — change to ₹24,800 or "₹24.8 हज़ार"/"₹0.25 lakh" per language test).
- **Name risk (likely):** "Ripple" is the brand of Ripple Labs (XRP, global payments), which holds many RIPPLE trademarks including financial services classes in several jurisdictions. Before investing in a logo, get an IP India public search on classes 9, 36, 42 done by your lawyer friend. A rebrand is the cheapest moment to change the name.
- **Funding side note:** WTFund (Nikhil Kamath) gives ₹20 lakh non-dilutive grants to young founders; cohort 3 took 8 of 3,000+. Worth an application once there are pilots.

## E. What I did NOT do, honestly
- I did not read 500 sources. I read ~45 primary sources in full or in official summary and scanned ~170 search results. Padding to 500 would add repetition (most listicles copy the same 10 rules) and lower signal. Every claim above has a link.
- No eye-tracking or user test with real box makers yet. That is the single biggest research gap and no paper fills it.
