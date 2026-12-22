# Status

Branch `finish/v5`. Nothing is pushed or deployed.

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

Round 3 is not committed. The last commit is the end of phase 8.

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
