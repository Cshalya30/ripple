# PROMPT 04 — Replace the textile demo with a corrugated box unit (owner: Chirantan reviews data)

Read: CLAUDE.md; run_B_users.md (must-have 1); `/rebrand-kit/reference/research/02_practitioner_findings.md`.

Build a new seeded demo business. Keep the engine untouched; only data, labels and fixtures change.
- Business: a fictional 3-ply/5-ply corrugated box unit in Peenya 2nd Stage, ~₹6 cr turnover, 1 corrugator line, ~35 workers. Fictional name (not a real firm), e.g. "Sri Ganesh Packaging Industries" — check it is not a prominent real company before using; prefer an obviously generic name.
- Suppliers: 4 kraft paper mills/traders (reels by GSM 120-180 and BF 16-22), starch/adhesive, stitching wire, printing ink, transport. Kraft = 75-90% of RM cost. Supplier credit 30-60 days; the RM supplier is "untouchable" (cannot be stretched).
- Customers: 8 buyers — FMCG distributor, pharma, auto components, e-commerce sellers, a food brand — paying 45-120 days against 30-day terms; one chronic late payer.
- Orders: sales orders in boxes with spec (ply, size, GSM), production needs reels; at least one order that stalls when a kraft lot isn't bought because a payment is late (this is the demo ripple chain).
- Bank: CC limit ₹1.5 cr, utilisation ~83%; stock + debtors for drawing power (prompt 05 uses this).
- **Rollback rule:** run `scripts/backup_db.sh` first. Do NOT delete the textile demo: rename its seed to `legacy_textile` and add the new one as `carton`, chosen by `DEMO_SEED` (default `legacy_textile` until PROMPT 10). Migrations additive only.
- Remove every textile word from rebrand surfaces and the `carton` seed: grep frontend (rebrand files), the carton fixtures, i18n, docs and README screenshots for: yarn, silk, zari, saree, boutique, fabric, dye, cotton, garment, Mahalakshmi, Kaveri Boutique. The `legacy_textile` seed and legacy baselines are the only allowed hits.
- Update rebrand tests and Playwright baselines. Leave the legacy baselines untouched; they must stay green.

Exit criteria:
- [ ] grep for the textile word list returns 0 hits outside `legacy_textile` and legacy baselines
- [ ] `DEMO_SEED=legacy_textile` still loads Mahalakshmi Fabrics; legacy suite green
- [ ] Today shows a box-trade ripple chain ending in a dated shortfall
- [ ] Chirantan has read the seeded parties/orders and confirms they sound like Peenya (note in PR)
