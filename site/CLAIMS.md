# Claims register — every factual statement on the site

`scripts/check-claims.mjs` runs before every build. It fails when a `<Claim id="…">` in `src/` has no entry here, or
when an entry has no `Source:` line. Market numbers come only from the "verified numbers you may use" table of the
deck master (rebrand-kit, kept private). Status `live` means true of the product today; `planned` means it is being
built and must ship, or the copy must change, before the site goes to production. The check lists every `planned`
claim on each build so nobody forgets.

Banned (never on the site): "63.4M MSMEs", "Peenya 5 lakh workers", "CMA fee ₹15-50k", "7 languages", "AI risk
scores", any invented traction, customer logo or quote, and anything said by the simulated personas in rebrand-kit.

## Market and context (/about)

### delayed-dues
Text: Delayed payments owed to Indian MSMEs stood at ₹7.34 lakh crore in March 2024.
Source: GAME, FISME and C2FO report on delayed payments to MSMEs (March 2024 figure).
Status: live

### buyer-days
Text: Buyers pay small suppliers in about 73 days on average, against agreed terms of 0 to 30 days.
Source: Recordent 2026 study, as reported in the news.
Status: live

### kraft-share
Text: Kraft paper is 75 to 90% of a box maker's raw-material cost; kraft rose about 25% in ten weeks from mid-July 2026.
Source: Credit rating rationales of corrugated box makers (cost share); SICBMA (price rise).
Status: live

### limit-use
Text: Among rated box makers, median bank-limit use 83.5% (n = 10); debtor days 62 to 261.
Source: Credit rating rationales of 10 rated corrugated box makers, compiled by the founders.
Status: live

### hackathon
Text: Ripple began at the M# 2026 hackathon; team HitNRun placed in the top 10 of more than 500 teams.
Source: M# 2026 hackathon results (team HitNRun).
Status: live

### stage
Text: A working product, no paying users, no outside funding; piloting in Peenya from January.
Source: Founders, 17 Dec 2026. Update this line the day it changes.
Status: live

## Product (home, /for-ca)

### tally-exports
Text: Works with Tally exports; Ripple reads exports and never writes to the books.
Source: CSV import (backend/app/records/csv_importer.py); Tally exports parties, bills and stock as CSV/Excel. Direct Tally XML import is being built.
Status: live

### deterministic
Text: The schedule and shortfall are plain arithmetic; the same books give the same answer.
Source: docs/engine/CONTRACT.md (deterministic daily engine, contract simulation.contract.v1).
Status: live

### risk-method
Text: Late-payment likelihood replays each customer's own past delays many times and shows a range.
Source: backend/app/services/risk.py (sampling from each customer's payment history; not a trained model).
Status: live

### assistant
Text: The assistant only phrases numbers from the calculation; a check rejects any other number.
Source: backend/app/services/munim.py (read-only tools and the grounding check).
Status: live

### languages
Text: In English, Hindi or Tamil today, with Kannada on the way.
Source: frontend/src/lib/i18n.ts and backend/app/services/messages.py (en/ta/hi). Kannada is rebrand PROMPT 07.
Status: live

### morning-message
Text: One WhatsApp message every morning (8:30), in the pricing list and hero.
Source: Product plan. During the pilot the team sends it from the app's figures; automatic daily sending is not built yet.
Status: planned

### ca-printouts
Text: Printable stock statement and drawing-power sheet for the CA and bank.
Source: rebrand-kit PROMPT 05 (drawing-power card) — being built for the January pilot.
Status: planned

### pilot
Text: Piloting with box makers in Peenya from January.
Source: Founders' plan, 17 Dec 2026. Replace with named units only after written consent (name, unit, permission on file).
Status: live
