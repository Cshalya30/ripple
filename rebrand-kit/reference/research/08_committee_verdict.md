# 08 — Brand committee verdict: three grainy-gradient directions for Ripple (17 Dec 2026)

> **SIMULATION DISCLAIMER.** Every committee seat below is marked **(sim)**. Each is a simulated lens that Claude wrote from public frameworks, the research in files 04-07 and the persona rules in `personas/00_PERSONA_FRAMEWORK.md`. **No real person, firm, bank, CA or investor has seen Ripple, scored it or endorsed it.** Never quote a seat as a real person's opinion: not in a deck, not on the site, not to judges. The scores are structured judgement, not user research. Before the final decision, run the cheap tests in `06` §6: the unbranded asset test, the 0.5 s glance test, the trust A/B with 5 CAs and 2 bank officers, and the one-colour print test.

**Inputs read:** `04_three_tone_palettes.md` (5 palettes), `05_visual_effects.md` (catalogue, top 6, recipes A-C), `06_brand_science_primer.md` (§1.1 distinctive assets, §1.7 type, §3 Indian visual culture, §4 scorecard, §6 tests), `07_pitch_deck_playbook.md` §(e), `00_PERSONA_FRAMEWORK.md`.

**Founder brief carried in:** no flat palettes. The founder wants visuals with effects, especially **grainy gradients where 2-3 colours blend**. The website rebrand comes first, then the deck.

**Hard rules carried in from 05/06/07 (no seat could vote these away):**
- **One effect per surface.**
- **Never put an effect behind numbers, charts, tables, body text or app data screens.**
- No green-to-purple gradient.
- Static grain tile only, no live `filter:` on large areas, and no WebGL on first load.
- The SIGNATURE colour is never used as text on the light ground.
- Red is kept for "money short" status only.

---

## 1. The 20 candidate directions

Palette codes come from `04`: **P1** RuPay Lineage (#1F2A6B / #EF8A3C / #FBF6EE), **P2** Monsoon Marigold (#23389C / #F5B82E / #FAF7F2), **P3** Aqua Splash (#0E3B43 / #4FC3B5 / #F4F8F6), **P4** Kraft Noir (#151412 / #C8894B / #F6F1E9), **P5** Teal & Tangerine (#0B3A47 / #F7A04A / #F7F1E6). "Tuned" means a 4th gradient tint or a swapped hue was added.

| # | Name | Palette | Primary effect (from 05) | Signature device | One line |
|---|---|---|---|---|---|
| C01 | **Saffron Ledger** | P1 + cobalt tint #3E56B8 | Grainy 3-colour gradient (navy, cobalt bloom, saffron glow) | Guilloche rosette (banknote) with a flute-scalloped edge | A rupee-note-grade seal on a dusk sky: money you can sign off on. |
| C02 | Marigold Monsoon | P2 | Grainy indigo→marigold gradient | Plain concentric ripple rings | The founder's template, warm and bright, but it sits close to Flipkart blue/yellow. |
| C03 | Aqua Splash Rings | P3 | Grainy aqua→teal gradient | Concentric water rings | Literal water for "ripple", on Pantone 2027's aqua. |
| C04 | Kraft Noir Flute | P4 | Fine-film-grain gradient, black→kraft glow | Flute sine wave turning into ripple rings | Dark and premium, with the corrugated flute becoming a ripple. |
| C05 | **Tide & Tangerine** | P5 + aqua tint #4FC3B5 | Grainy 3-colour gradient (teal, aqua, tangerine) | Flute sine wave → ripple rings (engraved line) | Cool water meets warm board: one late payment spreading through the factory. |
| C06 | Corrugated Dusk | P5 | Gradient seen through a corrugated stripe mask | Flute cross-section profile | The gradient looks like light falling across fluted board. |
| C07 | **Kraft Board** | P4 + umber tint #6B4226 | Grainy gradient with kraft-fibre grain (near-black→umber→kraft) over a kraft-paper ground | Carton-stamp lockup + corrugated cross-section edge | It looks like the trade itself: board, stamp and ink, made premium. |
| C08 | Halftone Mill | P1 | Halftone duotone factory photos (grain secondary) | Flexo-dot ripple | Real Peenya units printed in the way cartons get printed. |
| C09 | Duotone Peenya | P3 | Duotone photography | Ripple rings | Owners' phone photos unified into teal and aqua. |
| C10 | Banknote Engraving | P1 | Line-art engraving as the main effect (grain only, no gradient) | Full guilloche "R" monogram | Stamp-paper and cheque-book seriousness. |
| C11 | Aurora Teal | P3 | Animated aurora orbs | Glowing rings | Calm and atmospheric, in the Linear style. |
| C12 | Liquid Glass Ledger | P2 | Glassmorphism / Liquid Glass | Frosted cards | Apple-adjacent, translucent finance. |
| C13 | Stripe-wave Indigo | P2 | Animated WebGL mesh | Flowing wave | The investor-polish "top tech" look. |
| C14 | Riso Carton | P5 | Risograph misregistration | Flute stamp | Zine-like and warm, a print-shop feel. |
| C15 | Khata Lines | P4 + ledger red rule | Grainy gradient | Khata ledger double rule | The owner's red-bound account book, modernised. |
| C16 | Indigo Kraft | Tuned: #23389C / #C8894B / #FAF7F2 | Grainy indigo→kraft gradient | Flute waves | Blue-orange harmony made of real board brown. |
| C17 | Micrographic Board | P4 | Micro-text texture (flute codes, GSM) | B-flute spec label lockup | It shows the work, like a carton spec sheet. |
| C18 | Saffron Ripple Grain | P1 | Static shader frame (`GrainGradient shape=ripple`, `speed=0`) | Ripple-flute mark | Grain shaped as a ripple, in navy and saffron. |
| C19 | Clay Carton 3D | P5 | Pre-rendered clay 3D boxes | 3D box mark | Tactile boxes, rendered. |
| C20 | Tangerine Guilloche | P5 | Grainy gradient | Guilloche woven from flute waves | Banknote trust in water-and-board colours. |

---

## 2. The committee: 15 simulated seats and the criteria each one scored

Scorecard from `06` §4. Weights: k1 Distinctiveness ×3, k2 Fame/learnability ×2, k3 Fluency ×2, k4 Category fit ×2, **k5 Audience fit ×3 (GATE)**, **k6 Trust ×3 (GATE)**, k7 Personality ×1, k8 Memorability ×2, k9 Extensibility ×2, **k10 Accessibility / low-end robustness ×3 (GATE)**, k11 Bilingual ×2, k12 Production cost ×1, k13 Cliché risk ×2 (5 = low risk), k14 Ownability ×1, k15 Pitch impact ×2. The weights total 31, so the maximum is **155**.

| Seat | Who (all simulated) | Criteria scored | Lens in one line |
|---|---|---|---|
| S1 | Box-maker owner, Peenya, 54 (sim) | k5, k6, k4, k8 | "Is this my world? Would I show it to my accountant?" |
| S2 | Chartered Accountant, 40 SME clients (sim) | k6, k10, k9 | Will the PDF photocopy cleanly? Do the numbers dominate? |
| S3 | Bank branch credit manager (sim) | k6, k9, k3 | Boring, printable and consistent is what earns trust. |
| S4 | Brand scientist, Ehrenberg-Bass school (sim) | k1, k2, k8, k14, k13 | Fame × uniqueness. Meaning-led cues (rings, ₹) are weak. |
| S5 | Identity designer, Pentagram tradition (sim) | k1, k3, k8, k9, k7 | Does the idea survive at 16 px and on a carton? |
| S6 | Indian type and vernacular designer (sim) | k11, k5, k4, k7 | Script parity, trade-native vernacular rather than tourist India. |
| S7 | Motion designer (sim) | k7, k15, k10, k13 | Purposeful motion under 300 ms, and reduced motion is the brand. |
| S8 | Front-end performance engineer (sim) | k10, k12, k9 | ≤30 KB of effect, no WebGL first load, ₹10k Android on 4G. |
| S9 | Accessibility specialist (sim) | k10, k3, k11 | Contrast at the lightest pixel under text, sunlight, colour-blindness. |
| S10 | Indian fintech brand lead, Zerodha/Groww restraint (sim) | k6, k13, k5, k1 | Trust through what you leave out. |
| S11 | CRED-style premium brand lead (sim) | k15, k1, k7, k2 | Craft and attitude, and does it look expensive? |
| S12 | Early-stage Indian VC (sim) | k15, k4, k1, k12 | Does the identity make the customer visible and look investable? |
| S13 | E-Cell student juror (sim) | k15, k8, k2 | Will I remember it after 12 pitches? |
| S14 | Deck designer, YC "legible, simple, obvious" (sim) | k15, k9, k3, k12 | Does it survive Canva, a PDF export and a phone screen? |
| S15 | Cultural / semiotics critic (sim) | k1, k4, k13, k5, k14 | What does the sign mean, and to whom does it belong already? |

Every criterion was scored by 2-6 seats. **How the numbers were produced:**
1. Each candidate got a base 1-5 profile per criterion, drawn from the evidence in 04/05/06, e.g. the cliché and performance columns in `05` §3 and the "ripple rings = category code" warning in `06` §1.1.
2. Each seat then applied its own lens adjustments, e.g. the owner was +1 on kraft/carton candidates for audience fit, and the performance engineer was −1 on animated or blurred effects for accessibility.
3. The aggregate is the mean of the seats' scores per criterion × the weight.
4. **Gate rule (strict, per `06` §4): any single seat scoring 1 on k5, k6 or k10 rejects the direction.**

The calculation is deterministic and can be re-run.

### 2.1 Seat × candidate matrix (each cell = that seat's scores in the order of its criteria in the header)

| Cand | S1 (5,6,4,8) | S2 (6,10,9) | S3 (6,9,3) | S4 (1,2,8,14,13) | S5 (1,3,8,9,7) | S6 (11,5,4,7) | S7 (7,15,10,13) | S8 (10,12,9) | S9 (10,3,11) | S10 (6,13,5,1) | S11 (15,1,7,2) | S12 (15,4,1,12) | S13 (15,8,2) | S14 (15,9,3,12) | S15 (1,4,13,5,14) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C01 | 4·5·3·4 | 5·4·4 | 5·4·4 | 3·4·4·3·4 | 3·4·4·4·4 | 4·4·3·4 | 4·4·4·4 | 4·4·4 | 4·4·4 | 5·4·4·3 | 4·3·4·4 | 4·3·3·4 | 4·4·4 | 4·4·4·4 | 3·3·4·4·3 |
| C02 | 4·4·2·3 | 4·4·4 | 4·4·4 | 1·3·3·1·2 | 1·4·3·4·3 | 4·4·2·3 | 3·3·4·2 | 4·5·4 | 4·4·4 | 4·2·4·1 | 3·1·3·3 | 3·2·1·5 | 3·3·3 | 3·4·4·5 | 1·2·2·4·1 |
| C03 | 3·4·2·3 | 4·4·4 | 4·4·4 | 1·3·3·1·2 | 1·4·3·4·3 | 4·3·2·3 | 3·3·4·2 | 4·5·4 | 4·4·4 | 4·2·3·1 | 3·1·3·3 | 3·2·1·5 | 3·3·3 | 3·4·4·5 | 1·2·2·3·1 |
| C04 | 5·4·5·4 | 4·4·4 | 4·4·4 | 4·4·4·4·4 | 4·4·5·4·4 | 4·4·5·4 | 4·5·4·4 | 4·4·4 | 4·4·4 | 4·4·4·4 | 5·4·4·4 | 4·5·4·4 | 4·4·4 | 4·4·4·4 | 4·5·4·4·4 |
| C05 | 4·4·4·4 | 4·4·4 | 4·4·4 | 4·4·4·4·3 | 4·4·5·4·4 | 4·4·4·4 | 4·5·4·3 | 4·4·4 | 4·4·4 | 4·3·4·4 | 4·4·4·4 | 5·4·4·4 | 5·4·4 | 5·4·4·4 | 4·4·3·4·4 |
| C06 | 5·4·5·4 | 4·3·3 | 4·3·3 | 4·3·4·4·4 | 4·2·4·3·4 | 4·4·5·4 | 4·4·3·4 | 3·3·3 | 2·3·4 | 4·4·4·4 | 4·4·4·3 | 4·5·4·3 | 4·4·3 | 4·3·2·3 | 4·5·4·4·4 |
| C07 | 5·4·5·5 | 4·4·5 | 4·5·4 | 5·4·5·5·4 | 4·4·5·5·4 | 4·5·5·4 | 4·3·4·4 | 4·5·5 | 4·4·4 | 5·4·5·4 | 2·4·4·4 | 3·5·4·5 | 3·5·4 | 3·5·4·5 | 4·5·4·5·5 |
| C08 | 5·4·5·3 | 4·3·4 | 4·4·3 | 4·3·3·4·4 | 4·3·3·4·4 | 4·4·5·4 | 4·4·3·4 | 3·3·4 | 3·3·4 | 4·4·4·4 | 4·4·4·3 | 4·5·4·3 | 4·3·3 | 4·4·3·3 | 4·5·4·4·4 |
| C09 | 4·4·4·3 | 4·4·4 | 4·4·4 | 1·3·3·1·3 | 2·4·3·4·3 | 4·4·4·3 | 3·4·4·3 | 4·4·4 | 4·4·4 | 4·3·4·2 | 4·2·3·3 | 4·4·2·4 | 4·3·3 | 4·4·4·4 | 1·4·3·4·2 |
| C10 | 4·5·3·3 | 5·4·5 | 5·5·3 | 4·3·3·4·4 | 4·2·3·5·4 | 4·4·3·4 | 4·3·4·4 | 4·4·5 | 4·3·4 | 5·4·4·4 | 3·4·4·3 | 2·3·4·4 | 2·3·3 | 3·5·3·4 | 4·3·4·4·4 |
| C11 | 1·2·2·2 | 3·2·2 | 2·2·3 | 1·2·2·1·1 | 1·3·2·2·2 | 3·1·2·2 | 2·3·1·1 | 1·3·2 | 2·3·3 | 2·1·2·1 | 3·1·2·2 | 3·2·1·3 | 4·2·2 | 3·2·3·3 | 1·2·1·2·1 |
| C12 | 1·1·2·2 | 2·1·2 | 2·2·2 | 1·2·2·1·1 | 1·2·2·2·2 | 3·1·2·2 | 2·3·1·1 | 1·3·2 | 1·2·3 | 2·1·2·1 | 3·1·2·2 | 3·2·1·3 | 3·2·2 | 3·2·2·3 | 1·2·1·2·1 |
| C13 | 2·2·2·2 | 3·2·2 | 2·2·3 | 1·2·2·1·1 | 1·3·2·2·3 | 3·2·2·3 | 3·5·1·1 | 1·2·2 | 2·3·3 | 2·1·3·1 | 4·1·3·2 | 4·2·1·2 | 5·2·2 | 4·2·3·2 | 1·2·1·3·1 |
| C14 | 2·1·4·3 | 1·3·3 | 2·3·3 | 4·3·3·3·3 | 4·3·3·3·3 | 3·3·4·4 | 3·4·3·3 | 3·4·3 | 3·3·3 | 2·3·3·4 | 4·4·3·3 | 4·4·4·4 | 4·3·3 | 4·3·3·4 | 4·4·3·3·3 |
| C15 | 5·4·5·4 | 4·4·4 | 4·4·4 | 2·4·4·1·4 | 2·4·4·4·4 | 4·5·4·4 | 4·3·4·4 | 4·5·4 | 4·4·4 | 4·4·5·2 | 3·2·4·4 | 3·4·2·5 | 3·4·4 | 3·4·4·5 | 2·4·4·5·1 |
| C16 | 4·4·4·4 | 4·4·4 | 4·4·4 | 3·4·4·4·4 | 3·4·4·4·4 | 4·4·4·4 | 4·4·4·4 | 4·4·4 | 4·4·4 | 4·4·4·3 | 4·3·4·4 | 4·4·3·4 | 4·4·4 | 4·4·4·4 | 3·4·4·4·4 |
| C17 | 5·4·5·2 | 4·3·4 | 4·4·2 | 4·2·2·4·4 | 4·2·2·4·3 | 4·4·5·3 | 3·3·3·4 | 3·4·4 | 3·1·4 | 4·4·4·4 | 2·4·3·2 | 3·5·4·4 | 2·2·2 | 3·4·2·4 | 4·5·4·4·4 |
| C18 | 4·4·3·4 | 4·4·4 | 4·4·4 | 1·4·4·1·3 | 2·4·4·4·4 | 4·4·3·4 | 4·5·4·3 | 4·4·4 | 4·4·4 | 4·3·4·2 | 4·2·4·4 | 4·3·2·4 | 4·4·4 | 4·4·4·4 | 1·3·3·4·2 |
| C19 | 2·2·5·4 | 3·3·2 | 2·2·3 | 2·3·4·2·2 | 2·3·4·2·3 | 4·3·5·3 | 3·4·3·2 | 3·1·2 | 3·3·4 | 2·2·3·2 | 5·2·3·3 | 4·5·2·2 | 5·4·3 | 4·2·3·2 | 2·5·2·2·2 |
| C20 | 4·5·4·3 | 5·4·4 | 5·4·3 | 4·3·3·4·4 | 4·3·3·4·4 | 4·4·4·4 | 4·4·4·4 | 4·4·4 | 4·3·4 | 5·4·4·4 | 4·4·4·3 | 4·4·4·4 | 4·3·3 | 4·4·3·4 | 4·4·4·4·4 |

### 2.2 Aggregated criterion means and weighted totals (/155; gates applied)

| Cand | Name | k1×3 | k2×2 | k3×2 | k4×2 | k5×3 | k6×3 | k7×1 | k8×2 | k9×2 | k10×3 | k11×2 | k12×1 | k13×2 | k14×1 | k15×2 | /155 | Gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C01 | Saffron Ledger | 3.0 | 4.0 | 4.0 | 3.0 | 4.0 | 5.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 3.0 | 4.0 | **121.0** | pass |
| C02 | Marigold Monsoon | 1.0 | 3.0 | 4.0 | 2.0 | 4.0 | 4.0 | 3.0 | 3.0 | 4.0 | 4.0 | 4.0 | 5.0 | 2.0 | 1.0 | 3.0 | **98.0** | pass |
| C03 | Aqua Splash Rings | 1.0 | 3.0 | 4.0 | 2.0 | 3.0 | 4.0 | 3.0 | 3.0 | 4.0 | 4.0 | 4.0 | 5.0 | 2.0 | 1.0 | 3.0 | **95.0** | pass |
| C04 | Kraft Noir Flute | 4.0 | 4.0 | 4.0 | 5.0 | 4.2 | 4.0 | 4.0 | 4.2 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.4 | **128.1** | pass |
| C05 | Tide & Tangerine | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.2 | 4.0 | 4.0 | 4.0 | 4.0 | 3.0 | 4.0 | 4.8 | **124.1** | pass |
| C06 | Corrugated Dusk | 4.0 | 3.0 | 2.5 | 5.0 | 4.2 | 4.0 | 4.0 | 4.0 | 3.0 | 2.8 | 4.0 | 3.0 | 4.0 | 4.0 | 4.0 | **115.0** | pass |
| C07 | Kraft Board | 4.2 | 4.0 | 4.0 | 5.0 | 5.0 | 4.2 | 4.0 | 5.0 | 5.0 | 4.0 | 4.0 | 5.0 | 4.0 | 5.0 | 2.8 | **133.8** | pass |
| C08 | Halftone Mill | 4.0 | 3.0 | 3.0 | 5.0 | 4.2 | 4.0 | 4.0 | 3.0 | 4.0 | 3.0 | 4.0 | 3.0 | 4.0 | 4.0 | 4.0 | **116.8** | pass |
| C09 | Duotone Peenya | 1.7 | 3.0 | 4.0 | 4.0 | 4.0 | 4.0 | 3.0 | 3.0 | 4.0 | 4.0 | 4.0 | 4.0 | 3.0 | 1.5 | 4.0 | **107.5** | pass |
| C10 | Banknote Engraving | 4.0 | 3.0 | 2.8 | 3.0 | 4.0 | 5.0 | 4.0 | 3.0 | 5.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 2.6 | **117.7** | pass |
| C11 | Aurora Teal | 1.0 | 2.0 | 3.0 | 2.0 | 1.5 | 2.2 | 2.0 | 2.0 | 2.0 | 1.5 | 3.0 | 3.0 | 1.0 | 1.0 | 3.2 | **61.1** | REJECT k5: S1,S6; k10: S7,S8 |
| C12 | Liquid Glass Ledger | 1.0 | 2.0 | 2.0 | 2.0 | 1.5 | 1.8 | 2.0 | 2.0 | 2.0 | 1.0 | 3.0 | 3.0 | 1.0 | 1.0 | 3.0 | **55.8** | REJECT k5: S1,S6; k6: S1; k10: S2,S7,S8,S9 |
| C13 | Stripe-wave Indigo | 1.0 | 2.0 | 3.0 | 2.0 | 2.5 | 2.2 | 3.0 | 2.0 | 2.0 | 1.5 | 3.0 | 2.0 | 1.0 | 1.0 | 4.4 | **66.5** | REJECT k10: S7,S8 |
| C14 | Riso Carton | 4.0 | 3.0 | 3.0 | 4.0 | 2.8 | 1.5 | 3.2 | 3.0 | 3.0 | 3.0 | 3.0 | 4.0 | 3.0 | 3.0 | 4.0 | **96.0** | REJECT k6: S1,S2 |
| C15 | Khata Lines | 2.0 | 4.0 | 4.0 | 4.2 | 5.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 5.0 | 4.0 | 1.0 | 3.0 | **117.5** | pass |
| C16 | Indigo Kraft | 3.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | **121.0** | pass |
| C17 | Micrographic Board | 4.0 | 2.0 | 1.8 | 5.0 | 4.2 | 4.0 | 3.0 | 2.0 | 4.0 | 3.0 | 4.0 | 4.0 | 4.0 | 4.0 | 2.6 | **107.5** | pass |
| C18 | Saffron Ripple Grain | 1.7 | 4.0 | 4.0 | 3.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 3.0 | 1.5 | 4.2 | **110.9** | pass |
| C19 | Clay Carton 3D | 2.0 | 3.0 | 3.0 | 5.0 | 2.5 | 2.2 | 3.0 | 4.0 | 2.0 | 3.0 | 4.0 | 1.7 | 2.0 | 2.0 | 4.4 | **90.7** | pass |
| C20 | Tangerine Guilloche | 4.0 | 3.0 | 3.0 | 4.0 | 4.0 | 5.0 | 4.0 | 3.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | 4.0 | **121.0** | pass |

**Ranking (gate-passing only):** C07 Kraft Board 133.8 · C04 Kraft Noir Flute 128.1 · C05 Tide & Tangerine 124.1 · C01 Saffron Ledger 121.0 · C16 Indigo Kraft 121.0 · C20 Tangerine Guilloche 121.0 · C10 Banknote Engraving 117.7 · C15 Khata Lines 117.5 · C08 Halftone Mill 116.8 · C06 Corrugated Dusk 115.0 · C18 Saffron Ripple Grain 110.9 · C09 Duotone Peenya 107.5 · C17 Micrographic Board 107.5 · C02 Marigold Monsoon 98.0 · C03 Aqua Splash Rings 95.0 · C19 Clay Carton 3D 90.7.

---

## 3. Elimination rounds

**Round 1: gates (k5 audience, k6 trust, k10 accessibility; one seat's 1 rejects).** Four out.
- **C12 Liquid Glass Ledger.** k10 got 1s from the CA, motion, performance and accessibility seats, k5 got 1s from the owner and the vernacular designer, and k6 got a 1 from the owner. The reasons are glass contrast as low as 1.5:1 (Infinum, via 05) and backdrop-filter jank.
- **C11 Aurora Teal.** k5 got 1s from the owner and the vernacular designer ("a startup's screensaver, not my trade"). k10 got 1s from the motion and performance seats (large animated blur on a budget GPU).
- **C13 Stripe-wave Indigo.** k10 got 1s from the motion and performance seats: animated WebGL on first load breaks the ≤30 KB / no-WebGL budget, and it is the "Stripe clone" cliché.
- **C14 Riso Carton.** k6 got 1s from the owner and the CA: misregistration on numbers "looks like a printing error on my statement".

**Round 2: distinctiveness floor (k1 mean below 2.5; k1 is the heaviest non-gate criterion, ×3).** Six out.
- **C02, C03, C09 and C18** all rest on plain concentric ripple rings or water. `06` §1.1 names these as the category code that leans on meaning. The brand scientist and semiotics seats scored k1 = 1. C02 also sits next to Flipkart's blue and yellow.
- **C15 Khata Lines.** The "khata" ledger belongs to Khatabook in this category. k14 = 1 from the brand scientist and the semiotics critic.
- **C19 Clay Carton 3D.** CRED owns the Indian neo-3D lane. It is heavy, scored only 2 on k5 from the semiotics critic, and has the lowest production-cost score.

**Round 3: fluency and craft floor (k3 below 3.0, or total below 117).** Four out.
- **C17 Micrographic Board.** k3 1.8: micro-text turns to mush at 48 px and on WhatsApp thumbnails.
- **C06 Corrugated Dusk.** k3 2.5, k10 2.8: striped gradient masks behind headlines fail at the lightest pixel.
- **C10 Banknote Engraving.** k3 2.8: an all-line system aliases below about 1.25 px. It also lacks the gradient the founder asked for, so it scored low on pitch (2.6).
- **C08 Halftone Mill.** 116.8: moiré on scaled screens, and it needs a photo shoot before it exists.
- The parts worth keeping move on: **halftone** becomes the photo treatment in all finals, and **engraving** goes into C01.

**Round 4: "three different ideas, not three shades."** Six survivors fell into three idea clusters. The committee kept the best of each and folded the best parts of the rest into them.

| Cluster | Idea | Survivors | Kept | Folded in / dropped, and why |
|---|---|---|---|---|
| **Material** | "It is made of what my customers make" | C07 133.8, C04 128.1 | **C07 Kraft Board** | C04 shares C07's palette and C05's device, so keeping it would make two finals look alike. Its fine film grain layer goes into C07's hero. |
| **Flow** | "One late payment spreads like a ripple through the factory" | C05 124.1, C16 121.0 | **C05 Tide & Tangerine** | C16's palette is half Kraft Board (kraft) and half Saffron Ledger (blue-orange), so it is a blend of two other finals. |
| **Money** | "A document a bank would accept" | C01 121.0, C20 121.0 (tie) | **C01 Saffron Ledger** | C20 ties but uses C05's palette, so two finals would share colours. Its flute-scalloped guilloche edge goes into C01's seal. |

The three finals differ on each axis. **Colour temperature:** warm-neutral black/kraft, cool teal with a warm accent, and saffron on navy. **Grain character:** paper-fibre grain, fine film grain, and fine grain with an engraved line field. **Device logic:** stamp and board cross-section, wave turning into rings, and banknote rosette. **Story:** material, flow and money.

---

## 4. The three finals

All three share the same system rules: LIGHT ground about 60% / DARK about 30% / SIGNATURE 10% or less. Grainy gradients appear only on **website hero, closing CTA band, deck cover, deck divider and closing slides, social posts/WhatsApp DP, splash/onboarding and empty states**. They **NEVER** appear behind numbers, charts, tables, body text, forms, the app's Today/Collect/Orders/Bank screens, WhatsApp PDF report bodies or stock statements. Status colours (green/amber/red) stay separate and always carry a word.

### Final 1 — Kraft Board (C07) · committee score **133.8 / 155** (rank 1)

- **Colours:** DARK `#151412` near-black · SIGNATURE `#C8894B` kraft · LIGHT `#F6F1E9` off-white · gradient tint `#6B4226` burnt umber. Contrast from `04`: LIGHT on DARK 16.4:1, DARK text on kraft 6.3:1.
- **Effect recipe:**
  - **Gradient:** near-black base. An umber bloom sits mid-left (`radial-gradient(85% 70% at 18% 40% in oklch, #6B4226, transparent 65%)`) and a kraft glow sits bottom-right, covering 25% or less (`radial-gradient(70% 70% at 90% 92% in oklch, #C8894B, transparent 60%)`).
  - **Grain, two layers in one effect:**
    - a 128 px monochrome noise tile at 14-16% soft-light (fine film grain)
    - a 240 px anisotropic fibre tile (`feTurbulence baseFrequency=".035 .9"`, `05` recipe B) at 6-8%, so the dark field reads like dark board under a lamp.
  - Light text sits only over the near-black third.
  - **Where it is used:** web hero, closing CTA band, deck cover/divider/closing, social, splash.
  - **Grounds:** content uses the flat LIGHT ground. A very faint kraft tint `#EFE4D3` is allowed only as a full-bleed band around the "For your CA and bank" section, with no text on the fibre.
- **Signature device:**
  - The **corrugated cross-section edge**: liner line, a row of flute arches, liner line. It is used as a section edge and divider (`05` `.r-flute`).
  - The **carton-stamp lockup**: a double-rule rectangle in one ink, holding labels like "WEEKLY CASH · 18 JAN" in the register of "THIS SIDE UP".
  - Both work as one-colour flexo or rubber stamp.
- **Logo mark idea:** "the board glyph". A rounded square containing a single-wall board cross-section (top liner, three flute arches, bottom liner). The third arch is filled kraft, for "the one that moved". The wordmark "Ripple" sits beside it. A child can sketch it: "a brown box with three bumps".
- **Type:** **Anek Latin + Anek Kannada** (Ek Type, OFL, one superfamily, matched weights; the width axis gives condensed stamp lockups). Add IBM Plex Mono only inside stamp labels. **Check that Anek has tabular figures (`tnum`) before using it for app numbers;** if it does not, use Noto Sans with `tnum` for data.
- **What it says:** "We are part of your trade, not a tourist in it." It is descriptive (Luffarelli: helps new brands), true to the material (it answers Goodspeed's "fake analogue" charge), and restrained enough for a bank file.
- **Biggest risk:** it reads as rustic, cheap, or an eco-D2C packaging brand. It had the lowest pitch score of the finals (k15 2.8).
- **Mitigation:**
  - Near-black dominates.
  - Kraft is an accent, never a wall of brown.
  - Swiss-tight type on LIGHT.
  - The fine-grain dark hero gives the investor-facing "effect".
  - Real Peenya photos in halftone duotone (near-black + kraft) put the customer on stage.
- **Dissent:**
  - **CRED-style lead (sim):** k15 = 2, "It looks like a box company, not a fintech." The VC, E-Cell juror and deck designer (sim) all scored pitch impact 3.
  - Seats in favour: the owner (k5 5, k4 5) and the brand scientist (k1 5, k14 5): "the only asset here no Indian fintech could plausibly use".

### Final 2 — Tide & Tangerine (C05) · committee score **124.1 / 155** (rank 2 of finals)

- **Colours:** DARK `#0B3A47` deep teal · SIGNATURE `#F7A04A` tangerine · LIGHT `#F7F1E6` sand · gradient tint `#4FC3B5` aqua. Contrast: LIGHT on DARK 11.4:1, DARK text on tangerine 5.9:1.
- **Effect recipe** (this is `05` recipe A with the tangerine swap):
  - **Gradient:** deep-teal base. An aqua bloom sits top-left (≤30% of area) and a tangerine glow bottom-right (≤25%).
  - **Keep aqua and tangerine apart, with teal between them.** Where they touch directly, oklch interpolation passes through olive.
  - Fine 128 px film-grain tile at 16% soft-light. Raise it to 0.22 if it vanishes on AMOLED.
  - **Where it is used:** web hero, closing CTA, deck cover/divider/closing, social, onboarding.
  - **Motion:** in the hero only, the line device's rings expand once on load (1.1 s, transform/opacity). They stay static under `prefers-reduced-motion` and on devices with `deviceMemory` below 4.
  - **Never:** an endless ambient loop, or anything behind numbers.
- **Signature device:** **flute → ripple**. A corrugated sine wave runs in from the left, and its last crest opens into 3-4 concentric arcs. It uses engraved 1.5 px lines in LIGHT at 25%, with one arc in SIGNATURE. On the site, this same drawing shows the "one late payment → four problems" chain, with labels on the rings.
- **Logo mark idea:** "the wave that becomes a ripple". Two flute crests, then two open arcs, in a single stroke. At 16 px it simplifies to one crest + one arc.
- **Type:** **Hind + Hind Mysuru** (Indian Type Foundry, OFL; Hind Mysuru is the Kannada member). It is calm humanist, with a large x-height. **Check that Hind has tabular figures (`tnum`) before using it for app numbers;** if it does not, use Noto Sans / Noto Sans Kannada for data.
- **What it says:** "Cause and effect, made visible." It is the most "product idea as brand" of the three: the ripple chain is the product. It has the most investor-legible energy (k15 4.8).
- **Biggest risk:** a teal-to-orange glow is a 2026 SaaS gradient and a film-grading cliché (k13 3.0, the lowest of the finals). Rings carry the "category code" warning from `06` §1.1.
- **Mitigation:**
  - The rings never appear alone: they always grow out of the flute wave, which is the ownable detail (the "familiar shape, ownable detail" fix in `06`).
  - Grain is always on.
  - No green→purple.
  - The gradient is limited to 5 surfaces.
- **Dissent:**
  - **Brand scientist, motion designer and semiotics critic (sim):** k13 = 3. "Teal-orange will look like 2026 in 2028."
  - **Fintech restraint lead (sim):** k13 = 3, "a little too much glow next to a CA's file". Restraint is held only by the effect-surface limit.
  - The VC, E-Cell juror and deck designer (sim) gave k15 = 5.

### Final 3 — Saffron Ledger (C01) · committee score **121.0 / 155** (rank 3 of finals)

- **Colours:** DARK `#1F2A6B` navy · SIGNATURE `#EF8A3C` saffron · LIGHT `#FBF6EE` cream · gradient tint `#3E56B8` cobalt. Contrast from `04`: LIGHT on DARK 12.2:1, DARK text on saffron 5.2:1.
- **Effect recipe:**
  - **Gradient:** navy base. A cobalt bloom sits top-left and a saffron glow bottom-right (≤25%).
  - **Interpolate in `oklab`, not `oklch`,** and add an explicit navy mid-stop. A navy↔orange hue sweep through oklch goes via magenta/purple, which is the cliché `05` warns about.
  - Fine grain at 12-14% soft-light.
  - Over the dark field, a guilloche line-field at 6% LIGHT gives a banknote feel. Line-art + grain counts as one effect.
  - **Where it is used:** hero, deck cover/divider/closing, social, the header band (only) of the WhatsApp PDF report, and the letterhead watermark.
- **Signature device:** the **guilloche rosette**, banknote-style interlaced sine-modulated rings. The outer edge is scalloped in flute bumps (taken from C20), so the money seal quietly carries the carton. In one colour it works as a rubber stamp, a letterhead watermark and a cheque-style border.
- **Logo mark idea:** "the saffron seal". A round rosette with a scalloped (fluted) rim and an "R" counter. At 16 px it drops to a solid saffron disc with a scalloped rim.
- **Type:**
  - Display: **Source Serif 4** (OFL) + **Noto Serif Kannada** (banknote/ledger authority).
  - UI and data: **Noto Sans + Noto Sans Kannada** (matched, with `tnum`).
  - The serif is used for display only, never for numbers.
- **What it says:** "Bank-grade. Your CA and your branch manager will take this seriously." It scored highest on trust (k6 5.0) along with C20.
- **Biggest risk:** navy + orange inherits the RuPay/NPCI precedent and the "fintech blue" sea (k1 3.0). The rosette echoes Plaid's 2025 guilloche, and the direction says money more than boxes (k4 3.0).
- **Mitigation:**
  - Saffron leads in brand moments, with navy as the ground, never the hero.
  - The flute-scalloped rim is the ownable detail.
  - Never place it near RuPay-style lockups.
  - Real carton photography (halftone duotone navy/saffron) carries the category.
- **Dissent:**
  - **Brand scientist and semiotics critic (sim):** k1 = 3 and k14 = 3, "borrowed trust, not owned trust".
  - **VC (sim):** k4 = 3, "I can't tell it's for box makers."
  - The CA and bank seats (sim) gave k6 = 5, the highest trust score of any final.

### Committee recommendation (simulated)
- **Do not decide on liking** (`06` §6.6). Take all three to the trust A/B (5 CAs, 2 bank officers) and the unbranded asset test (20-30 box makers) using the Gemini boards below. Re-draw the boards cleanly in Figma first, and don't sample hexes from AI images.
- **The committee's provisional lead is Kraft Board**, with Tide & Tangerine's flute→ripple drawing as a **diagram** (not the logo) for the "one late payment, four problems" story. That pairing scored well with every seat except the CRED-style lead.

---

## 5. Gemini image prompts

Tip from `04`: generate each prompt twice, judge the hero and the phone separately, and never sample hexes from the image.

### 5.1 Kraft Board — single 16:9 brand board

```
Create one 16:9 brand identity board for "Ripple", a cash-flow and production-planning app for small corrugated cardboard box factories in Bengaluru, India. Look: a top identity agency's presentation board; premium, editorial, calm, precise. Real material honesty: kraft paper and corrugated board.

PALETTE (use only these plus pure white): DARK near-black #151412; SIGNATURE kraft brown #C8894B; LIGHT off-white #F6F1E9; GRADIENT TINT burnt umber #6B4226.

LEFT 55% – WEBSITE HERO in a laptop-browser frame. Background is a GRAINY GRADIENT: a near-black field where a soft burnt-umber haze rises from the middle-left and a warm kraft-brown glow melts in from the bottom-right corner (glow covers no more than a quarter of the area). The three colours blend softly into each other with no hard edges and no banding. Over the whole field lies a fine monochrome film-grain noise texture, like high-ISO film or the tooth of dark cardboard under a lamp, with faint horizontal paper-fibre streaks; the grain is visible up close but subtle from afar. Top-left: logo. Nav in off-white: Product, For CAs, Pricing, and a small "ಕನ್ನಡ" language toggle. Large left-aligned headline in off-white over the darkest area: "One late payment. Four problems. See them on Monday." Sub-line at 80% opacity: "For corrugated box makers on a CC limit. One WhatsApp message every morning." One button filled kraft #C8894B with near-black text: "Get your morning message". Along the bottom edge of the hero runs the SIGNATURE DEVICE: a thin off-white line drawing of a corrugated board cross-section (straight liner line, a row of evenly spaced flute arches, straight liner line), like an engineering drawing.

LOGO MARK (shown large in a white tile, top-right): a rounded square containing a single-wall corrugated cross-section: top line, three arches, bottom line; the third arch filled kraft. Beside it the wordmark "Ripple" in a clean semi-bold sans. Next to it, the same mark as a one-colour rubber stamp in a double-rule rectangle with the text "WEEKLY CASH · 18 JAN", slightly uneven ink.

MIDDLE-RIGHT – an Android phone on a flat off-white background (no gradient, no grain, no texture behind content). The app's Today screen: off-white background, white cards, near-black text, generous spacing. Card: "Short on Mon 18 Jan by ₹1,39,550 unless Shree Foods pays ₹1,45,000." One button filled kraft with near-black text: "Send reminder on WhatsApp". Two text links in near-black: "Hold order SO-0112", "Draw from CC". Bottom nav with 5 labelled icons: Today, Collect & Pay, Orders & Stock, Bank & CA, Ask Ripple. Calm and legible, like a bank statement.

BOTTOM-RIGHT – four swatches with hex labels at proportion 30% DARK, 10% SIGNATURE, 55% LIGHT, 5% UMBER; and a small 16:9 deck cover thumbnail using the same grainy near-black-to-kraft gradient with the title "Ripple — cash clarity for box makers" in off-white and the flute line along the bottom.

Typography: one humanist sans (like Anek Latin), Indian number format with ₹. No people, no stock photos, no 3D, no glass, no neon, no glowing orbs, no green-to-purple. Not rustic, not eco-craft: premium and exact.
```

### 5.2 Tide & Tangerine — single 16:9 brand board

```
Create one 16:9 brand identity board for "Ripple", a cash-flow and production-planning app for small corrugated cardboard box factories in Bengaluru, India. Look: a top identity agency's presentation board; premium, editorial, calm with energy.

PALETTE (only these plus white): DARK deep teal #0B3A47; SIGNATURE tangerine #F7A04A; LIGHT warm sand #F7F1E6; GRADIENT TINT aqua #4FC3B5.

LEFT 55% – WEBSITE HERO in a laptop-browser frame. Background is a GRAINY GRADIENT: a deep-teal field with a soft aqua bloom glowing from the top-left and a warm tangerine glow rising from the bottom-right corner; the colours melt into each other through the teal, never touching directly, soft and cloudy like light in water, no hard edges, no banding. A fine monochrome film-grain noise overlay covers the entire gradient, like 35 mm film grain or a fine risograph tint, subtle but clearly present. Top-left: logo. Nav in sand: Product, For CAs, Pricing, "ಕನ್ನಡ". Large left-aligned headline in sand over the darkest teal: "One late payment. Four problems. See them on Monday." Sub-line at 80%: "For corrugated box makers on a CC limit. One WhatsApp message every morning." One tangerine button with deep-teal text: "Get your morning message". On the right half of the hero, the SIGNATURE DEVICE in thin engraved lines: a corrugated sine wave (the flute profile of cardboard) runs in from the left and its final crest opens into four concentric ripple arcs; lines are sand at 25% opacity, one arc thicker in tangerine. Small sand labels sit on the arcs going outward: "Shree Foods pays late", "Kraft reel not bought", "Order SO-0112 slips", "CC limit crossed 18 Jan".

LOGO MARK (large, on a sand tile, top-right): one continuous stroke: two wave crests that turn into two open concentric arcs, deep teal with the last arc tangerine; wordmark "Ripple" in a calm humanist sans beside it. Also show the mark at tiny app-icon size on a teal rounded square.

MIDDLE-RIGHT – an Android phone on a flat sand background (no gradient, no grain behind content). Today screen: sand background, white cards, deep-teal text. Card: "Short on Mon 18 Jan by ₹1,39,550 unless Shree Foods pays ₹1,45,000." One tangerine button with deep-teal text: "Send reminder on WhatsApp". Text links: "Hold order SO-0112", "Draw from CC". Bottom nav with 5 labelled icons: Today, Collect & Pay, Orders & Stock, Bank & CA, Ask Ripple. Calm, plain, highly legible.

BOTTOM-RIGHT – four swatches with hex labels (30% teal, 10% tangerine, 55% sand, 5% aqua) and a small 16:9 deck cover thumbnail with the same grainy teal-aqua-tangerine gradient, title "Ripple — see the ripple before it hits" in sand and the wave-to-ripple line in the corner.

Typography: humanist sans with large x-height (like Hind), Indian number format with ₹. No people, no stock photos, no 3D, no glass, no neon, no glowing orbs, no purple, no green-to-purple.
```

### 5.3 Saffron Ledger — single 16:9 brand board

```
Create one 16:9 brand identity board for "Ripple", a cash-flow and production-planning app for small corrugated cardboard box factories in Bengaluru, India. Look: a top identity agency's board; bank-grade, dignified, like modern banknote design meets editorial print.

PALETTE (only these plus white): DARK navy #1F2A6B; SIGNATURE saffron #EF8A3C; LIGHT cream #FBF6EE; GRADIENT TINT cobalt #3E56B8.

LEFT 55% – WEBSITE HERO in a laptop-browser frame. Background is a GRAINY GRADIENT: a navy field with a soft cobalt bloom at the top-left and a warm saffron glow rising from the bottom-right corner, like dusk light; colours melt softly through navy with no purple or magenta anywhere, no hard edges, no banding. A fine monochrome film-grain noise overlay covers the whole gradient, subtle like the paper texture of a currency note, plus a very faint field of fine guilloche engraving lines at low opacity. Top-left: logo. Nav in cream: Product, For CAs, Pricing, "ಕನ್ನಡ". Large left-aligned headline in a refined serif, cream, over the darkest navy: "One late payment. Four problems. See them on Monday." Sub-line in a clean sans at 80%: "For corrugated box makers on a CC limit. One WhatsApp message every morning." One saffron button with navy text: "Get your morning message". On the right half, the SIGNATURE DEVICE: a large guilloche rosette made of dozens of fine interlaced cream lines (banknote engraving style), whose outer rim is scalloped in small even bumps like corrugated flutes; one ring traced in saffron.

LOGO MARK (large, on a cream tile, top-right): "the saffron seal": a round rosette with a scalloped rim and a clean "R" in its centre, saffron on cream; wordmark "Ripple" beside it. Also show it as a one-colour navy rubber-stamp impression and at app-icon size (solid saffron scalloped disc on navy).

MIDDLE-RIGHT – an Android phone on a flat cream background (no gradient, no grain, no guilloche behind content). Today screen: cream background, white cards, navy text in a plain sans. Card: "Short on Mon 18 Jan by ₹1,39,550 unless Shree Foods pays ₹1,45,000." One saffron button with navy text: "Send reminder on WhatsApp". Text links: "Hold order SO-0112", "Draw from CC". Bottom nav with 5 labelled icons: Today, Collect & Pay, Orders & Stock, Bank & CA, Ask Ripple.

BOTTOM-RIGHT – four swatches with hex labels (30% navy, 10% saffron, 55% cream, 5% cobalt) and a small 16:9 deck cover with the same grainy navy-cobalt-saffron gradient, the rosette bottom-right, and the title "Ripple — cash clarity your bank can read" in cream serif.

Indian number format with ₹. No people, no stock photos, no 3D, no glass, no neon, no glowing orbs, no purple, no tricolour, no rupee symbol as decoration.
```

### 5.4 Combined prompt — all three as stacked rows in one tall image

```
Create one tall portrait image (9:16) for "Ripple", a cash-flow app for small corrugated-box factories in Bengaluru, India. Stack three equal horizontal rows, each a complete premium brand-identity board, separated by thin white gaps; label each row small at top-left: "A · Kraft Board", "B · Tide & Tangerine", "C · Saffron Ledger".
Every row uses the same layout, left to right: (1) a website hero whose background is a GRAINY GRADIENT, 2-3 colours melting softly into each other, no hard edges, no banding, with fine monochrome film-grain noise over the whole field; light headline over the darkest area: "One late payment. Four problems. See them on Monday." and one filled button "Get your morning message"; (2) the signature device in thin engraved lines; (3) the logo mark beside the wordmark "Ripple"; (4) an Android phone on a FLAT light background showing a calm "Today" screen: white card, dark text "Short on Mon 18 Jan by ₹1,39,550 unless Shree Foods pays ₹1,45,000", one button "Send reminder on WhatsApp", no gradient or grain behind the numbers; (5) colour swatches with hex codes; (6) a small 16:9 deck cover using the same grainy gradient.
Row A: near-black #151412 melting into burnt umber #6B4226 and a kraft glow #C8894B, grain like dark cardboard fibre; device: corrugated board cross-section (liner, flute arches, liner) plus a one-colour rubber-stamp rectangle; mark: that cross-section in a rounded square. Light ground #F6F1E9.
Row B: deep teal #0B3A47 with an aqua #4FC3B5 bloom top-left and a tangerine #F7A04A glow bottom-right; device: a corrugated sine wave whose last crest opens into concentric ripple rings; mark: a wave turning into two arcs. Light ground #F7F1E6.
Row C: navy #1F2A6B with a cobalt #3E56B8 bloom and a saffron #EF8A3C glow, no purple; device: a banknote guilloche rosette with a scalloped rim; mark: a round saffron seal. Light ground #FBF6EE.
Clean humanist sans, Indian number format. No people, no 3D, no glass, no neon, no glowing orbs, no green-to-purple.
```

---

## 6. Website-first plan (the shared style family: grainy dark bookends, calm light content)

All three finals use the same page skeleton and the same rules. Only the tokens change. Build with W3C design tokens (`06` §7.8): `color.dark`, `color.signature`, `color.light`, `color.tint`, `color.ink.2`, `color.ink.3`, `color.status.short`, `effect.grain.opacity`, `effect.gradient.stops`. Switching finals then means changing tokens, which allows an A/B of the hero itself.

| Token | Kraft Board | Tide & Tangerine | Saffron Ledger |
|---|---|---|---|
| dark / signature / light / tint | #151412 / #C8894B / #F6F1E9 / #6B4226 | #0B3A47 / #F7A04A / #F7F1E6 / #4FC3B5 | #1F2A6B / #EF8A3C / #FBF6EE / #3E56B8 |
| gradient interpolation | oklch | oklch, aqua and tangerine kept apart | **oklab** + navy mid-stop |
| grain | 128 px film 0.15 + fibre tile 0.07 | 128 px film 0.16 | 128 px film 0.13 + guilloche lines 0.06 |
| device SVG | board cross-section + stamp | flute → ripple | scalloped rosette |
| fonts (woff2, subset) | Anek Latin + Anek Kannada | Hind + Hind Mysuru | Source Serif 4 (display) + Noto Sans / Noto Sans Kannada |

### 6.1 Hero spec

- **Copy (EN):**
  - H1: "One late payment. Four problems. See them on Monday."
  - Sub: "For corrugated box makers on a CC limit. One WhatsApp message every morning."
  - Primary CTA (SIGNATURE fill, DARK text): "Get your morning message".
  - Secondary text link (LIGHT, underlined): "See a sample report for your CA".
  - Trust line under the CTAs, 14-16 px at 80%: "Works with Tally exports · Your numbers stay yours".
- **Copy (ಕನ್ನಡ):** a full Kannada hero behind the toggle, written by a native writer rather than machine-translated. The H1 line height is +15% for Kannada stacking (`06` §1.7).
- **Visual:**
  - The grainy gradient is full-bleed, 100svh on desktop and about 88svh on mobile so the next section peeks in.
  - H1 and CTAs sit left over the DARK third.
  - The device sits right on desktop and below the CTA on mobile, at 60vw or less.
  - No phone mock in the hero on mobile. It moves to section 3 to keep LCP text-based.
- **Effect:**
  - `05` recipe A: static CSS radial gradients plus a `::after` grain tile with soft-light blend.
  - Kraft Board adds the fibre tile. Saffron Ledger adds the inline guilloche SVG at 6%.
  - The device animates once on load (Tide & Tangerine rings expand; Kraft Board's third arch fills; Saffron Ledger's saffron ring draws). Each runs 900-1100 ms using transform/opacity or stroke-dashoffset only.
  - None of it runs under `prefers-reduced-motion`, with `deviceMemory` below 4, or with Save-Data.
- **Performance budget (budget Android, 4G):**
  - LCP 2.5 s or less (the LCP element is the H1 text, never an image). CLS 0.05 or less. INP 200 ms or less.
  - Effect weight 30 KB or less in total: gradient CSS about 1 KB, grain tile 9 KB or less, fibre/guilloche 6 KB or less, device SVG 4 KB or less.
  - **No WebGL, no `backdrop-filter`, no live SVG filters on large areas.**
  - Fonts: 2 woff2 files (Latin + Kannada subsets) totalling about 70 KB or less, `font-display: swap`, Latin preloaded, Kannada loaded only when the toggle is used or `lang=kn`.
  - JS on the landing page 50 KB gzip or less. Hero contrast checked at the lightest pixel under the text, 4.5:1 or better (`07` §e.4).
  - Static AVIF fallback of the hero 40 KB or less, exported from the same CSS, for WebViews and emails.

### 6.2 Section-by-section treatment

| # | Section | Ground | Effect? | Device / content treatment |
|---|---|---|---|---|
| 0 | Header (sticky after scroll) | DARK over hero, then LIGHT with ink text | No | Logo mark + wordmark; EN/ಕನ್ನಡ toggle |
| 1 | **Hero** | **Grainy gradient** | **Yes (the one effect)** | Spec above |
| 2 | The ripple chain: "One late payment → four problems" | LIGHT, flat | No | Device as a diagram in DARK lines, one SIGNATURE highlight; 4 labelled nodes; `status.short` red on the last node only, with a word. Animates once on scroll-into-view, static when reduced motion is on |
| 3 | The morning WhatsApp message | LIGHT | No | Phone frame with real copy (Kannada and English); the Today screen exactly as in the boards; no effect behind the phone |
| 4 | How it works (3 steps: connect Tally/bank → plan orders → act on Monday) | LIGHT | No | Numbered steps, line icons in DARK; flute-edge divider (Kraft Board) or a thin rule (others) |
| 5 | For your CA and bank manager | LIGHT (Kraft Board: faint kraft band `#EFE4D3`, no text on the fibre) | No | Sample stock statement / drawing-power PDF, printable look, tabular figures; Saffron Ledger may put its rosette in the PDF **header band only** |
| 6 | From Peenya (proof / pilot) | LIGHT | No (photos are halftone-duotone, baked) | Real unit photos in DARK + SIGNATURE duotone; short quotes only from real pilot users with consent, never from the simulated seats |
| 7 | Divider band (desktop only) | **Grainy gradient, 120-160 px tall** | **Yes** | One line of copy in LIGHT, e.g. "Know your cash before you cut the board." Skip it on mobile to save scroll |
| 8 | Pricing | LIGHT | No | Plain cards; one SIGNATURE-filled plan button |
| 9 | FAQ (data safety, Tally, Kannada, bank) | LIGHT | No | Accordion, 18 px or larger body text, ≥7:1 body contrast |
| 10 | **Closing CTA** | **Grainy gradient** (mirrored: glow top-left) | **Yes** | "Get your morning message" + WhatsApp number |
| 11 | Footer | DARK, flat | No | Device as a 1-colour watermark at 8%; legal; contact |

**The 3 effect surfaces per page are 1, 7 and 10; everything else is calm.** This keeps visual complexity low for readers over 45 (Reinecke et al., via `05` §1.5) while still giving the founder's grainy-gradient signature at the moments people remember: the first screen, the turn and the ask.

### 6.3 Then the deck (from `07` §e)
- Cover, the one divider before the demo, and closing slide use the same grainy master. Export it as a 1920×1080 JPG at q85-90 with 3-6% noise from the same CSS/Figma source, and lock it in Canva.
- All content slides use LIGHT with one SIGNATURE highlight.
- Never put a chart or body text on the gradient.
- Upload 3-4 master grain PNGs to the Canva Brand Kit so the web and the deck use identical grain.
