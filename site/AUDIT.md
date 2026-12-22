# Site audit, round 3

Before is the page as it stood after step 3. After is the page now. Each section was checked at 1440×900, 1365×630 and 390×844, and again at 820 and 1024 wide.
Pictures: `stills/r3-audit/before/` and `stills/r3-audit/after/`, named by width and section.

**The scores are my own judgement, made by the same hand that built the page.** The measured numbers below them are not opinion: a script in `tools/` produces each one.

## Scores

Craft 30, story 25, use and access 20, motion 10, speed 10, honesty 5.

| Section | Before | After | After, in parts |
|---|---|---|---|
| Hero | 67 | **92** | 28, 22, 18, 9, 10, 5 |
| How it works | 72 | **90** | 26, 24, 17, 9, 9, 5 |
| Three reports (new) | none | **87** | 25, 21, 19, 8, 9, 5 |
| 6:58 AM message | 71 | **90** | 27, 23, 18, 8, 9, 5 |
| For CAs | 67 | **89** | 27, 21, 19, 8, 9, 5 |
| Why the day matters | 52 | **86** | 25, 19, 19, 8, 10, 5 |
| Ripple will not (new) | none | **86** | 24, 20, 19, 8, 10, 5 |
| Pilot and footer | 57 | **87** | 26, 20, 19, 8, 9, 5 |

No blocker is left. Every section is at 85 or more.

## Measured

Speed is measured on a slow 4G line (1.6 Mbps, 150 ms), with the phone's processor slowed four times.

| | Target | Before, phone | After, phone | Before, laptop | After, laptop |
|---|---|---|---|---|---|
| Largest paint (LCP) | under 2.5 s | 12.3 s | **1.4 s** | 14.1 s | **0.6 s** |
| Layout shift (CLS) | under 0.1 | 0.024 | 0.028 | 0.033 | 0.035 |
| Slowest answer to a tap (INP) | under 200 ms | 104 ms | 88 ms | 48 ms | 64 ms |
| Downloaded by the time the page has loaded | | 3.05 MB | 359 KB | 3.29 MB | 394 KB |

The "after" figures are the worse of the last two runs. The film adds 0.9 MB on a phone and 2.4 MB on a laptop after that, once the page is ready.

| Check | Result |
|---|---|
| Smoothness of the film | Laptop: 60 pictures a second, none dropped. Slowed phone: 60, with one pause in some runs (m11) |
| Text contrast against the real pixels behind it | Every line passes WCAG AA, in every state measured |
| Smallest text | 14 px |
| Page at 320 px wide, and with wide text spacing | Nothing cut off, no sideways scroll |
| Keyboard only | Every stop shows a ring. The guess, the sliders, the answers and the statement all work |
| Without JavaScript | The words are all there |
| Daily sum against a second version in Python | 952 positions, 0 differences |
| Drawing power against a second formula | 144 cases, 0 differences |

## Flaws

Sources: **WIG** Vercel Web Interface Guidelines. **UPM** UI UX Pro Max. **IMP** Impeccable. **TS** Taste Skill. **EK** Emil Kowalski's motion rules. **AI** the 19 tells. **UX** the 20 laws. **WCAG** 2.2 AA. **MWD** modern-web-design.
"Picture" is the file in `before/`, without the width.

### Blockers

| Id | Source | Section | Flaw | Picture | Fix |
|---|---|---|---|---|---|
| B1 | MWD, UPM | All | Largest paint 12 to 14 s. The full fonts alone were 3.9 MB | 0first | Fonts cut to the letters used (125 KB for three scripts), pictures as AVIF, styles inside the page, scripts wait their turn. Now 1.4 s and 0.6 s |

### Major

| Id | Source | Section | Flaw | Picture | Fix |
|---|---|---|---|---|---|
| M1 | WCAG 2.4.1, WIG | All | No main area and no way to skip to it | 0first | Both added |
| M2 | MWD, EK | All | Nothing moved. The story of a cash line climbing was told by a still | 1hero | The film, the line and the brush. See step 5 |
| M3 | WIG, WCAG | How, message | Phone text at 12.7 to 13.9 px | 2how, 3message | Nothing under 14 px |
| M4 | UX, visual hierarchy | Hero | The three ways out were missing from the phone and tablet hero | 1hero | "Cash, chase or hold" is in the first sentence |
| M5 | UX, prior knowledge | All | The page never showed what a Tally export is | none | New section: the three reports as one ledger |
| M6 | WCAG 1.4.11 | Hero, facts | The gold ring on cream was under 3:1 | 1hero | Gold ring with a dark band around it |
| M7 | UX, clarity | For CAs | "Used" was only a small tick on the bar | 4ca | The used part is painted marigold |
| M8 | TS, AI "no personality" | Facts | Plain cream beside plain cream | 5facts | Painted green, on a line ruled to its own measure: 90 day ticks, three months |
| M9 | UX, goal gradient | Footer | The page ended with nothing to do | 6pilot | One button, back to your own numbers |
| M10 | Founder's note 5 | How, message | It never said why waiting works | 2how | "₹2,10,000 comes in on 20 January" |
| M11 | UX, trust | All | The page never said what Ripple will not do | none | New section, with three plain questions |
| M12 | WCAG 2.2.2 | Hero | Found on the new page: the signs swung for more than 5 seconds by themselves | after | They settle in under 5 |
| M13 | WIG, overlap | How | Found on the new page: "Paid Sun 31 Jan" touched the line, and the line ran through "Bank limit" | after | Both labels moved clear, at every slider position |
| M14 | WIG, overlap | Reports, footer | Found on the new page, tablets only: the stamp covered ₹1,45,000 and the list ran onto the floor | after | Both have room |

### Minor

| Id | Source | Section | Flaw | Fix |
|---|---|---|---|---|
| m1 | MWD | All | No description or share text | Added |
| m2 | WIG | All | Nine pictures without a size | All have one |
| m3 | WCAG 2.5.8, WIG | Hero, facts, footer | Links 26 to 43 px high | 44 px or more, except where a link sits inside a sentence |
| m4 | UPM, line length | How | A line of 83 letters | Under 80 |
| m5 | WIG | All | Dates and amounts broke across lines | They stay together |
| m6 | WIG | All | Slow taps and a grey flash on phones | Removed |
| m7 | EK | All | Hard cuts between sections | One brushed edge, everywhere |
| m8 | AI | Footer | Same picture as How it works, unchanged | Now its answer: the steel is back and the lamp is on. The name is painted across the end |
| m9 | WIG | Hero | On a phone the lower signs' backs cover part of the next sign | Left. A tap on the covered part closes the open one |
| m10 | UX, Fitts | How | On a 630 px high laptop "Show me" starts below the first screen of that section | **Open.** The wall, the line and the button share one picture; lifting the button would cover the line |
| m11 | MWD | Hero, or lower | Found on the new page: a slowed phone paused once, for 0.4 to 0.6 s, in three of four timed scrolls. It moved about: once each at the reports, the limits and How it works | **Open.** Two traced scrolls showed nothing longer than 0.08 s, so the cause is not known. First thing to check on a real phone |

## Final run

Every check above was run again on 22 December 2026 after the last change to the page, and passed. I looked at each section again and left the scores as they were.

## Not checked

- Safari, Firefox and a real phone. Everything here was measured in Chrome, with phone sizes imitated.
- A screen reader by ear. The names, roles and spoken updates were checked by script only.
- Anyone who has not seen the page before.
