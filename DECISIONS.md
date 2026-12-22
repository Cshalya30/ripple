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
