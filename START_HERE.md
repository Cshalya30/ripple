# Start here

## Run everything

Open a terminal in this folder and run:

```
python start.py
```

It starts the website and the app on this laptop and opens both in your browser. The two addresses are printed in the terminal, normally:

- App: http://localhost:8000/app
- Website: http://localhost:8001

If a number is taken, it uses the next free one and prints that.

The first run on a new laptop needs Python 3.14, Node 22 or newer and the internet, because it installs what is missing. After that it works offline. Press Ctrl+C to stop.

| Command | What it does |
|---|---|
| `python start.py` | The demo. The app's calendar is set to 14 January 2027, so it tells the same story as the website. |
| `python start.py --real` | Your own records and today's date. Kept in a separate file, so the demo never touches them. |
| `python start.py --check` | Starts both, checks that they answer, and stops. |

## 3-minute demo

Before you begin: run `python start.py`. The website and the app open in two tabs. Make the app window phone-sized if you can.

**0:00, website, top of the page.** "One buyer pays 12 days late. Rs 1,45,000. The steel for the next order is due on Monday. The owner has two bad choices: wait, and the order slips; or buy, and the bank limit breaks." Tap a sign to turn it over.

**0:25, website, How it works.** Press **Show me**. "On 18 January this factory is Rs 1,39,550 over its limit. Change the amount or the days and it works it out again."

**0:45, app, sign-in page.** Press **Try it with a sample Tally export**, then **Read the three sample files**. "These are the three reports a factory already has in Tally: who owes them, whom they owe, and stock. Ripple shows what it read, and lists any row it did not understand. Nothing is saved yet."

**1:10.** Press **Save to Ripple**. Today opens. "Monday 18 January, Rs 1,39,550 over. The same day and the same amount as the website, but this time the app worked it out from the files."

**1:25.** Tap **Cash**, then **Chase**, then **Hold**.
- Cash: arrange Rs 1,39,550 by 18 January.
- Chase: get Rs 1,45,000 from Buyer A by 18 January. Rs 5,450 is left under the limit.
- Hold: buy the steel on 20 January. Order SO-0112 leaves 2 days late.

"Each one is tested by running the whole plan again. If an answer is not enough, Ripple says so."

**2:00.** Under Chase, open the message to Buyer A. "Ripple writes it. A person presses send."

**2:15.** Open **Bank and CA**. Press **Draft January 2027** under Stock statement. "This is the monthly statement for the bank, with drawing power worked out. The CA can change any figure. It says Draft for CA review until the CA is done." Press **Download Excel** or **Download PDF**.

**2:40.** Finish on what you want to test next: "It works on sample files. The next step is a real Tally export from a real factory."

To show the CA's side: sign out, then **Open the sample CA desk**. One client is above drawing power and one has an old statement.

The demo makes at most 6 fresh copies a minute. If it says to wait, wait a minute.

## What is real

- The daily run: amount used, room left, first day over the limit and by how much, with drawing power. Money is kept in whole paise.
- Cash, Chase and Hold, each checked by a second run of the same engine.
- Reading Bills Receivable, Bills Payable and Stock Summary in Excel and XML, with a preview and a list of rows not understood.
- The morning message in English, Kannada and Hindi, written at the time you set (6:58 AM to begin with), while Ripple is running.
- The CA's client list and the stock statement, with Excel and PDF downloads.
- The facts on the website. Each one links to its source.

## What is sample

- Sample factory, its buyers, supplier, orders and every figure in it.
- The three clients on the sample CA desk.
- The three Tally files, made by `backend/app/records/tally_samples.py`. They were built from Tally's published layouts, not taken from a real company.

## What is not proven or not built

- **Not yet tested on a real factory's file.** This is the biggest open question.
- The Kannada and Hindi words, on the signs, on the website and in the app, were accepted by the founder on 22 December 2026, not checked by an outside reader. The Tamil in the app has not been checked by anyone.
- No CA has checked the stock statement format or the drawing power sum. Banks differ, so the margins are settings.
- Nothing is sent on WhatsApp by itself. See `docs/WHATSAPP_API.md` for what the official API needs and costs.
- No live connection to Tally. A person exports the files.
- **Join the pilot** is hidden, because there is no WhatsApp number yet. To show it, put the number in `site/web/src/config.ts` at `WHATSAPP`, digits only with the country code.
- Not put on the internet. It runs on this laptop.
- No users, partners or pilots yet.

## Where things are

| File | What is in it |
|---|---|
| `STATUS.md` | What is done, what is next, what is blocked |
| `DECISIONS.md` | Every choice made for you, and why |
| `docs/KNOWN_ISSUES.md` | Known problems |
| `docs/TALLY.md`, `docs/WHATSAPP_API.md` | Research, with sources |
| `e2e/proof.mjs` | The browser test that uploads the files and compares the app with the website |
