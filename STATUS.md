# Status

Branch `finish/v5`. Nothing is pushed or deployed.

| Phase | State |
| --- | --- |
| 1 Bank limit in the engine | Done |
| 2 The three answers | Done |
| 3 Tally import | Done. **Not yet tested on a real factory's file** |
| 4 Morning message | Done. Kannada and Hindi wording not yet checked by a fluent reader |
| 5 CA screen | Done. The statement layout has not been checked by a CA or against a bank's own form |
| 6 App look | Done. Kannada, Hindi and Tamil not yet checked by a fluent reader. Settings, Day by day, risk details, set-up, sign-in and legal pages are English only |
| 7 Finish the site | Done. The Kannada and Hindi on the signs and in the message are not yet checked by a fluent reader. "Join the pilot" is hidden until there is a WhatsApp number |
| 8 Prove it | Done on the sample factory. See `START_HERE.md` for what is real, what is sample and what is not built |

## Next

1. **When you are back:** the Round 3 site brief, `Ripple - Core Files\ROUND_3_PROMPT.md`. Another Claude session passed it on, so read the
   file again and confirm it is wanted before starting. It works on `site/` here and leaves `ripple-site-v5` alone.

## Blocked or missing

- Corrected Word file (Kannada and Hindi): not in the folder yet. The site text stays marked as unchecked.
- WhatsApp number for "Join the pilot": not given, so the button is hidden. Put it in `const WHATSAPP=''` in `site/site/index.html`.
- **Tally import is not yet tested on a real factory's file.**

## How to run

```powershell
python start.py
```

starts the app and the website and opens both. `START_HERE.md` has the demo script.

```powershell
.venv\Scripts\python -m scripts.check
```

runs every test (about two and a half minutes). The browser proof, with `start.py` running:

```powershell
cd e2e; node proof.mjs out
```
