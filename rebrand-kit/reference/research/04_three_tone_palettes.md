# Ripple — five three-tone palette options, sourced from research (17 Dec 2026)

## What the research says about good 3-colour palettes
1. **Use 2-3 hues with a wide light-to-dark spread** (dark anchor + bright signature + light ground). O'Donovan, Agarwala & Hertzmann, "Color Compatibility from Large Datasets", SIGGRAPH 2011 (Adobe Kuler + COLOURlovers + MTurk ratings): lightness spread is the strongest predictor; warm hues and cyans appear most in top-rated themes; green and purple less popular; strict "hue wheel templates" don't raise ratings. https://www.dgp.toronto.edu/~donovan/color/colorcomp.pdf
2. **Blue with orange/yellow is the most harmonious pairing; red, green, purple pair worst.** "Harmonious Color Pairings: Insights from Human Preference and Natural Hue Statistics", arXiv 2508.15777 (2025): near-complementary pairs (160-220° apart) preferred; matches blue-sky / orange-earth statistics in 12,000 landscape photos. https://arxiv.org/pdf/2508.15777
3. **Preference rides on lightness contrast; a warm figure on a cool ground (or vice versa) is liked.** Schloss & Palmer 2011, *Attention, Perception & Psychophysics*. https://pmc.ncbi.nlm.nih.gov/articles/PMC3037488
4. **Fintech is a sea of blue and purple; a single bold signature colour + black/off-white stands out without losing trust** (Wise #9FE870 / #163300 / white; Klarna #FFA8CD / #0B051D / white; CRED #0F0F0F / #F8F8F8). Sources: MOO "Beyond blue" https://www.moo.com/blog/branding/beyond-blue-standing-out-with-color ; BFA Global fintech colour https://bfaglobal.com/?p=247757 ; brand hexes from Mobbin.
5. **India's own trust precedent:** NPCI RuPay brand guidelines use navy RGB(40,53,126) #28357E with orange #D9782D. https://www.npci.org.in/PDF/npci/brand-center/RuPay-Brand-Guidelines.pdf
6. **Avoid red as a brand colour in finance** (loss association; BFA). Keep red for "money short" status only.
7. **Trend signal (low weight):** Pantone Colour of the Year 2027 is Aqua Splash 14-4812, a blue-green.

## Usage rule for all five (from contrast checks)
The signature colour is for **fills, buttons, rings, one highlight per screen**, with dark text on it. It is never text on the light ground (all fail 4.5:1 there). App status colours (green/amber/red) stay separate.

## The options (Dark / Signature / Light) — contrast computed (WCAG 2.x)

| # | Name | Dark | Signature | Light | Light-on-dark | Dark text on signature | Research basis |
|---|---|---|---|---|---|---|---|
| 1 | **RuPay Lineage** | #1F2A6B navy | #EF8A3C saffron-orange | #FBF6EE cream | 12.2 | 5.2 | RuPay/NPCI precedent; blue-orange harmony (2); warm on cool (3) |
| 2 | **Monsoon Marigold** (your template, tuned) | #23389C indigo | #F5B82E marigold | #FAF7F2 paper | 9.3 | 5.6 | Blue-yellow harmony (2); your reference. Risk: near Flipkart blue/yellow |
| 3 | **Aqua Splash** | #0E3B43 deep teal | #4FC3B5 aqua | #F4F8F6 mist | 11.4 | 5.7 | Cyans top-rated (1); Pantone 2027; literal water for "ripple". Risk: green-ish hues pair less well (2) |
| 4 | **Kraft Noir** | #151412 near-black | #C8894B kraft | #F6F1E9 off-white | 16.4 | 6.3 | Wise/Klarna/CRED structure (4); kraft = corrugated board; most distinct in Indian fintech |
| 5 | **Teal & Tangerine** | #0B3A47 deep teal | #F7A04A tangerine | #F7F1E6 sand | 11.4* | 5.9 | Warm + cyan = most popular Kuler themes (1); near-complementary (2) |

*light-on-dark for 5 recomputed with #0B3A47.

## Gemini prompt (paste once per option; replace the PALETTE block)

```
Create one 16:9 brand presentation board for "Ripple", a cash-flow app for small corrugated cardboard box factories in Bengaluru, India. Style: premium, editorial, flat, crisp; like a top brand agency's identity board. No 3D, no stock people, no neon, no gradients except a very subtle one on the hero.

PALETTE (use only these three colours plus white):
- DARK: <hex and name>
- SIGNATURE: <hex and name>
- LIGHT: <hex and name>

LEFT HALF – a website hero on a full DARK background:
- Logo top-left: a simple mark of 3 concentric arcs in SIGNATURE next to the wordmark "Ripple" in LIGHT.
- Nav: Product, For CAs, Pricing; one button "Get your morning message" filled SIGNATURE with DARK text.
- Big headline in LIGHT: "One late payment. Four problems. See them on Monday."
- Sub-line in LIGHT at 80% opacity: "For corrugated box makers on a CC limit. One WhatsApp message every morning."
- Right side of the hero: large concentric rings in thin LIGHT lines at 25% opacity, one ring thick in SIGNATURE. Small labels sit on 4 rings going outward: "Shree Foods pays late", "Kraft reel not bought", "Order SO-0112 slips", "CC limit crossed 18 Jan".

RIGHT HALF, top – three big swatches labelled DARK, SIGNATURE, LIGHT with their hex codes, shown at proportion 60% / 10% / 30%.

RIGHT HALF, bottom – an Android phone on the LIGHT background showing the app's Today screen: LIGHT background, white cards, DARK text. A sentence card: "Short on Mon 18 Jan by ₹1,39,550 unless Shree Foods pays ₹1,45,000." ONE button filled SIGNATURE with DARK text: "Send reminder on WhatsApp". Two secondary text links in DARK: "Hold order SO-0112", "Draw from CC". Bottom nav with 5 labelled icons: Today, Collect & Pay, Orders & Stock, Bank & CA, Ask Ripple.

Typography: one clean geometric-humanist sans (like Satoshi, General Sans or Anek Latin), bold headlines, generous spacing. Indian number format with ₹.
```
Tip: generate each option twice; judge the hero and the phone separately; don't sample hexes from the image.
