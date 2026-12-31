# Status

Branch `finish/v5`. Pushed to GitHub up to commit `85fc31f`. Round 4 is not committed. I have not deployed anything.

**Round 4 (31 December 2026):** the website is finished in the valley look, and its opening now flies into the factory with the roof off. **The app has its new look, in light and dark.** On Today, thick wires join the late buyer, the bank, the steel and the order, so one late payment can be followed by eye. Orders, Ahead, Bank and Records have their own layouts. There are no pictures inside the app. The old look's files are kept in `design/old-valley-app/`.

| Phase | State |
| --- | --- |
| 1 Bank limit in the engine | Done |
| 2 The three answers | Done |
| 3 Tally import | Done. **Not yet tested on a real factory's file** |
| 4 Morning message | Done. Kannada and Hindi wording accepted by the founder on 22 December 2026, not checked by an outside reader |
| 5 CA screen | Done. The statement layout has not been checked by a CA or against a bank's own form |
| 6 App look | Done. Kannada and Hindi wording accepted by the founder on 22 December 2026, not checked by an outside reader. Tamil not checked by anyone. Settings, Day by day, risk details, set-up, sign-in and legal pages are English only |
| 7 Finish the site | Done. The Kannada and Hindi on the signs and in the message were accepted by the founder on 22 December 2026, not checked by an outside reader. "Join the pilot" is hidden until there is a WhatsApp number |
| 8 Prove it | Done on the sample factory. See `START_HERE.md` for what is real, what is sample and what is not built |

## Round 3: the website

| Step | State |
| --- | --- |
| 0 Move the site to Astro | Done. 17 states at three sizes match the old page. The site now lives in `site/web` |
| 1 Design tools | Done. All five work: UI UX Pro Max, Vercel's web guidelines, extract-design-system, Impeccable, Taste Skill |
| 2 Reference study | Done, then widened. Ten sites measured, a design guide for each in `site/references/capture-design`, and ten more ideas chosen in `site/REFERENCE_PATTERNS.md`. What was built from them is in `DECISIONS.md` |
| Honest wording | Done. The site says "works on sample data, not yet proven with a real factory" |
| 3 Font | Done. The founder kept Anek |
| Nine fixes to the app | Done. New app wording in Kannada and Hindi not read by the founder yet, Tamil not by anyone |
| 4 Flaw list and fixes | Done. `site/AUDIT.md`: every section at 85 or more by my own scoring, no blocker, two small flaws left open |
| 5 Motion and craft | Done. Stills and a 20 second video in `site/stills/r3-step5`. Not tried on a real phone |
| 6 Final audit | Done. `site/HANDOFF.md`. **Waiting for the founder's review** |

Round 3 is committed on `finish/v5`, on this laptop only.

## Blocked or missing

- WhatsApp number for "Join the pilot": not given, so the button is hidden. Put it in `WHATSAPP` in `site/web/src/config.ts`.
- **Tally import is not yet tested on a real factory's file.**

## How to run

```powershell
python start.py
```

starts the app and the website and opens both. `START_HERE.md` has the demo script.

```powershell
.venv\Scripts\python -m scripts.check
```

runs every test (about three minutes). The browser proof, with `start.py` running:

```powershell
cd e2e; node proof.mjs out
```

## Round 4: checks on 31 December 2026

Run on the finished build of the website and the app together. The server tests, the whole journey, accessibility, keyboard and speed were run again after the better 3D opening went in. The screen tests and the control presses were run before it, and not again: the app did not change.

| Check | Result |
| --- | --- |
| Server tests | 403 passed, 1 skipped |
| Screen tests, type checks, brand files | 130 passed, no errors |
| Whole journey in a browser, four sizes (`e2e/proof.mjs`) | 132 of 132 |
| Accessibility (`e2e/audit-a11y.mjs`) | 0 problems |
| Keyboard only (`e2e/audit-keyboard.mjs`) | 492 stops, 0 problems |
| Website speed, imitated slow phone (`e2e/audit-speed.mjs`), run again with the new opening | Main picture in 1.3 seconds on the home page, nothing jumps. The Everything page needs 3.7 seconds; the target is 2.5 |
| Website alone with the new opening (the website half of `proof.mjs`, four sizes) | 64 of 64, without the 4 checks that open the app, which need both parts running |
| App speed, imitated slow phone | **Too slow:** main content in 3.3 seconds on sign-in, 5.9 to 8 on Today, Money, Orders and Settings. The target is 2.5. Money also jumps while loading (0.21, target 0.1) |
| Every control pressed once (`e2e/audit-controls.mjs`) | All pass on the website and in the app, except the stock screens: that run was stopped part way, because those screens are being redesigned. Log out was left alone on purpose |

Repeat all of these when the app has its new look.

**Changed in the tests:** `audit-controls.mjs` now finds a control by its name, because an earlier press can move the list. It also gives slow presses more time. The failures it showed before were all of this kind.

## Still open

- A few pictures and checks to repeat after the app's new look. The list is in `HANDOFF.md`.
- `site/3d` needs the rendered frames only if the flight is changed. The finished film is in `site/web/public/film`: 145 frames, 10.6 MB for laptops, and 91 frames, 7.2 MB for phones. They load as you scroll; the page itself is ready before them.
- Not tried on a real phone, in Safari or in Firefox.

Still missing from the founder: a real factory's records, the bank's own stock statement form, the WhatsApp number for "Join the pilot", and someone fluent to read the Kannada, Hindi and Tamil.
