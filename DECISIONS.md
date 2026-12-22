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
