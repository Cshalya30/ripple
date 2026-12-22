# Iterations

One entry per round: what the screenshots showed, what changed. Checks used every round: Playwright stills at 1440×900 and 390×844, Impeccable's critique rubric (read by hand, its engine was not run), the AI-look list in research/12, and `tools/contrast.mjs`, which measures text against the real pixels behind it.

## Hero, two directions

### Round 0: concept
- Dropped: an isometric green factory. groww.in already has an isometric green building scene on its homepage, so ours would have read as a copy.
- Kept: the shop floor as a photographic set, built from authored CC0 models (Poly Haven) and lit and baked in Blender.

### Round 1: Direction A, the painted line
| Seen | Changed |
|---|---|
| Wall read grey, not cream | Fill lights warmed in the scene |
| Lamp hung from nothing | The model's own chain links repeated up past the frame |
| Sample note sat on top of the cart wheels | Moved onto the wall, next to the numbers it describes |
| Phone: dead gap under the button, no reason to swipe | Late payment painted above the desk, rack edge shows at the right, "Swipe along the wall" |

### Round 2: Direction A, tapped states
| Seen | Changed |
|---|---|
| Flashcards covered the painted numbers | Cards now stand on the floor, below the line |
| Phone: card covered the button and ran 8 px off screen | Card docks to the bottom of the screen |
| Phone: ₹1,39,550 slid behind the button when swiped | One smaller line, below the button |
| Red figure 2.4:1 in the lamp shadow | Deeper red paint |

### Round 1: Direction B, the hanging boards
| Seen | Changed |
|---|---|
| Chains crossed the lettering on the phone | Boards hang from each other like a ladder |
| Props showed through the headline | Props moved back to the wall |
| White slivers on the back wall | Shutter door removed |
| Headline on a sunlit floor, 1.2:1 | Door light cut from 620 to 170 |

### Round 2: Direction B, tapped states
| Seen | Changed |
|---|---|
| Phone: smallest board's answer overflowed | Bigger back face, smaller heading |
| Phone: headline touched the red board | Scene lifted, headline one step smaller |
| Red board's back nearly empty and not tilted like the front | Larger text, same tilt as the board |

### Round 3: both, with final renders
| Seen | Changed |
|---|---|
| A, phone: lamp slid behind the paragraph when swiped | Lamp hidden on phones |
| B: headline still 2.8:1 on the lit floor | Floor burned darker in the picture, now 4.5:1 |

Result: no sideways overflow, no tap target under 24 px, every open card on screen, all text at or above WCAG AA at both sizes.

Still open: Kannada and Hindi on B's boards were written by Claude and need a native reader. Only the hero exists; the nav links go nowhere yet.

## Direction picked: A, with B's signs hung in its empty wall

### Round 4: merging them
| Seen | Changed |
|---|---|
| Right side of A's wall was empty | B's four enamel signs hung there, inside the same Blender scene, so they share its sun and cast shadows |
| Fill lights glared off the enamel and washed out two signs | Those lights no longer reflect in it |
| Red amount painted on the wall repeated the red sign | Painted amounts removed, the signs carry ₹1,45,000 and ₹1,39,550 |
| Chains would have run through the menu | Menu moved to the left, beside the logo |
| Phone: signs would slide behind the copy when swiped | Phone has its own picture, the whole story on one screen, no swiping |
| 1365×630: copy ran into the scene | Everything is sized from the picture, so it keeps its place at every width |
| Phone: bank limit label ran into the sun patch (3.0:1), sample note pale on the floor (3.9:1) | Label split over two lines in the shade, note darkened. Now 6.7 and 5.3 |

Result at 1440×900, 1365×630 and 390×844, plus layout checks at 1920, 1024, 820, 600 and 360 wide: no text touches a sign, no sideways overflow, all four signs turn over on screen, all text at WCAG AA. Page is `site/index.html`. The two original directions stay as `direction-a.html` and `direction-b.html`.

## Section 2: How it works (guess, reveal, try your own)

Idea: the "cash machine" is a real rack of steel and a press under a lamp on the same painted wall. When the payment is late the steel goes and the lamp goes out. The chart above it is the same marigold line as the hero, with the green paint edge as the bank limit.

Changed from the brief: `/anatomy` draws in SVG code. The founder's rule is no 3D modelled in code, so the machine is Poly Haven models rendered in Blender (`3d/scripts/scene_how.py`).

The sum is real, not scripted (`outcome()` in `site/index.html`). Sample factory, January 2027: ₹40,00,000 limit, ₹3,20,000 steel lot on Mon 18 January, another buyer's money on Wed 20 January. That gives the hero's figures: ₹1,39,550 over, order 2 days late. `tools/model_check.py` redoes it separately for all 952 slider positions: 0 mismatches.

### Round 1
| Seen | Changed |
|---|---|
| Lamp's shade blocked its own light, cart ran off the edge | Light moved below the shade, cart moved in |
| At ₹3,00,000 the red label hit the headline | Headline on one line, chart clears it |
| Line crossed the bank limit label and fell below the dates | Label moved above the paint edge, month-end figure changed |
| Dashed line had no name | "If paid on time" written beside it |
| Floor captions unreadable once the lamp is out | Captions are now tags, red when something slips |
| Red showed at ₹5,450 under the limit | Red only when the account is really over |

### Round 2
| Seen | Changed |
|---|---|
| "SO-0112" broke across two lines on phone | Kept together |
| Hero's floor blended into this wall | Dark slab edge between them |
| Tablet: controls spilled out of the picture, small labels | Controls sit below the picture, labels larger |

## Section 3: One message at 6:58 AM (cash, chase, hold)

Idea: the owner's desk from straight above in low sun. The phone shows the message as live text, in English, Kannada or Hindi. Tapping an answer redraws the chart on the clipboard, using the same sample factory and the same sum as section 2.

What the sum says: each answer is enough by itself. Cash stops exactly at the limit, chase leaves ₹5,450, hold leaves ₹14,450 at the lowest (Fri 22 January). So the message says "Any one of these is enough".

Scene: `3d/scripts/scene_desk.py`. Clipboard, paper, pencil, cup and saucer are Poly Haven models. The phone body and the tea surface are my own simple meshes, because the library has no phone. The screen and sheet are left blank in the render and filled by the page.

| Seen | Changed |
|---|---|
| "Do nothing" line vanished on white paper | Red dashes above the limit, cream below |
| Arranged cash never went back, line fell off the chart | Cash is returned when the buyer pays |
| Message small on desktop, a quarter of the screen empty | Text up from 16.5 to 18.5 |
| Phone: Kannada message ran past the picture | Picture made 60 px taller |
| Nothing on phone said to tap | Sheet starts with "Tap an answer." |

The Kannada and Hindi were accepted by the founder on 22 December 2026, not checked by an outside reader. They are in `web/src/i18n/strings.json`.

## Fix round: fork, bank limit, honest wording

| Asked | Done |
|---|---|
| Signs 3 and 4 are a choice | Backs, floor tags and the answer now say wait or buy. The forked signs were rendered on 22 December with the words as they stood, accepted by the founder that day, not checked by an outside reader |
| Bank limit on the edge | Label is painted on the green edge in the hero, How it works and the clipboard chart |
| Daily run and WhatsApp not proven in the repo | "Ripple is being built to..." everywhere; button is "Join the pilot" |
| Dead links | Pricing, Kannada, Hindi and "Get it on WhatsApp" links removed. Every link left lands on a section |
| Native readers | `Kannada and Hindi to check.docx` |

## Section 4: For CAs

The CA's desk from above. The stock statement is live: change stock, unpaid suppliers, debtors or the statement's age and the drawing power moves against the same sample factory's limit and usage. The 25% and 40% margins and the 90-day cut are sample bank terms and are labelled so. The three-month rule is RBI IRAC.

| Seen | Changed |
|---|---|
| Sheet a quarter empty on desktop | Type up from 19 to 21.5, taller rows |
| Limit label ran off the sheet on phone | Bar scale widened to ₹60,00,000 |
| Notebook had an emblem | Moved so it is out of the picture |

## Footer

Says plainly that pilot sign-up is not open and that the page shows samples. First version used the wall photo and showed ghost shadows of the signs, so it is plain green with the money line staying calm.

## Round 3, step 0: moved to Astro

The site is now an Astro project in `web/`, with three React parts: How it works, the morning message and the stock statement. The signs are a fourth, small one. Nothing visible changed. `tools/states.mjs` photographs 17 states at 1440×900, 1365×630 and 390×844, and `tools/states_diff.py` compares them pixel by pixel. What is left is drawing noise that the old page also shows against itself: at most 0.0054% of a picture, and no pixel off by more than 18 of 255. Stills are in `stills/r3-step0/`.

| Seen | Changed |
|---|---|
| If the screen changed width while the page was loading, the headline could keep the paint made for the other size. The old page had this too | The late picture is now ignored |
| A key pressed right after jumping to a section did nothing, because that section was still asleep | Every section wakes as soon as the page is idle |
| Hidden "Join the pilot" links were in the page | They are left out until there is a number |

The figures are in `web/src/data/factory.json`, the sum in `web/src/lib/model.ts` and every Kannada and Hindi word in `web/src/i18n/strings.json`.

## Round 3, steps 2 and 3: references and type

`REFERENCE_PATTERNS.md` has the ten sites. Type pictures are in `stills/type/`: open the five `compare-` files first.

44 font families were checked by reading the font files. The ₹ sign ruled out Barlow Condensed, Antonio, League Gothic, Mohave, Saira Condensed and Sofia Sans Condensed. Twelve were then set in the real headline.

| | Headline and body | ₹ | Figures line up in columns | Beside Kannada and Hindi |
|---|---|---|---|---|
| 1 | Anek, narrow and normal (now) | Yes | Yes | Same family, nothing to adjust |
| 2 | Big Shoulders, IBM Plex Sans | Yes | Body yes, headline no | Scaled to 85% and 94% to match letter height |
| 3 | Archivo, narrow and normal | Yes | Yes | Scaled to 93% and 93.5% |

| Seen | Changed |
|---|---|
| Option 2's headline took three lines and pushed the button onto the limit label | Scaled to 85%, heaviest weight |
| Option 2 ran off the side of the phone | Same fix. No heading is cut off in any option now |
| The word for Kannada broke apart in options 2 and 3 | A fault in the test, not the fonts. Fixed, and Chrome confirms Anek draws those letters |
| Option 3's words ran together | A little more space between words |

### Step 2 again, and the honest wording

Pictures: `stills/r3-wording/`.

| Seen | Changed |
|---|---|
| Four places said "being built" for things that now work on sample data | New wording in the hero, How it works, the CA section and the footer |
| The longer line in How it works ran onto the painted floor, contrast 4.1 | Shortened to one line. Lowest is now 4.7 |
| The longer hero text pushed the button onto the limit label on tablets | Tablets get the short sentence, as phones do |
| That first fix also hid the factory wall on tablets | Narrowed to the sentence only, and checked at 768, 800 and 900 |

Checks after the change: 96 of 96 in the browser proof, contrast, message, CA sums and keyboard all pass.

### Step 4: the flaw list

Pictures: `stills/r3-audit/before/` and `after/`. The full list is in `AUDIT.md`.

| Seen | Changed |
|---|---|
| The page took 12 seconds to show its largest picture on a slow phone | Smaller fonts and pictures, styles inside the page. Now 1.4 s |
| In How it works, "Paid Sun 31 Jan" touched the line and the line ran through "Bank limit" | On the first try the day labels went above the edge, which looked worse. A taller phone picture with labels under the line works |
| The signs swung for more than 5 seconds | More damping |
| On tablets the stamp covered ₹1,45,000 and the footer list ran onto the floor | Room made for both |

### Step 5: motion and craft

Pictures and video: `stills/r3-step5/`. The number at the front is the part of step 5 it shows.

| Seen | Changed |
|---|---|
| Sunlight turned the painted line peach | Its colour is brought back when the frames are converted |
| Frames that had not arrived yet left a blank | The bare wall and green paint are drawn until they do |
| The film ran at 20 pictures a second on a slowed phone | The wall words were laid out again on every frame. They now move as one picture, and it holds 60 |
| Phone frames were 40 minutes from done and half were already enough | The phone uses every second frame. Checked in motion and in stills |
