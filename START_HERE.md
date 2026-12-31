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

Before you begin: run `python start.py`. The website and the app open in two tabs. Laptop size works best on a projector.

**0:00, website, top of the page.** Scroll slowly; the camera flies over the valley. "Buyer A owes Rs 1,45,000 and does not pay on time. The factory still needs steel on Monday." The roof lifts off. "The steel is not paid for, a machine waits, and the order leaves 2 days late. On Monday 18 January the bank limit breaks, by Rs 1,39,550. Four days earlier, at 6:58 AM, Ripple gives the owner three ways out."

**0:30, website, "Guess what one late payment does."** Ask a judge to drag the dot, then press **Show me**. Press **Try your own numbers** and change the amount or the days. It works it out again.

**0:50, app, sign-in page.** Press **Try it with a sample Tally export**, then **Read the three sample files**. "These are three reports a factory can already export: who owes them, whom they owe, and stock. Ripple shows what it read, and lists any row it did not understand. Nothing is saved yet."

**1:10.** Press **Save to Ripple**. Today opens and says "Short on Monday". "The same day and the same amount as the website, but this time the app worked it out from the files."

**1:25.** Tap **Chase**, then **Cash**, then **Hold**. The line and the order date change.
- Chase: get Rs 1,45,000 from Buyer A by 18 January. Rs 5,450 is left under the limit.
- Cash: arrange Rs 1,39,550 by 18 January.
- Hold: buy the steel on 20 January. Order SO-0112 leaves 2 days late.

"Each one is tested by running the whole plan again. If an answer is not enough, Ripple says so."

**1:55.** Under Chase, press **Write the message**. "Ripple writes it. A person presses send."

**2:10.** Open **Bank**, then **Ready to ask the bank**. "This is a separate plan: the next 12 months, month by month, the way a bank reads it. If sales grow 20%, this factory passes its limit in May 2027." Move a slider. Press the download button for the two-page PDF. "The bank decides. Ripple gets the numbers ready."

**2:35.** Open **Everything**. "39 parts, each two taps or fewer from Today. The two that are not built yet say so."

**2:45.** Finish on what you want to test next: "It works on sample files. The next step is real records from a real factory."

The demo makes at most 6 fresh copies a minute. If it says to wait, wait a minute.

If the internet or the laptop fails: `site/stills/r4-final/scroll-20s.mp4` shows the website's opening, and `site/stills/r4-final/` has a picture of every screen.

The app is about to get a new look, so check these steps again after that.

## What is real

- The daily run: amount used, room left, first day over the limit and by how much, with drawing power. Money is kept in whole paise.
- Cash, Chase and Hold, each checked by a second run of the same engine.
- Reading Bills Receivable, Bills Payable and Stock Summary in Excel and XML, with a preview and a list of rows not understood.
- The morning message in English, Kannada and Hindi, written at the time you set (6:58 AM to begin with), while Ripple is running.
- The 12-month plan for the bank, worked out from past bills and the owner's own guesses, with a two-page PDF.
- The monthly stock statement, with Excel and PDF downloads.
- The facts on the website. Each one links to its source.

## What is sample

- Sample factory, its buyers, supplier, orders and every figure in it.
- The three Tally files, made by `backend/app/records/tally_samples.py`. They were built from Tally's published layouts, not taken from a real company.

## What is not proven or not built

- **Not yet tested on a real factory's file.** This is the biggest open question.
- The Kannada, Hindi and Tamil are drafts. The founder accepted the older Kannada and Hindi on 22 December 2026. Words added since, and all of the Tamil, have not been checked by anyone.
- The 12-month plan is a guess from past bills. No bank has checked it, and it does not count profit.
- PDF bills, other billing software, adding by speaking and calling a buyer: being built. The app and website say so.
- No CA has checked the stock statement format or the drawing power sum. Banks differ, so the margins are settings.
- Nothing is sent on WhatsApp by itself. See `docs/WHATSAPP_API.md` for what the official API needs and costs.
- No live connection to Tally. A person exports the files.
- **Join the pilot** is hidden, because there is no WhatsApp number yet. To show it, put the number in `site/web/src/config.ts` at `WHATSAPP`, digits only with the country code.
- Not put on the internet. It runs on this laptop.
- No users, partners or pilots yet.

## Where things are

| File | What is in it |
|---|---|
| `HANDOFF.md` | What changed in round 4 and what is needed from you |
| `SURFACES.md`, `FEATURE_MAP.md` | Every page and screen, and where each of the 39 features is |
| `STATUS.md` | What is done, what is next, what is blocked |
| `DECISIONS.md` | Every choice made for you, and why |
| `docs/KNOWN_ISSUES.md` | Known problems |
| `docs/TALLY.md`, `docs/WHATSAPP_API.md` | Research, with sources |
| `e2e/proof.mjs` | The browser test that uploads the files and compares the app with the website |
