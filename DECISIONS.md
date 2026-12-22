# Decisions taken while you were travelling

Newest phase last. Each line says what was chosen and why. Change any of them; most are settings.

## Set-up

- Work happens in a fresh clone, `ripple-app-v5`, on branch `finish/v5` from `main` (f1fc956). Your other copies and the original `ripple-site-v5` were not touched.
- `site/3d/polyhaven/` and `site/3d/renders/` are on disk but not in git, because they are large downloads and can be made again.
- `python -m scripts.check` runs every test. The parts run side by side; nothing is skipped.

## Phase 1: bank limit

- **An old stock statement warns; it does not cut the limit.** Only the bank cuts a limit. Making the app guess would show a false crisis.
- **No statement yet = the sanctioned limit is used, with a clear note.** The alternative was a limit of zero.
- **Debtor age is counted from the invoice date**, not the due date. Banks usually count from the invoice.
- **Interest is worked out daily and charged at month end**, rounded up to a paisa. Interest from before today is not known, and the app says so. The website leaves interest out, so app and site match to the rupee up to 30 January and differ on the 31st.
- **"Amount used today" is typed from the bank statement.** It resets the opening balance, so the app starts from the bank's figure.
- **When buyers will pay** is a setting: on the due date (default), or by habit (due date plus that buyer's middle delay, once three bills have been paid). The sample factory uses habit; that is how the 12 days late appears without being typed in.
- **"Buy" and "Wait" come from one run.** "Buy" shows the account if everything due is paid on its date. "Wait" is the first day the payment fits.

## Phase 2: Cash, Chase, Hold

- **Each answer is judged from today to 30 days after the first day over.** A break after that is shown separately, because one phone call cannot fix a gap months away.
- **Chase asks for money already due first, with the fewest calls**, up to three bills together. Bills not yet due are used only when nothing else works, and the app says it is asking early. Disputed bills are never the answer.
- **Hold moves only purchases**, never a bill for goods already received. It picks the one that delays orders least. For goods on credit it moves the delivery date.
- **"The cash can go back on" comes from the engine** (20 January for the sample, when money arrives). The website used to assume it goes back when Buyer A pays.
- **"Move it to 20 January" really moves the purchase** in the records, after a second tap.
- **The five fixed terms are now settings** (Settings, "Terms you can offer or get"). The old values stay as the starting values. A 0% discount hides that offer.
- Businesses with no bank account get the same three answers, against the cash they have.

## Phase 3: Tally import

- **You choose which report a file is.** If the file is clearly another report, it is refused with the reason.
- **A Tally list is treated as complete.** Open bills that are not in it can be closed (on by default, shown first). A bill that could not be read is never closed.
- **Closed bills get no paid date**, because the export does not give one and a guess would teach Ripple a false paying habit.
- **Overdue buyer bills with no promised date** are expected 60 days from today unless you change it. Counting them as paid today would hide a breach.
- **Stock value is kept exactly as Tally gives it**, not worked back from a rounded rate.
- **Old `.xls` files are refused** with a request to export as `.xlsx`.
- **Upload limits:** 8 MB for Tally, 2 MB for CSV, 256 KB for everything else.
- The upload screen shows each file as it is read and saves nothing until "Save to Ripple". Bills and stock that Tally no longer shows are closed only if the box is ticked. It is ticked by default, because a Tally outstanding report is the full list.
- The sign-in page now opens with "Try it with a sample Tally export". It makes a private copy of the sample factory with no bills and no stock, so the upload is what brings the breach day up.

## Phase 4: morning message

- A small clock inside the server writes the message. It needs no Windows task and stops with the app. If the laptop was off at 6:58, the message is written when Ripple starts.
- One message a day per business. It is not rewritten by itself when records change: the screen says so and offers "Write it again".
- The message offers only the answers that were proved enough. If none is, it says to speak to the bank and the CA.
- "Open in WhatsApp" opens a chat picker with the text typed in. No number is stored for it, and nothing is sent by Ripple.
- Demo copies are skipped by the clock and get their message when somebody presses the button.
- WhatsApp rupee prices came only from third parties, so `docs/WHATSAPP_API.md` marks them as not checked against Meta.

## Phase 5: CA screen

- A CA signs in with their own account (new role, CA). They see a client only after the owner adds their email on Bank and CA. They can open statements, the limit and the amount used, and nothing else.
- One statement a month. A draft starts from the records at month end, or today for the running month. Any figure and any margin can be changed; the server works drawing power out again and the records' own figure stays visible beside a changed one.
- Only a statement marked "given to the bank" changes the forecast. Ripple sends nothing to a bank.
- The Excel file holds values, not formulas, so the figures are the server's and show in a phone preview. A name that starts with = is written as plain text.
- The PDF uses the site's Anek fonts, so buyer names in Kannada, Hindi and Tamil print correctly. The files themselves are in English.
- Every page of both files says "Draft for CA review", also after it is marked as given, because no CA signs inside Ripple.
- "Open the sample CA desk" makes three sample clients: one in order, one with an old statement, one above drawing power.

## Phase 6: app look

- Cream is the default look for new businesses. Dark and Warm stay as choices under More.
- One type family (Anek) for words and figures, the same as the site. IBM Plex Mono was removed, so phones download less.
- Five places in the menu. The older screens (next 90 days, risk and loans, day by day, Tally export, search, settings) are under **More**. Nothing was deleted and
  the old addresses still work.
- Red is only for trouble: short, late, over the limit. An ordinary payment is plain text now, not red.
- With a bank limit, Today shows the room left and the day the limit breaks. The older cash strip and guard box show only for a business without a bank limit.
- Ask Ripple answers limit questions from the same run and the same words as Today and the morning message. In Tamil that one answer is in English for now.
- "Slow stock" is claimed only when stock use has been recorded for 60 days. A fresh Tally export has no such record.
- The Chase draft asks for the money by the day it is needed, not the due date.
- "Net today" left out the bank money already used. The sum is now written out in full.
- The browser scripts in `e2e/` were updated to the new names. No check was removed.
- Kannada is machine drafted, like the Hindi and Tamil. A fluent reader must check it.
- Settings, Day by day, risk details, set-up, sign-in and the legal pages are still in English only.

## Phase 7: finish the site

- The forked signs were rendered once, on this laptop, with the current Kannada and Hindi. The Word file in the folder is still the uncorrected one, so
  **the words on the signs are unchecked**. If they change, the signs must be rendered again (`site/3d/next_signs/README.md`).
- The empty lower half of the phone now shows what happens after a tap: a cash plan, the draft to Buyer A, or the moved purchase. The words match the app's own drafts.
- The footer shows the same workshop with two plain lists: what works on sample files, and what is still to prove or build.
- "The full limit is open" is now the amount still free.
- No WhatsApp number was given, so every "Join the pilot" button is hidden and the first button says "See how it works". To switch them on, put the number in
  `const WHATSAPP=''` in `site/site/index.html`. Owners and CAs get different ready-typed messages. Tested with a dummy number, not a real one.
- Facts uses three rows marked verified at the primary source in `Ripple_verified_dataset.xlsx`.
- Two of them cited RBI's circular of 1 April 2025. RBI issued newer Directions on 28 November 2025, updated 1 October 2026, and both rules are still in them. The site
  cites the newer document. The dataset itself was not edited, so those two rows need the new reference.
- "Cash" on the sheet now goes back on 20 January, the day the account no longer needs it, as the app says. Before, the site kept it until Buyer A paid.
- "Ripple writes this each morning. You press send." replaces "the message Ripple is being built to send", because the app does this now. Nothing on the site says that Ripple
  sends by itself.

- On phones and small tablets a sign grows when it is turned over, so the words on its back fit. The intro on phones is one line shorter for the same reason.

## Phase 8: prove it

- `python start.py` starts both. The demo's calendar is fixed at Thursday 14 January 2027, in its own database file, with no outside AI service, so the app and the site always
  tell the same story. `--real` uses today's date and your own records.
- The site does not link to the app, because the app is not on the internet. The demo script opens both.
- `e2e/proof.mjs` uploads the three sample files in a real browser, reads the figures off both screens and compares them with the figures in your brief. The figures are written
  only in that test, never in the app or the site.
- The sign-in page did not match the site, so it was redone: sign-in on cream, samples on green. The old moving rings and orange glow are gone.
- On phones the cookie note sits under the page instead of over the sample buttons.
- Purchases now shows "due 18 Jan" under the likely payment date. Before, it showed only 20 January, which looked like a disagreement with Today.
- Code and security review, found and fixed:
  - A Tally workbook with a second sheet: its rows were skipped without a word, and bills on it could have been marked as settled. They are now listed, and never treated as settled.
  - A file with one very long cell, or a huge character code, could hang or crash the reader. Both now end at once with a reason.
  - A hidden control character in a name would have broken the Excel statement.
  - "Write today's message now" had no limit on how often it could be pressed.
- The old textile demo (Mahalakshmi Fabrics) still has "Carton" as a packing material. It is a stock item in the old sample, not part of the brand, and tests depend on it.
- The page router (React Router 6) had published security holes with a fix only in version 7, so it was upgraded. The packages the app ships now have no known holes.
  The build tools (vite, vitest) still have some. They run only on this laptop when the screens are built or tested, and fixing them needs a bigger upgrade, so they were left.
- Your README had pictures of the old look and still said "Munim". It now has new pictures and says "Ask Ripple". The old picture files are still in the folder.
- For Round 3: Astryx is not used on the site. It stays a possible component library for the app, to be looked at then.

## Round 3: the website

- **Kannada and Hindi:** the wording that existed on 22 December 2026 is accepted by the founder, not checked by an outside reader. The founder said so in another Claude session,
  which passed it on here. Any Kannada or Hindi written after that is not covered and will be listed at the final review. Tamil, in the app only, was not mentioned, so it stays unchecked.
- The new site is in `site/web`. The old single page, `site/site`, is still there and unused, so you can compare. It can be deleted after your final review.
- `python start.py` now builds the website as well as the app. It still works offline after the first run.
- The app's test reads the sample figures from the same file the site uses, so the two cannot drift apart.
- Astro sends anonymous usage figures to its makers. `start.py` switches that off.
- Design tools: UI UX Pro Max is a Claude plugin on this laptop, and the Vercel and extract-design-system skills are in your Claude skills folder. None of them is part of Ripple's code.
- extract-design-system could not download its own browser, so a temporary copy of it was pointed at the Chrome already installed. The installed skill is unchanged and may hit the same problem again.
- **Font: Anek, chosen by the founder on 22 December 2026.** The two others shown were Big Shoulders with IBM Plex Sans, and Archivo. All sizes now come from one scale that grows with the screen.

### More ideas from the ten sites

You asked, through the other Claude session, for every good idea to be used, not one per site. These are chosen, not built. Most belong to steps 4 and 5, after the font.

| Idea | Source | Reason |
| --- | --- | --- |
| A sum you can edit as a sentence | blackalgo.com | An owner reads a sentence faster than two sliders |
| Show the three Tally reports going in | ramp.com | The page never shows what a Tally export is |
| Plain questions at the end | ramp.com, ugly.cash | They answer the doubts that stop someone |
| Say what Ripple will not do | zerodha.com | Limits earn trust |
| The wall stays, day 0 becomes day 12 | groww.in, fulcrumpro.com | Cause and effect stay in one view |
| A strip of days | goodface.agency | Shows how one late payment moves an order |
| RIPPLE painted across the last wall | ugly.cash | Ends on the wall the page began with |
| Three facts on one ruled line | stripe.com | Rhythm without cards |
| The marigold line shows how far down you are | tervik.in | One line does both jobs |
| A clear focus ring everywhere | stripe.com | Keyboard users can see where they are |

- **Two more skills, read and followed but not installed.** Capture Design and modern-web-design looked safe. Claude Code's permission check refused to add them to your Claude skills folder, so I left it.
  The ten guides follow Capture Design's method by hand. They are shorter than the 600 to 1,000 words it suggests, because only public pages were seen.
- modern-web-design also suggests glass effects and custom cursors. Both are left out: glass is on your banned list, and a custom cursor makes the page harder to use.
- Directory pages such as uichemy and mcp.so list skills already here, so nothing was taken from them.

### Honest wording

- "Being built" is gone from the site for the daily sum and the stock statement. It now says "works on sample data, not yet proven with a real factory".
- The footer adds the morning message in English, Kannada and Hindi to what works. A real factory's file, a CA's check, WhatsApp sending by itself and a live Tally link stay under "Still to prove or build".
- Settings in the app said WhatsApp and SMS alerts were "coming soon". It now says Ripple does not send them, and that you press send for the morning message.
- No Kannada or Hindi wording changed.

### The nine fixes

What was wrong, and why. Pictures of before and after are in `site/stills/nine-fixes/`.

| Fix | Cause | Now |
| --- | --- | --- |
| 1 Bank chart | It said "if every bill is paid on time" but drew each buyer's usual habit | Two lines, each with its own label. Paid on time leaves ₹5,450 on 18 January |
| 2 Which buyer | "Do today" and Ask Ripple looked only at overdue bills. Buyer A's bill is due on 15 January, so they missed it | Buyer A everywhere. Buyer D is "Overdue, but not enough on its own" |
| 3 Risk | 72 or 69: the draws depended on each copy's own record numbers. 68 or 69: 68.5% was rounded down in one place and up in another | One run, one rounding rule: 69% on every screen |
| 4 Ways to fix it | Options were never tested against the limit, and the discount went to the most overdue bill | Only those that hold are listed. The rest sit under "Helps, but not enough". No discount on an overdue bill |
| 5 Why waiting works | It was not said | "₹2,10,000 comes in on 20 January", in the app, How it works, the Hold answer and the back of the sign |
| 6 Today | Cash, Chase and Hold looked like table rows | They are the largest things on the screen |
| 7 Developer words | They came from the working screens | Real dates and plain words. The overlapping labels were both at zero, so they are now one |
| 8 Advanced | | The next 90 days and Day by day moved there. The textile sample is out of the demo; its records stay for the tests |
| 9 Tests | | `tests/test_one_story.py` and `frontend/src/one_story.test.tsx` fail if 1 to 4 come back |

Choices made on the way:

- "Enough" means the account stays inside the limit for the next 30 days.
- Selling a bill to a finance company is offered on a bill that is not overdue, when there is one.
- Links into Day by day were removed from the everyday screens, since it is now under Advanced.

### Step 5: motion and craft

- **GSAP was added to the site.** It is free, and the film needs one clock for the scroll, the camera, the words and the line. It loads after the page is ready.
- **The film is 144 pictures rendered in Blender from the same wall, 72 of them on a phone.** Each picture is slid between places, so half the number moves just as smoothly for half the data. The camera moves along it as you scroll, the sun crosses the wall from Thursday 14 to Wednesday 27 January, and the line climbs over the limit and comes back down. Day labels are real text, not part of the picture.
- The painted words on the wall are laid out once and then moved as one picture. Laying them out on every frame held a slowed phone to 20 pictures a second. It now holds 60.
- With less motion asked for, on a slow line, with data saving on, or in a very tall window, the still picture stays.
- Sunlight bleached the painted line to peach in the render, so its colour is brought back to marigold when the frames are converted. Nothing else in them is retouched.
- **Chain sound: left out.** Off by default means almost nobody would hear it, and it needs one more button in the hero.
- The marigold line runs through every section on laptops and phones. Between 761 and 1080 px wide the sections stack differently and it had no clean path, so it is hidden there.
- Between sections there is one move only: a dark edge is brushed across, then the heading is painted on. Nothing fades up.

| Extra idea, now built | Source | Reason |
| --- | --- | --- |
| The sum is a sentence you can type into | blackalgo.com | An owner reads a sentence faster than two sliders |
| Three Tally reports, as one ledger | ramp.com | It shows what goes in. The rows are the sample factory's own, and a test compares them |
| "Ripple will not", and three plain questions | zerodha.com, ramp.com | Limits earn trust |
| The wall stays while the days pass | groww.in, fulcrumpro.com | Cause and effect in one view |
| The name painted across the last wall | ugly.cash | It ends where it began |
| Three facts on one ruled line | stripe.com | Each part of the line is ruled to its own figure |
| The line shows how far down you are | tervik.in | One line, two jobs |
| A ring nobody can miss | stripe.com | Keyboard users |
| The steel is back on the rack in the footer | Ripple's own | It is the end of the story |

A strip of days was left out as a separate piece. The day marks along the wall in the film do that job.
