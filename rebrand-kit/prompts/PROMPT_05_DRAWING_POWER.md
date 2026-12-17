# PROMPT 05 — CC limit, drawing power, printable stock statement

Why: every investor and gatekeeper seat flagged the missing CC/drawing-power model as the trust and business gap (run_A_investors.md consensus 2; run_B_users.md must-have 2 and 5).

Read: CLAUDE.md; run_B_users.md (banker section); run_C_design.md §B.10 item 5.

Do (backend first, then UI):
1. Model: `BankLimit` (sanctioned limit, interest, margin % on stock, margin % on receivables, receivable age cutoff days default 90, statement date). Settings UI to enter them from the sanction letter. All values configurable; NO hardcoded bank rules (they vary by bank — show a note "Confirm with your bank").
2. Drawing power = (eligible stock value × (1 − stock margin)) + (receivables ≤ cutoff days × (1 − receivable margin)), capped at sanctioned limit. Pure function, integer paise, unit-tested with worked examples.
3. Engine integration: project CC utilisation per day across the horizon; the date utilisation would exceed min(limit, drawing power) becomes a first-class event the Today verdict can cite.
4. Today "Limit card" exactly as run_C_design.md §B.10 item 5.
5. Printable A4 (black and white safe) "Stock statement and drawing power" under Bank & CA: header with business, bank, period; stock by category qty × rate; receivables aged 0-30/31-60/61-90/>90; DP calculation shown line by line; footer "Prepared by the borrower from own books on <date>. Not bank-verified." Export PDF.
6. Never print scenario/what-if numbers: printable is disabled while a scenario is active.

Exit criteria:
- [ ] DP function tests (≥8 cases incl. cap, zero stock, all receivables >90 days)
- [ ] Today shows limit used, DP, headroom and the crossing date
- [ ] PDF prints legibly in greyscale; a CA has looked at one sample (note who, in PR)
- [ ] Scenario mode cannot print
