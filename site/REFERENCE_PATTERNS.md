# Reference patterns

Ten sites, measured on 22 December 2026 in Chrome at 1440×900. Each site has a folder in `references/`: `tokens.json` and `raw.json` come from extract-design-system, `measured.json` from our own script. Nothing from those files is used in Ripple's code. Only the pattern crosses over, redrawn in Ripple's paint, paper and type.

How to read it: *type ratio* is the first heading divided by the second, then the first heading divided by body text. *Section gap* is the space between the end of one block and the next heading.

| Site | Type ratio | Body size / line height | Section gap | Corners and shadow | Motion | Borrow, and where | Avoid |
|---|---|---|---|---|---|---|---|
| **stripe.com/in** | 48 to 32 = 1.5. 3× body | 16 / 1.4, light weight | Two steps: about 93 and 160 to 190 | 4 to 6 px corners. One soft two-layer shadow, only on floating pieces | 0.3 s, quick start and long settle, nearly everywhere | **One sentence in two tones:** the claim dark, the detail softer. For the heading of the 6:58 AM section | The colour ribbon, and logos as proof. Ripple has no customers to show |
| **ramp.com/en-gb** | 64 to 40 = 1.6. 4× body | 16 / 1.5, one weight for everything | Very even: 128, and double that for a big break | 6 to 18 px corners, almost no shadow | 0.2 s for buttons. Slow marquee | **One fixed gap and its double.** For the whole page: one step between blocks, two before the CA half | The centred stack of headline, line and form. The grid of six equal cards |
| **plaid.com/en-gb** | 64 to 48 = 1.3. 4× body | 16 / 1.5 | Not reliable to measure, its blocks overlap | Pills at 100 px beside cards at 8 to 16 | Fast, 0.1 s | **Texture with a reason:** its lines come from banknotes. Ours are the ruled lines of a ledger. For the CA statement and the facts | Gradient lettering, floating glass menu |
| **groww.in** | 88 to 44 = 2.0. 5.5× body | 14 / 1.43. Small | Uneven, 60 to 240 | 8 to 24 px corners, no shadow | Fade-up on sections, blurred hero entrance | **One very large line, then a clear drop.** For the hero, which already does this | The isometric green city, and fade-up on every section |
| **zerodha.com** | 28 to 24 = 1.2. 1.75× body | 16 / 1.8. Its small print is 10.4 | Steady, 110 to 155 | Square, 3 px at most | None beyond links | **Calm prices:** the figure large, one plain line beside it. For the facts and the CA statement | 10 px small print. An owner of 50 cannot read it |
| **fulcrumpro.com** | 64 to 52 = 1.5. 4.8× body | 16 / 1.4 | Not measured, the page hides its real height | 4 to 30 px corners, mixed | GSAP, scenes tied to the scroll | **The scroll moves one real job forward.** For the hero film: day 0 to day 12 of one late payment | Its video opened as a black box on two earlier visits. Always ship a still first |
| **ugly.cash** | 164 to 108 = 1.5. 9× body | 18 / 1.2 | About 107 | Large 38 to 46 px corners | Almost none | **Condensed letters so large they are the picture.** For the hero and the end of the page | Neon, stickers, shouting. This is bank money |
| **blackalgo.com** | 64 to 48 = 1.3. 4.3× body | 15 / 1.47, thin weight | 140 to 190 | Square, with inner glow | 0.1 to 0.4 s, one shared curve | **Small register marks that tie loose parts to one grid.** For us, bolt holes and chain hooks do that job | Thin grey text on dark violet, 10 px labels, "world's best" |
| **goodface.agency/case/finup** | 86 to 50 = 1.7. 5.3× body | 16 / 1.4 | 142, very regular | 48 px and pills | 0.4 s, plain | **A marker stroke under the one phrase that matters.** For us, marigold paint under the key figure, once per screen | 30,000 px of page. Pastel video loops |
| **tervik.in** | 58 to 36 = 1.6. 3.2× body | 18 / 1.63 | 56 to 193 | 4 to 8 px corners, heavy dark shadow | 0.8 s with a long settle. Diagrams draw themselves | **A line that draws as you reach it.** Many sites do this; ours is the money line, so it carries meaning | Its black ground, dither and layer stack. An earlier Ripple copied these and was rejected |

## What the ten agree on

- On most of them the first heading is 3 to 5 times the body text, and the second is about two thirds of the first. Ripple's hero is 5 times body and its other headings are 0.76 of the hero, so the headings below the hero can drop one step.
- Body text is 16 px or more with line height 1.4 to 1.6. Ripple's is 20 px at 1.42. Right for this reader.
- Good ones keep one section gap, or one and its double.
- Buttons answer in 0.1 to 0.3 s. Longer moves are kept for one scene.
- None of them uses a real place, real materials or real light. That is still Ripple's own ground.

## More ideas worth using

The founder asked for every good idea, not one per site. These came from a second, slower walk down each page. Each is redrawn in Ripple's own materials, and no two from one site sit together. What was built, and what was left out, is in `DECISIONS.md` under step 5.

| Idea | Seen on | What Ripple does with it | Where | Why it helps |
|---|---|---|---|---|
| **A sum you can edit as a sentence** | blackalgo.com | "If ₹1,45,000 comes 12 days late, you cross the limit on Monday 18 January by ₹1,39,550." The amount and the days can be changed | How it works, last step | An owner reads a sentence faster than two sliders. The sliders stay for touch |
| **Show what goes in** | ramp.com | Three paper reports, Bills Receivable, Bills Payable and Stock Summary, slide under the clipboard clip | Between the hero and How it works | The page never shows what a Tally export is. These are the three the app reads |
| **Plain questions at the end** | ramp.com, ugly.cash | Rows that open: Does it change anything in Tally? Does it send WhatsApp by itself? What does it cost? Has a real factory used it? | Before the footer | These are the doubts that stop someone. Only answers we can prove |
| **Say what it will not do** | zerodha.com | It does not move money, message your buyers or change your Tally | In those questions | Trust comes from limits as much as from claims |
| **The picture stays, the words move** | groww.in, fulcrumpro.com | The factory wall holds still while day 0 becomes day 12 | Hero film | Cause and effect stay in one view |
| **A strip of days** | goodface.agency | Payment due, steel due and order due as bars on one calendar strip | How it works | Shows why 12 days late there means 2 days late here |
| **The name as the last picture** | ugly.cash | RIPPLE painted across the wall in one coat, with the money line under it | Footer | Ends on the wall the page began with |
| **One picture, three facts under it** | stripe.com | The three facts share one ruled line, and the marigold line reaches each as you do | Facts | Gives the facts a rhythm without cards |
| **How far down you are** | tervik.in | The marigold line itself, never a separate bar | Whole page | One line does both jobs |
| **A focus ring nobody can miss** | stripe.com | A 3 px marigold or green ring on everything you can press | Whole page | Keyboard users, and the audit will check it |

### Looked at and left

| Idea | Seen on | Why not |
|---|---|---|
| Rows of logos, quotes, user counts | Most of them | Ripple has none, and we do not invent them |
| Counting numbers up | groww.in | One visit caught it half way, showing a broken figure. Money must never look unsure |
| Pencil drawings of tools | fulcrumpro.com | Lovely, but the wall already has real ones. It would be a second style |
| Certificate borders | groww.in, plaid.com | A bank form is plain. Decoration on a statement looks like a fake |
| Floating slogan or menu | ugly.cash, fulcrumpro.com, blackalgo.com | It runs over the text behind it on all three |

## Longer notes on each site

`references/capture-design/<site>/design.md` describes each look without naming the brand, with laptop and phone pictures beside it. They follow the Capture Design method.

## Limits

- The token tool's summary lists no corners or shadows for any site, so those columns come from our script.
- Fulcrum and Plaid could not be measured for section gaps.
- Sites change. These are the values from one visit.
