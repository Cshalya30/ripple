# Run C: Design seats (C8 to C12) + Brand System v1

> **SIMULATION DISCLAIMER.** Every persona below is a simulation written by Claude from public writing, talks and frameworks about each *kind* of practitioner. No real designer, studio (Pentagram included), accelerator (YC included) or type foundry (Ek Type included) has seen Ripple, reviewed it, or endorsed it. Never quote any of this as a real person's opinion, in a deck, on a site, to judges or to anyone.

Inputs read: `00_PERSONA_FRAMEWORK.md`, `03_brand_direction_v0.md`, `01_academic_findings.md`, `02_practitioner_findings.md`, all 7 screens in `repo-cleanup/screens/` (login, Today, Engine flow, Munim, Khata, Tamil reminder composer, mobile Today in Tamil). No judge verdict file was supplied to this run, so the judge lens comes only from v0's "who it is for" section.
Date: 16 Dec 2026.

---

## 0. What all five seats saw in the screens (shared evidence)

| # | Finding | Screen | Why it matters |
|---|---|---|---|
| E1 | **The demo company is a textile business** ("Mahalakshmi Fabrics", cotton yarn 40s combed, mulberry silk, zari thread, saree boutiques). The pitch says corrugated box makers. | 02, 04, 10, 12 | A judge, investor or Peenya owner sees the mismatch in 5 s. It undercuts "we know your trade". Fix before any styling: switch the seed data to kraft reels (BF/GSM), 3-ply/5-ply cartons, FMCG/pharma buyers. |
| E2 | **The login screen is close to invisible.** Form text and fields are about 1.3:1 against the background (estimated from the screenshot), so they fail WCAG. Concentric circles in the corner are the only visible element. | 01 | First touch for every owner, CA and banker. It is the worst screen in the product. |
| E3 | **Mobile Today has 7 bottom tabs** with labels in Tamil that wrap. Money columns break across 3 lines, and "Call customer" is untranslated. | 21 | Breaks Medhi et al.'s rule of flat navigation with few labelled destinations. It shows the Indic layout was never budgeted. |
| E4 | **The languages offered are English, Tamil and Hindi, but not Kannada**, while the first market is Peenya, Bengaluru. | 12 | This is a priority bug, not a style point. |
| E5 | **Monospace digits everywhere**, plus a developer status bar (`schema simulation.contract.v1`, `risk seed 4412…`) and a command palette (`> ENG, BOOK, PAY KAVERI`) on owner screens. | 02, 05, 10 | It reads as a developer tool. A CA reads `risk seed` as "this is a toy". |
| E6 | **Abbreviated money** (`−₹24.8k`, `+₹85k`) next to exact money, and a hover-only explanation that does not work on Android. | 02 | Violates v0's own rule. "k" is not how a Peenya owner counts. |
| E7 | **A red pulsing "Act this week" banner** repeats the headline. | 02, 05 | It is noise. Pulsing red plus "act now" sits close to the CCPA false-urgency pattern. |
| E8 | **The headline sentence is good.** "Cash runs short on Mon 18 Jan: ₹1,39,550 cannot be paid unless Kaveri Boutique pays ₹1,45,000. See why" is the brand. | 02 | Keep it. Everything else should serve this sentence. |
| E9 | **The Khata payment-history chips** ("Last 6" with day counts) are dense, clever, and unreadable to an owner aged 54. The 45-day MSMED clock is a genuinely valuable idea. | 10 | Keep the idea, simplify the display. |
| E10 | **The current mark `•))`** reads as Wi-Fi, NFC or a podcast icon. It carries no idea from cartons or cash. | all | It is a placeholder, not an identity. |

---

## C8. Senior product designer, fintech scale-up calibre (SIMULATION)

**Lens questions:** Is the hierarchy right? Are the flows complete? Are the states designed? Is the density right for this user?

**Protocol answer (in voice):**
"The best thing here is one sentence. The headline on Today does what most fintech dashboards never do: it gives a verdict with a date, an amount and a cause. Then the screen undoes it. Four KPI tiles at equal weight, a week table, a to-do list, a red banner repeating the headline, and a developer footer all compete with that sentence. Hierarchy should be verdict, then the one or two moves, then evidence. Right now it is verdict, then everything.

States are the gap. I see a 'short' state. I do not see all-clear, stale data (Tally not synced since Friday), first-day empty, offline, or 'your CA disagreed with this number'. A cash tool that never says 'I'm not sure' will be wrong in public once, and that ends trust.

Flows: 'Remind' is excellent because it drafts and the owner sends, so no robot speaks for him. But the loop does not close. After he sends, what changes on Today? Show 'Reminder sent 10:42 · next nudge Thu' and move the item down.

Density: desktop Khata and Engine are designed for the founders, not the owner. Engine is a power tool. Hide it behind 'See why', where it explains one answer instead of everything. On mobile, seven tabs is twice what this user can hold. The Tamil Today screen shows what happens when the layout is fitted to English first and translated later.

Money: drop the monospace digits and use a proportional face with tabular figures. Never use 'k'. Positive is not green text alone and negative is not red text alone: give each a word and an icon."

**Scores (current screens + v0 direction):**
| Rubric | Score | Reason |
|---|---|---|
| Clarity in 5 s | 3 | The headline sentence is clear. Everything around it dilutes it. |
| Owner usability | 2 | Seven mobile tabs, hover-only detail, English-first layout. |
| Trust | 3 | The engine-provenance line is good. Developer jargon and a textile demo hurt. |
| Distinctiveness | 3 | Sentence-first is distinctive. The dark dev-tool look is not. |
| Craft | 3 | Tidy grid and good tables. Monospace money and a broken login. |
| Story | 3 | The product logic is strong. The screens do not show the box trade. |

**Top 3 changes:**
1. Rebuild Today as verdict, then at most 3 actions, then evidence, with 6 designed states (all-clear, watch, short, stale, empty, offline). Spec in §B.10.
2. Cut mobile navigation to 5 labelled destinations and move Engine behind "See why". Spec in §B.9.
3. Close the action loop. Every Remind, Mark paid or Hold order leaves a visible trace on Today ("sent 10:42", "next nudge Thu") and re-runs the verdict.

**Kill question:** "Show me the screen when your forecast was wrong last week. What did the owner see, and why would he open it again?"

---

## C9. Identity designer in the Pentagram tradition (SIMULATION)

**Lens questions:** Name, mark, system. Does the idea survive at 16 px and on a carton?

**Protocol answer (in voice):**
"Start with the name, because everything hangs off it. 'Ripple' carries a real idea: one late payment ripples through material, production and the bank limit. That is rare and good. But you are entering financial services with the trademark of a large, litigious global payments company. You will not win that argument, and you cannot build equity on a name you might have to drop after the first press mention. A rebrand is the cheapest moment to change it. Keep the *idea* (the chain), lose the *word* as your trademark.

The current mark is a dot with two arcs. It is the Wi-Fi symbol. It says connectivity, not cash and not cartons.

Your trade gives you a better symbol than any designer could invent. Cut a piece of corrugated board and look at the edge: a flat liner, a wave (the flute), another flat liner. It is a wave held between two lines. That is cash flow held between the limits of your CC account. It is native to every customer's product, it prints in one colour on a flexo machine, and it works as a rubber stamp on a carton. Even a 16 px favicon only needs a wave between two bars.

The system: paper-warm ground, one serious blue, kraft brown as the material colour, and type that does Kannada as well as Latin. That is v0's palette and I agree with it. Discipline is the hard part. Kraft must never become a status colour, and blue must be the only colour that asks you to tap.

What I'd reject: any water-drop or concentric-circle ripple illustration. It is the obvious move, and it ties you visually to the name you should drop."

**Scores:**
| Rubric | Score | Reason |
|---|---|---|
| Clarity in 5 s | 3 | The name hints at consequence. It does not say "box makers" or "cash". |
| Owner usability | 3 | Not this seat's lens. Neutral. |
| Trust | 2 | The name collides with a crypto brand in the minds of bankers and CAs. |
| Distinctiveness | 2 | The `•))` mark is generic, and the name is not ownable in finance. |
| Craft | 2 | There is no identity system yet, only a UI theme. |
| Story | 3 | The ripple-chain concept is a strong story device. |

**Top 3 changes:**
1. Adopt the **flute mark** (liner, wave, liner), constructed on a 24-unit grid. Spec in §B.2.
2. Decide the name before spending on any logo artwork: keep "Ripple" only through the February competitions, run an IP India search on classes 9, 36 and 42, and launch publicly under the new name.
3. Write a one-page usage rule: kraft is a material colour (illustration, print, cartons) and never status; ink blue is the only interactive colour.

**Kill question:** "If Ripple Labs' lawyers wrote to you the week after you won, what would you have left?"

---

## C10. Indian vernacular type + illustration designer (SIMULATION)

**Lens questions:** Script parity, Anek usage, numerals, cultural colour, illustration of Indian factories without cliché.

**Protocol answer (in voice):**
"Choosing Anek is right. It was drawn so Kannada, Devanagari and Tamil sit with Latin as equals rather than as a fallback font bolted on. But choosing it is not the same as setting it. Three problems show in the screens.

First, the Tamil mobile Today is set at the Latin line-height and the Latin column widths. The sentence wraps into 4 lines, labels break in mid-word, and a ₹ figure collides with a wrapped name. Indic text needs about 1.6 to 1.75 line-height, wider columns, and layouts that expect 30 to 40% more length. Design the Kannada screen first. If it works in Kannada, English will fit.

Second, Kannada is missing. Your first 50 customers speak Kannada. Tamil is a fine second Indic language, but fix the order.

Third, numerals. Use Western (Latin) digits in every script with Indian grouping, as Karnataka business documents do. Native Kannada digits on a cash screen would slow the owner down and confuse the CA. For large sums in summaries, give the lakh word in the reader's language: '₹1.39 ಲಕ್ಷ', '₹1.39 लाख'. Never use 'k', which belongs to no Indian language.

Colour: green for money received and red only for a real shortfall follows the UPI-era norm. Amber for 'watch' is right. The bright saffron-and-green tricolour palette is the cliché to avoid.

Illustration: no isometric copies of Groww, and no turbaned cartoon owners. Draw what the trade actually has: kraft reels, the corrugator, flute profiles, stacked cartons with flexo print, a Tempo at the gate. Use line drawings on a 24 grid in ink and kraft, with no gradients. Use photography for people and line art for machines."

**Scores:**
| Rubric | Score | Reason |
|---|---|---|
| Clarity in 5 s | 2 | The Tamil Today needs 4 lines before the verdict lands. |
| Owner usability | 2 | Kannada is missing, labels wrap, a button is untranslated. |
| Trust | 3 | The template note "translation awaiting fluent review" is honest and good. |
| Distinctiveness | 3 | Real multi-script UI is rare in this category, which is a potential edge. |
| Craft | 2 | Indic text is set with Latin metrics. |
| Story | 3 | "In your language" is credible, once it includes Kannada. |

**Top 3 changes:**
1. Add Kannada as the first Indic language. Ship the toggle as `ಕನ್ನಡ · हिन्दी · English` (Tamil fourth), and have every string reviewed by a fluent speaker from the trade, not a translation API.
2. Apply Indic type tokens: line-height ≥1.6, no letter-spacing, minimum 14 px, weight ≥400, and containers sized for 1.4× English length. Spec in §B.4.
3. Commission (or draw) 8 trade line illustrations (reel, corrugator, flute, carton stack, flexo print, Tempo, cheque, bank counter) in one style. Spec in §B.7.

**Kill question:** "Read your Today verdict aloud in Kannada to a Peenya owner. Did he understand it the first time, and who checked the translation?"

---

## C11. Deck designer in the YC "legible, simple, obvious" school (SIMULATION)

**Lens questions:** One idea per slide, captions as conclusions, no screenshots without simplification.

**Protocol answer (in voice):**
"Judges give you about two and a half minutes of attention, and in a live final they watch you more than the slides. So the deck should be quiet, and each slide should say one thing a judge could repeat to another judge.

Your product hands you the best slide in the competition: the ripple chain. 'Kaveri pays 12 days late → no money for kraft on Thursday → SO-0112 ships late → CC limit crossed Mon 18 Jan.' That is problem, insight and product in one line. Build the problem slide around it and draw it as four boxes and three arrows, not as a screenshot.

Do not put the Engine screen on a slide. A dark network graph with 52 events says 'complex' and 'dev tool'. Show the product as a simplified phone frame with one sentence and one button, the way the owner sees it, or as the WhatsApp morning message, which is the most persuasive product shot you have.

Titles are conclusions: '1 late payment stops a box line for 3 days', not 'Problem'. Use one font, big type, and one colour that means something. Charts should have one series highlighted and the rest grey, with the conclusion written above the chart.

The textile demo will sink you. If one judge reads 'Mahalakshmi Fabrics' on a box-maker pitch, your 'we know this trade' claim is gone. And never put a simulated persona quote on a slide."

**Scores:**
| Rubric | Score | Reason |
|---|---|---|
| Clarity in 5 s | 3 | The verdict sentence works on a slide. The current screens do not. |
| Owner usability | 3 | N/A for the deck. Neutral. |
| Trust | 2 | The textile demo plus "simulation" badges read as a prototype. |
| Distinctiveness | 4 | The ripple chain is a memorable, ownable slide. |
| Craft | 3 | Not yet a template. The founder is building by hand in Canva. |
| Story | 3 | Strong problem story. Traction and why-now are not yet visible. |

**Top 3 changes:**
1. Build the deck on the Canva template rules in §B.13: a 12-column grid, conclusion titles of ≤12 words, one idea per slide.
2. Make the ripple chain the problem slide, and show the WhatsApp morning message as the product hero slide.
3. Re-seed the demo with a box-maker company and use only that in every product image.

**Kill question:** "Which of these numbers is from a real box maker, and which did you make up?"

---

## C12. Motion / design engineer (SIMULATION)

**Lens questions:** Purposeful motion under 300 ms, the ripple-chain animation, reduced motion.

**Protocol answer (in voice):**
"Most of this product should not move. The owner opens it once in the morning on a ₹12k phone over patchy 4G, so every millisecond of animation is a millisecond he waits. Motion earns its place in exactly two jobs: explaining cause and effect (the chain), and confirming that something changed (a reminder was sent, the verdict re-ran).

The ripple chain is the one signature moment. It should read as dominoes falling left to right, not as water. Concentric circles expanding from a point are the cliché, and when you animate them with box-shadow or blur they drop frames on Mali GPUs. Draw four nodes and three connectors. Each node fades and rises 8 px, and each connector draws with `stroke-dashoffset`. Animate only transform and opacity, with no layout properties, no Lottie and no animation library. CSS alone is enough.

The current login has a glowing radial gradient and decorative rings. That is the most expensive thing on screen and it carries no information. Remove it.

The red dot pulsing on the 'Act this week' banner is the motion you most need to kill. Pulsing red on a money screen is anxiety by design, and it sits close to the false-urgency pattern the CCPA guidelines name.

Respect `prefers-reduced-motion`. Then the chain appears fully drawn with numbered steps, which is still complete information. Also offer an in-app 'Reduce motion' setting, because most owners will never find the Android system setting."

**Scores:**
| Rubric | Score | Reason |
|---|---|---|
| Clarity in 5 s | 3 | Static and clear enough. No chain explanation yet. |
| Owner usability | 3 | Little motion, which is good. The pulsing red hurts. |
| Trust | 3 | Calm overall, except the alarm banner. |
| Distinctiveness | 2 | No signature motion yet. Login rings are generic. |
| Craft | 3 | Restraint is good. The login glow is wasted. |
| Story | 3 | The chain animation would carry the story on site and deck. |

**Top 3 changes:**
1. Build the ripple-chain component (SVG + CSS, ≤4 KB) to the spec in §B.8, and reuse it on Today, the site hero and as a looping deck GIF/MP4.
2. Remove the pulsing red dot and the login glow and rings. Status changes get one 200 ms colour/opacity transition.
3. Ship motion tokens plus the reduced-motion path, with an in-app toggle.

**Kill question:** "Turn on reduced motion and throttle to a Moto G on 3G. Does the story still land in 5 seconds?"

---

## Score summary (current screens + v0, 1 to 5)

| Seat | Clarity | Owner use | Trust | Distinct | Craft | Story | Avg |
|---|---|---|---|---|---|---|---|
| C8 Product designer | 3 | 2 | 3 | 3 | 3 | 3 | 2.8 |
| C9 Identity | 3 | 3 | 2 | 2 | 2 | 3 | 2.5 |
| C10 Vernacular type | 2 | 2 | 3 | 3 | 2 | 3 | 2.5 |
| C11 Deck | 3 | 3 | 2 | 4 | 3 | 3 | 3.0 |
| C12 Motion | 3 | 3 | 3 | 2 | 3 | 3 | 2.8 |
| **Panel mean** | 2.8 | 2.6 | 2.6 | 2.8 | 2.6 | 3.0 | **2.7** |

The v0 direction itself (light ledger paper, ink blue, kraft, Anek, calm munim voice) was endorsed by all five seats. The low scores come from the gap between v0 and the shipped screens, and from the name.

---

# B. Brand System v1 (combined design team proposal)

What v1 changes from v0, in short: decide the name, replace the mark with the flute mark, fix two v0 colours that fail AA, set real type tokens for Indic, cut the app to 5 destinations, make WhatsApp and the ripple chain the two signature surfaces, and give the founder Canva-ready deck rules.

## B.1 Name verdict

**Verdict: keep "Ripple" only until the February competitions finish. Do not launch publicly, file anything, or buy a domain under it. Rename before the first paying pilot.**

Reasons:
- Ripple Labs (XRP, cross-border payments) is a large, well-known financial-services brand that (likely) holds RIPPLE marks in finance and software classes in several jurisdictions, possibly including India. Bank managers and CAs will mentally file a "Ripple" cash app next to crypto, which is exactly the association v0 says to avoid.
- Judges already know the team as Ripple, and changing the name 7 weeks before a final costs recognition for no gain. The deck can say "Ripple (working name)".
- The *idea* survives the rename. "Ripple chain" can stay as the lower-case, descriptive name of the feature (its own trademark position is weak), and the flute mark is a wave that works under any name.

**Three alternative name directions.** These are reasoned only. A real IP India public search (classes 9, 36 and 42), an MCA company-name check, and domain and Play Store checks are required before any decision.

| Direction | Candidate | Why it fits | Reasoned risk check (not a search) |
|---|---|---|---|
| 1. Flow, the same word in all scripts | **Nadi** (ನದಿ / नदी / நதி, "river") | Cash as a flow; the same word and nearly the same sound in Kannada, Hindi and Tamil; 4 letters; pairs naturally with the wave mark. | I know of no major Indian fintech called Nadi. Nadi is also an Ayurvedic pulse term and a Fiji city, so it is generic and may be crowded in wellness classes. Needs a search. Possible lock-up: "Nadi for box makers". |
| 2. Trade word | **Ply** (as in 3-ply/5-ply board) | Every box maker says it daily. It implies layers: cash, material, orders. Short and stampable. | Very generic English word with low distinctiveness, so it may be hard to register alone. A compound may be needed ("Plyline", "Ply Books"). I do not recall an Indian fintech with this name, but there may be foreign software uses. Needs a search. |
| 3. Old Indian trade-credit instrument | **Hundi** | The traditional Indian bill of exchange, which is literally the receivable he is chasing. Instantly familiar to owners aged 40 to 60 and to CAs. | Used by temple-donation and some payment apps (likely), and it has an informal-finance connotation that RBI-minded bankers may dislike. Highest-risk of the three. Needs a search. |

Team preference: **Nadi**, if the search is clean. Fallback: Ply plus a descriptor.
Avoid: "Munim" as the company name. Munim-branded billing and accounting tools likely already exist in India. Keep Munim as the assistant's name only after checking that too.

## B.2 Logo: the flute mark

**Concept:** the cross-section of corrugated board: liner, flute, liner. It reads as a wave (cash flowing) held between two rails (the limits). One colour, no gradients, and it works as a flexo stamp on a carton.

**Construction (24 × 24 unit artboard, 1 unit = 1 px at 24 px):**
- Top liner: rectangle x=2, y=5, w=20, h=2, square ends.
- Bottom liner: rectangle x=2, y=17, w=20, h=2.
- Flute: open path, stroke 2, `stroke-linecap: butt`, `stroke-linejoin: round`, no fill:
  `M2 12 Q4.5 4 7 12 T12 12 T17 12 T22 12`
  The quadratic control at y=4 puts each crest at y=8 and each trough at y=16. With a 2-unit stroke, the crests touch the underside of the top liner (y=7) and the troughs touch the top of the bottom liner (y=17), just as a real flute is glued to its liners. That gives 2 crests and 2 troughs.
- Clear space: 4 units on all sides (the 2-unit artboard margin plus 2).
- **16 px version (favicon, Android notification icon):** drop to 1 crest + 1 trough (`M2 12 Q7 3 12 12 T22 12`). Liners stay at h=2 on y=4 and y=18, and the stroke becomes 2.5. Test it on a ₹12k phone status bar.
- **Wordmark:** Anek Latin SemiBold (600), width axis 100, lower-case, tracking -1% at display sizes. The mark's height equals the wordmark's x-height × 1.6, with a gap of 0.5 × mark width. The same lock-up is drawn in Anek Kannada and Anek Devanagari for vernacular materials.
- **Colours:** ink blue `#2741A6` on paper; paper `#FAF7F2` on ink blue; ink `#1C1B19` when printed on brown kraft board (black flexo is the cheapest and most legible print; blue on kraft is 3.4:1, which is acceptable for a large logo only).
- **Don't:** concentric circles, water drops, the `•))` arcs, gradients, 3D, outlining the mark, or putting it in a rounded-square container except as the Android app icon.
- **App icon:** a paper `#FAF7F2` flute mark on an ink blue `#2741A6` rounded square (Android adaptive icon safe zone 66/108).

## B.3 Colour tokens

Contrast ratios are WCAG 2.x relative-luminance ratios, computed for this file. AA requires ≥4.5 for body text, ≥3.0 for large text (≥24 px, or ≥18.66 px bold), and ≥3.0 for UI component boundaries.

### Light ("Ledger", default)
| Token | Hex | Use | Contrast on paper `#FAF7F2` / surface `#FFFFFF` / sunk `#F2EDE4` |
|---|---|---|---|
| `bg.paper` | `#FAF7F2` | page | |
| `bg.surface` | `#FFFFFF` | cards, sheets | |
| `bg.sunk` | `#F2EDE4` | table stripes, input wells | |
| `ink.1` | `#1C1B19` | primary text, numbers | 16.11 / 17.21 / 14.76 ✅ |
| `ink.2` | `#5E5A54` | secondary text | 6.41 / 6.85 / 5.87 ✅ |
| `ink.3` | `#6B655C` | captions, metadata (**v1 fix**: darker than v0's implied grey) | 5.40 / 5.77 / 4.95 ✅ |
| `rule.1` | `#E6E0D6` | hairlines (decorative only) | 1.23 / 1.31 / 1.13 (decorative only, never a control's only boundary) |
| `rule.2` | `#8F877B` | input borders, control outlines | 3.32 / 3.55 / 3.04 ✅ (≥3 non-text) |
| `brand.blue` | `#2741A6` | links, primary buttons, focus ring, the mark | 8.21 / 8.78 / 7.53 ✅. White on blue 8.78 ✅ |
| `brand.blue.press` | `#1D3285` | pressed/hover | 10.64 / 11.37 ✅ |
| `brand.blue.tint` | `#E9EDF9` | selected rows, info background | blue text on it 7.50 ✅. ink on it 14.71 ✅ |
| `brand.kraft` | `#B07A45` | illustration, print, decorative bars. **Never text, never status** | 3.44 / 3.67 ❌ text (graphics only) |
| `brand.kraft.ink` | `#8A5A2B` | kraft-coloured text when needed (marketing eyebrow labels) | 5.49 / 5.87 / 5.03 ✅ |
| `status.ok` | `#1E7A4C` | received, safe, on time | 4.98 / 5.33 / 4.57 ✅. White on it 5.33 ✅ |
| `status.ok.tint` | `#E6F2EA` | ok background | ok text on it 4.63 ✅ |
| `status.watch` | `#9A5B00` | watch, due soon (**v1 fix**: v0's `#B26B00` = 3.93 on paper ❌) | 5.08 / 5.43 / 4.65 ✅. White on it 5.43 ✅ |
| `status.watch.tint` | `#FBEFD9` | watch background | watch text on it 4.77 ✅ |
| `status.short` | `#B3261E` | real shortfall only | 6.12 / 6.54 / 5.61 ✅. White on it 6.54 ✅ |
| `status.short.tint` | `#FBE7E4` | short background | short text on it 5.49 ✅ |

### Night (for power users; replaces the current dark/amber theme)
| Token | Hex | Contrast on bg `#131211` / surface `#1C1A18` / raised `#262421` |
|---|---|---|
| `bg.paper` | `#131211` | |
| `bg.surface` | `#1C1A18` | |
| `bg.raised` | `#262421` | |
| `ink.1` | `#F2EEE7` | 16.18 / 15.00 / 13.38 ✅ |
| `ink.2` | `#B5AEA3` | 8.51 / 7.89 / 7.04 ✅ |
| `ink.3` | `#948D82` | 5.69 / 5.28 / 4.71 ✅ |
| `rule.1` | `#36332E` | decorative only |
| `rule.2` | `#7A7368` | 3.99 / 3.70 / 3.30 ✅ (v1 fix: `#6E675D` was 2.77 on raised ❌) |
| `brand.blue` | `#93A6F2` | 8.00 / 7.42 / 6.62 ✅. Button text `#131211` on it 8.00 ✅ |
| `brand.kraft` | `#D4A574` | 8.41 / 7.79 / 6.95 (allowed as text in Night) |
| `status.ok` | `#5FC48E` | 8.71 / 8.07 / 7.20 ✅. On tint `#16291F` 7.13 ✅ |
| `status.watch` | `#E8A93A` | 9.06 / 8.40 / 7.49 ✅. On tint `#2E2310` 7.45 ✅ |
| `status.short` | `#F28B80` | 7.82 / 7.25 / 6.47 ✅. On tint `#33191A` 6.78 ✅ |

### Colour rules
1. **Proportions on any screen:** paper/surface ≈ 80%, ink ≈ 15%, blue ≤ 4%, status ≤ 1% (status colour is rare, so it means something).
2. **Status is never colour alone.** Every status carries an icon and a word: ✓ "Received", ◔ "Watch", ▲ "Short by ₹1,39,550". The word comes first in Indic layouts.
3. **Red only means "money will be short on a date".** Overdue invoices are watch (amber), not red.
4. **Money direction:** money in is `ink.1` plus a ↓ "In" label, not green text. Money out is `ink.1` plus ↑ "Out". Green and red are for state, not direction. (This removes the current green/red columns that show the whole page in alarm colours.)
5. **No pulsing and no blinking** on any status.

## B.4 Typography

**Family:** Anek (Ek Type, OFL, variable: weight 100 to 800, width 75 to 125). Use Anek Latin, Anek Kannada, Anek Devanagari and Anek Tamil, subset per language and served as `woff2` with `font-display: swap`. Only the active language's file is preloaded. Budget: ≤45 KB per script subset (weights 400 to 700, width axis pinned to 100 for UI to keep files small).
**No monospace** on owner, CA or banker surfaces. Monospace (JetBrains Mono or system `ui-monospace`) is allowed only in Engine/developer views and in IDs where character confusion matters (GSTIN, invoice IDs in tables).

### Latin scale (rem at 16 px root)
| Token | Size | Line-height | Weight | Use |
|---|---|---|---|---|
| `display` | 3.5 rem / 56 px (marketing), 2.5 rem / 40 px (mobile) | 1.1 | 600 | site hero |
| `h1` | 2.25 rem / 36 px | 1.2 | 600 | page title (site) |
| `verdict` | 1.5 rem / 24 px (mobile 22 px) | 1.35 | 500 | Today verdict sentence |
| `h2` | 1.5 rem / 24 px | 1.3 | 600 | section |
| `h3` | 1.25 rem / 20 px | 1.35 | 600 | card title |
| `body-lg` | 1.125 rem / 18 px | 1.55 | 400 | marketing body, owner body on tablet |
| `body` | 1 rem / 16 px | 1.5 | 400 | default app text (never smaller for owner sentences) |
| `label` | 0.875 rem / 14 px | 1.4 | 500 | buttons, labels, table headers |
| `caption` | 0.8125 rem / 13 px | 1.4 | 400 | metadata only; minimum Latin size |
| `money-xl` | 2.5 rem / 40 px | 1.1 | 600, tnum | hero amount |
| `money` | 1 rem to 1.25 rem | 1.3 | 500, tnum | amounts in rows |

Letter-spacing: -1% for display and h1, 0 otherwise. Never use all-caps for more than 2 words.

### Indic scale (Kannada, Devanagari, Tamil)
Same token names. The component reads `lang` and switches via `:lang(kn), :lang(hi), :lang(ta)`.
| Token | Size | Line-height | Note |
|---|---|---|---|
| `display` | 48 px / 34 px mobile | 1.3 | ~0.85× Latin size (Indic glyphs are visually larger) |
| `h1` | 32 px | 1.4 | |
| `verdict` | 22 px / 20 px mobile | 1.6 | |
| `h2` | 22 px | 1.45 | |
| `body` | 16 px | **1.75** | conjuncts and matras above and below |
| `label` | 15 px | 1.5 | never below 14 |
| `caption` | 14 px | 1.5 | minimum Indic size |
Rules: no letter-spacing ever (it breaks conjuncts). Weight ≥400 (300 fails on budget AMOLED). Never fake bold or italics. Containers and buttons are sized for **1.4× the English string length**. Buttons may wrap to 2 lines, but money and labels may not truncate. Line breaking: `word-break: normal; overflow-wrap: anywhere` only as a last resort. Test every string in Kannada first.

### Numerals
- Digits are **always Western (0-9)**, in every language, with `font-variant-numeric: tabular-nums lining-nums` on every amount, date and count in tables or lists. Use proportional figures only inside running sentences. **Verify** that Anek exposes the `tnum` OpenType feature (render ₹1,11,111 above ₹8,88,888 and check that the columns align). If it does not, set amount cells in a tabular fallback for digits only (e.g. Inter or IBM Plex Sans via `unicode-range: U+0030-0039, U+002C, U+002E, U+20B9, U+2212`).
- Numbers right-align in columns, and the ₹ sign is attached with no space.

### Indian number formatting rules
1. Use `Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 })` for all locales, with `numberingSystem: 'latn'` forced for kn/hi/ta. Output: `₹1,39,550`, `₹1,50,00,000`.
2. **Exact rupees everywhere** an action depends on the number. No paise on owner screens, but keep paise on banker and CA exports.
3. **Summaries ≥ ₹1 lakh** may use words, with 2 decimals and the word in the reader's language: `₹1.39 lakh` / `₹1.39 ಲಕ್ಷ` / `₹1.39 लाख`; `₹1.50 crore` / `₹1.50 ಕೋಟಿ` / `₹1.50 करोड़`. Never "k", "K", "M" or "L" letters on owner surfaces. Investor deck exception: "₹ Cr" is acceptable for investors only.
4. Negatives use the true minus `−` (U+2212) plus a word: "Short by ₹1,39,550", "Out ₹38,000". Never a bare red minus.
5. Dates: `Mon 18 Jan` (owner), `18-01-2027` (CA/banker exports, DD-MM-YYYY). Kannada: `ಸೋಮ 18 ಜನ`. Hindi: `सोम 18 जन`. Never US order.
6. Percentages: 1 decimal max ("83% of limit used"), with words not symbols where space allows.

## B.5 Spacing, radius, elevation, layout

- **Spacing (4-pt base):** `space.1` 4, `2` 8, `3` 12, `4` 16, `5` 24, `6` 32, `7` 48, `8` 64, `9` 96 px. Mobile page gutter 16, card padding 16, section gap 32. Desktop gutter 32, section gap 64 (site 96).
- **Touch targets:** ≥48 × 48 px on owner surfaces (above the 44 px guideline, for owners aged 40 to 60 with rough hands), with ≥8 px between targets.
- **Radius:** `radius.sm` 4 (inputs, chips), `radius.md` 8 (buttons, cards), `radius.lg` 12 (sheets, modals), `radius.full` (avatars, toggles). No pills for primary buttons. Squarer equals more ledger-like.
- **Elevation:** paper does not float. `elev.0` flat with `rule.1` border (default card). `elev.1` `0 1px 2px rgba(28,27,25,.08)` (sticky header). `elev.2` `0 4px 16px rgba(28,27,25,.12)` (sheets and menus only). In Night, elevation is expressed by `bg.raised`, with no shadows.
- **Grid:** app is 4 columns on mobile (360 to 412 px), 12 columns on desktop, max content width 1120. Site max text measure 68 ch for Latin and 56 ch for Indic.
- **Breakpoints:** 360, 600, 960, 1280.

## B.6 Iconography

- Lucide (MIT) as the base set: 24 px grid, 1.75 px stroke, round caps. Use 2 px stroke at 20 px and below so icons do not vanish on low-DPI screens.
- **Icons always have a text label** on owner surfaces (Medhi et al.). The only icon-only buttons allowed are close (×) and back, which must still carry an `aria-label`.
- Custom trade icons drawn on the same grid: kraft reel, flute/board, carton, corrugator, Tempo/truck, cheque, bank, WhatsApp-send, limit gauge.
- Status icons: ✓ circle-check (ok), half-filled clock (watch), triangle-alert (short), cloud-off (offline), clock-history (stale).

## B.7 Illustration and photography

**Illustration:**
- Line art on a 24 grid with a 1.5 px stroke at 1×. Use `ink.1` lines with `brand.kraft` as the only fill, at 100% or 20% tint. No gradients, no isometric, no 3D, no AI generation.
- Subjects: things from the trade (reels, corrugator, flute cross-section, carton stacks, flexo print, Tempo at the factory gate, the accountant's desk with Tally on a monitor). People appear in photographs, not illustrations. No cartoon caricatures of Indian owners and no turbans, tilak or saffron as shorthand for "India".
- The ripple-chain diagram is the house illustration style: rounded rectangles (`radius.md`), `rule.2` outlines, ink text, and blue arrows.

**Photography:**
- Use only real photos of real Peenya units, real owners and the founders, with written permission (a DPDP-aware consent form). No stock, no handshakes, no laptops-in-a-café.
- Natural light, eye level, at work: hands on board, the corrugator running, the owner at his desk with his phone. Use a slight warm grade toward paper and do not crush blacks.
- One person or action per frame. Leave a third of the frame for type on site heroes.
- Always caption with the owner's name, unit and area ("Ramesh K., carton unit, Peenya 2nd Stage"). Use a caption only with consent, otherwise use an anonymised machine shot.
- File budget: hero ≤120 KB AVIF/WebP at 1280 w, with explicit `width` and `height` set.

## B.8 Motion tokens and the ripple-chain signature

**Tokens:**
| Token | Value | Use |
|---|---|---|
| `dur.instant` | 80 ms | press feedback |
| `dur.fast` | 140 ms | hover, toggles, colour change |
| `dur.base` | 200 ms | sheets in, status change, list reorder |
| `dur.slow` | 280 ms | page-level and the largest single transition (hard ceiling for any one transition) |
| `ease.out` | `cubic-bezier(0.2, 0, 0, 1)` | entering |
| `ease.in` | `cubic-bezier(0.4, 0, 1, 1)` | exiting (use 0.75× duration) |
| `ease.inOut` | `cubic-bezier(0.4, 0, 0.2, 1)` | moving on screen |
| `chain.step` | 200 ms | each chain node |
| `chain.connector` | 160 ms | each arrow draw |
| `chain.stagger` | 120 ms | offset between steps |

Rules: animate `transform` and `opacity` only (plus `stroke-dashoffset` for the chain). Never `transition: all`. Nothing loops except the deck/site video export. Nothing pulses. Do not animate keyboard or frequent actions (typing, tab switching).

**Ripple chain spec:**
- **Anatomy:** 2 to 5 nodes in a horizontal row (vertical on mobile under 600 px), with connector arrows between them. Each node holds an icon, a short line, and an amount or date, e.g.:
  `[◔ Kaveri pays late · ₹1,45,000, 12 days] → [Kraft not bought · 3.2 t reel, Thu] → [SO-0112 slips · 2 days] → [▲ Limit crossed · Mon 18 Jan · short ₹1,39,550]`
- **Colour:** the first node uses `status.watch` (the cause), the middle nodes are neutral (`ink.2` outline), and the last node uses `status.short` only if it is a real shortfall. Arrows use `brand.blue`.
- **Sequence:** node 1 enters with opacity 0→1 and translateY 8→0 px over 200 ms `ease.out`. At +120 ms, connector 1 draws (`stroke-dashoffset` length→0, 160 ms, `ease.inOut`). At +120 ms node 2 enters, and so on. A 4-node chain completes in ≈ 1.0 s. No single transition exceeds 280 ms.
- **Triggers:** plays once when the chain first scrolls into view each day (IntersectionObserver at 50%). A "Replay" text button is available. Never autoplay on repeat visits within the same day.
- **Interaction:** tapping a node opens that cause's detail (the invoice, the purchase order, the sales order, the limit). The chain is the navigation into "See why".
- **Reduced motion** (`prefers-reduced-motion: reduce`, or the in-app "Reduce motion" toggle): render the final state immediately, with nodes numbered 1→4 so the order is still explicit.
- **Implementation:** inline SVG plus CSS keyframes. ≤4 KB including styles, no JS animation library, and no Lottie. Delays are applied through `--i` custom properties.
- **Exports:** the same component renders in a headless browser to MP4/GIF for the deck (1920 × 1080, 2 s, last frame held) and to a static PNG for the WhatsApp image card.

## B.9 App information architecture (5 destinations maximum)

Bottom bar on mobile, left rail on desktop. Each item has an icon plus a label in the user's language.
1. **Today** (ಇಂದು / आज): verdict, up to 3 moves, the week, the limit.
2. **Collect & Pay** (Khata): receivables and payables, reminders, the MSMED 45-day clock, promises.
3. **Orders & Stock**: sales orders, production plan, kraft and reel stock, material shortfalls (merges today's Orders and Inventory).
4. **Bank & CA**: drawing power, stock statement, CC limit usage, monthly pack to share or print (merges Book and creates the printable surface v0 calls for).
5. **Ask Munim**: voice and text questions, answered from the engine with provenance.

Removed from primary navigation: **Engine** (reached through "See why" or any chain node, and listed under Settings › Advanced on desktop), **Settings** (avatar menu in the header), and the **command palette** (desktop power-user shortcut `/` only, never shown in the header for owners).
The developer status bar is hidden unless `?debug=1` or the user role is founder. The "Day 0 of 90" simulation label appears only in demo mode, as a clearly labelled "Demo data" ribbon.

## B.10 Today screen redesign spec (mobile 360 × 800 first)

Top to bottom:
1. **Header (56 px):** business name (h3, truncates at 1 line), a subline "Updated 09:10 from Tally" (caption, `ink.3`), and the language switch `ಕ / हि / En` as a 3-segment control (48 px targets). There is no bell badge count. Alerts live in the verdict.
2. **Verdict card** (`bg.surface`, `radius.md`, padding 16). Status chip (icon + word) above a 22 px `verdict` sentence, written as a template with real numbers:
   - all-clear: "✓ Safe this week. You can pay everything due till Mon 22 Dec."
   - watch: "◔ Watch. Cash is tight on Fri 18 Dec. ₹38,000 to pay, ₹22,000 in hand."
   - short: "▲ Short on Mon 18 Jan by ₹1,39,550 unless Kaveri Boutique pays ₹1,45,000." (the demo must use a box-trade buyer)
   - Link: "See why ›" expands the ripple chain inline (§B.8).
   - The sentence ships in Kannada and Hindi from day one, written by a native speaker. It is never machine-translated at runtime.
3. **Do today:** at most 3 move cards. Each card has a verb-first title ("Ask Kaveri for ₹1,45,000"), the reason (caption), and **one** primary full-width button ("Send reminder on WhatsApp"), plus a secondary text link ("Call", "Later"). After the action, the card collapses to a confirmation line ("Reminder sent 10:42 · next nudge Thu") with a 200 ms height/opacity transition, and the verdict re-runs.
4. **This week strip:** 7 day-columns, horizontally scrollable, with today pinned. Each day shows In and Out amounts in exact rupees (`money` style, tabular). Tapping a day opens a bottom sheet listing what is due. There is no hover dependence, and the amounts are never abbreviated.
5. **Limit card:** "CC limit: ₹1,24,50,000 used of ₹1,50,00,000 (83%)". Below it, a horizontal bar that is neutral under 80%, watch from 80 to 95%, and short above 95%, with a tick for drawing power ("Drawing power ₹1,32,00,000 as per Nov stock statement").
6. **Provenance footer** (caption): "Numbers from your Tally export 15 Dec 09:10 and 3 entries you added. [See the sums]". This replaces the run hash.

**States to design (all 6 are required before shipping):** all-clear, watch, short, **stale** (data older than 24 h: the verdict is greyed and shows "Last updated Fri. Import from Tally to see today."), **empty/first day** (a 3-step setup: connect Tally export, add bank limit, add WhatsApp number, with a human help line), and **offline** (show the last verdict with an "Offline, showing 09:10" tag).
**Performance:** ≤100 KB gz JS for Today, LCP <2.5 s on a Moto G-class phone over Fast 4G, verdict text server-rendered in the first HTML.
**WhatsApp morning message** (the real primary surface) mirrors items 2, 3 and 6: the verdict sentence, up to 3 moves as numbered lines with links, and the "updated from Tally" line. Sent at 8:30 in the owner's language, in the format of an approved template.

## B.11 Marketing site information architecture

Language switch: top-right of the sticky header, shown as `ಕನ್ನಡ · हिन्दी · English` in each language's own script, with the current one bold. The choice persists in a cookie and the URL (`/kn/`, `/hi/`, `/`). On first visit, a single dismissible line under the header reads "ಈ ಪುಟವನ್ನು ಕನ್ನಡದಲ್ಲಿ ಓದಿ" when the browser language or Karnataka geo suggests it. There is no full-screen language gate.

Sections in order, with the headline copy for each (plain English; Kannada and Hindi versions written by a native speaker):
1. **Header:** mark plus name · How it works · For your CA · Pricing · language switch · "Try it free" (one CTA).
2. **Hero:** "Know on Monday if cash will run short this month." Sub: "Built for corrugated box makers. One message on WhatsApp each morning: whom to chase, what to buy, and whether your CC limit holds." CTA: "Get your first morning message" (phone number field plus button). Visual: a phone showing the WhatsApp morning message and a real Peenya unit photo behind.
3. **The ripple chain** (animated, §B.8): "One late payment does not stay one problem." The 4-node chain with box-trade data. Caption: "Ripple sees the chain before it reaches your bank limit."
4. **What you get each morning** (3 columns): "Whom to chase today" · "What to buy and when" · "Will your limit hold" with a one-line explanation each and a small product crop.
5. **In your language:** "Speaks Kannada, Hindi and English, like your munim." Shows the same verdict in 3 scripts side by side.
6. **For your CA and bank manager:** "Numbers your CA can check and your banker can sign." Shows the stock statement and drawing-power printout. "Reads your Tally export. Changes nothing in your books."
7. **How it starts** (3 steps): "Send your Tally export. We set it up with you in 30 minutes. Your first message comes tomorrow at 8:30." Name the humans who do onboarding, with their photos.
8. **Proof:** "Box makers in Peenya using it." Real pilot quotes only, with name, unit and permission. If there are none yet, show "Pilots running with N units in Peenya and Bommasandra" and no fake logos.
9. **Pricing:** "One price. No contract." A single plan with a monthly ₹ amount and "first month free".
10. **Trust and data:** "Your books stay yours." A plain-language DPDP notice: what is read, where it is stored, how to delete it. No dark patterns.
11. **FAQ** (6 questions maximum): Do I need to change from Tally? Who sees my data? What if the forecast is wrong? Does it send messages without me? What does it cost? Can my accountant use it?
12. **Footer:** company, contact on WhatsApp, privacy, terms, language switch repeated, and the line "Made in Bengaluru for box makers".
Investor-facing content does not go on the owner site. Use a separate unlinked `/about` page (team, why now, contact) for judges.
Budget: ≤170 KB gz JS, one font file per language, LCP <2.5 s on a Moto G over Fast 4G, chain animation in CSS.

## B.12 Voice in one line per surface
- **Owner:** munim voice. Rupees and dates, verb first, never "AI-powered", never "act now".
- **CA/banker:** document voice. Headed, dated, sourced, printable on A4 in black and white.
- **Investor:** declarative claims with numbers, and the source under each number.

## B.13 Pitch deck template rules (Canva)

**Canvas:** 16:9, 1920 × 1080. Canva brand kit: Anek Latin (check that it is in Canva's font list; if not, upload it with Canva Pro, or fall back to *Inter* and never mix the two), plus the colours below as brand colours.
**Grid:** 12 columns, 96 px outer margins, 24 px gutters. Title zone at top: y 96 to 260. Content zone: y 300 to 984. Footer at y 1020: slide number and the "Ripple (working name)" wordmark at 20 px, `ink.3`.
**Type sizes:**
- Slide title (the conclusion): 56 px, Anek SemiBold 600, `ink.1`, left-aligned, at most 2 lines and ≤12 words. It is written as a claim: "1 late payment stops a box line for 3 days", not "Problem".
- Big number: 160 to 200 px SemiBold, tabular, with a 32 px label under it.
- Body: 32 px Regular, ≤25 words per slide. Minimum 24 px for anything a judge must read.
- Source line: 18 px `ink.3` under the evidence ("Source: interviews with 14 Peenya units, Dec 2026").
**Colour use:** paper `#FAF7F2` background on every slide (a single `#1C1B19` ink slide is allowed for the opening or closing). Text in `ink.1`. **Blue `#2741A6` marks only the one thing per slide you want remembered** (one number, one bar, one word). Kraft `#B07A45` is used only for the trade illustration and the logo strip. Red appears only in the ripple chain's last node. No gradients, no stock photos, no transitions except "none", no slide-in animations.
**Charts:** flat 2D, no gridlines (or `rule.1` at most), axis labels at 20 px in `ink.3`, the key series in blue and all others in `#CFC6B8` (1.58:1 on paper, so it must never be the only carrier of data), values labelled directly on the bars (no legend), Indian grouping for owner metrics and ₹ Cr for market sizing. The caption-conclusion goes above the chart.
**Showing product:** never a raw full screenshot. Use (a) a phone frame with the WhatsApp morning message, recreated cleanly with real box-trade numbers, or (b) the Today verdict card cropped to the sentence plus one button, or (c) the ripple chain as a native Canva diagram (4 rounded rectangles with arrows) or the exported 2 s MP4. Engine graphs appear in backup slides only, captioned "What the engine checks".
**Photos:** real founders and real units only, full-bleed on at most 2 slides, with a caption.
**Never:** simulated persona quotes, AI-generated images, "no competitors", logos of firms you have not worked with, or a table of contents.

**Conceptiō (10 slides):**
1. Title: name (working), one-line "Cash and production decisions for corrugated box makers", founders, photo of a unit.
2. Problem as a ripple chain: "One late payment stops a box line and breaks the CC limit."
3. Who and how many: the owner (photo + 3 facts), with a bottom-up count of units in Bengaluru, Karnataka and India.
4. Today they use: Tally plus WhatsApp plus memory. Comparison table, ≤5 rows, vs Tally, Khatabook, CredFlow, a CA.
5. Product: the WhatsApp morning message in a phone frame. "One message at 8:30. Three moves."
6. How it works: Tally export → engine → verdict → owner sends reminder. 4 boxes, plus "What is a model, what is arithmetic".
7. Proof: pilots, interviews, one quote with permission, one number.
8. Business model: per-unit monthly price, then embedded finance later (CC drawdown, TReDS, invoice finance referral). Show a revenue-per-customer bar.
9. Why now and why us: GST and e-invoicing data, MSMED 45-day rule, WhatsApp ubiquity. Founders' unfair access to Peenya.
10. Ask and next 90 days: what you want from the jury, and 3 milestones with dates.

**Pitch Tank R2 (8 to 10 slides):** use slides 1, 2, 5, 7, 8 and 10 from the list above as the core. Add "Market: bottom-up" (slide 3 condensed) and "Risks we see and how we handle them" (Khosla-style). Optionally add "Competition" and "Team" if 10 are allowed. Put backup slides after the end slide: engine detail, unit economics, data privacy, translation process.

---

## C. Top 5 changes, in priority order (combined team)
1. **Re-seed all demo data as a corrugated box unit**, then re-shoot every screen for site and deck. This blocks everything else (E1).
2. **Apply light "Ledger" tokens with the v1 AA fixes** (watch `#9A5B00`, caption `#6B655C`, night border `#7A7368`), drop monospace for owners, fix the login, and remove the developer status bar from owner views.
3. **Today rebuild plus 5-destination IA:** verdict first, ≤3 moves, 6 states, exact rupees, a closed action loop, and Kannada first among the Indic languages.
4. **Name decision path:** "Ripple (working name)" through February, an IP India search on 3 candidates (Nadi, Ply, Hundi), then the flute mark adopted under the chosen name.
5. **Ripple-chain component:** one SVG/CSS build reused across Today, the site hero, the deck problem slide (as MP4) and the WhatsApp image card. Reduced-motion is handled.

## D. Notes for the founders
- Contrast ratios above were computed with the WCAG 2.x formula for this file. The login-screen ratio (~1.3:1) is an estimate from the screenshot, not a measurement.
- Trademark statements are reasoning only. Get a real search done.
- Whether Anek supports `tnum`, and whether Anek is available in Canva, are both **unverified**. Check both before building.
