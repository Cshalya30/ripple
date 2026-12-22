# Status

Branch `finish/v5`. Nothing is pushed or deployed.

| Phase | State |
| --- | --- |
| 1 Bank limit in the engine | Done |
| 2 The three answers | Done |
| 3 Tally import | Done. **Not yet tested on a real factory's file** |
| 4 Morning message | Done. Kannada and Hindi wording not yet checked by a fluent reader |
| 5 CA screen | Done. The statement layout has not been checked by a CA or against a bank's own form |
| 6 App look | Not started |
| 7 Finish the site | Not started |
| 8 Prove it | Not started |

## Next

1. Finish phases 4 to 8 in order.
2. **Only after all eight phases:** the Round 3 site brief, `Ripple - Core Files\ROUND_3_PROMPT.md`. Another Claude session passed it on, so read the
   file again and confirm it is wanted before starting. It works on `site/` here and leaves `ripple-site-v5` alone.

## Blocked or missing

- Corrected Word file (Kannada and Hindi): not in the folder yet. The site text stays marked as unchecked.
- WhatsApp number for "Join the pilot": not given, so the button will be hidden.
- **Tally import is not yet tested on a real factory's file.**

## How to run

```powershell
.venv\Scripts\python -m scripts.check
```

runs every test. The one command for the app and the site comes in Phase 8 (`START_HERE.md`).
