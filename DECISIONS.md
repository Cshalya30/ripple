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
