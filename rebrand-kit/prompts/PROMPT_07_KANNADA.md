# PROMPT 07 — Kannada (and tidy Hindi/Tamil) with native sign-off

Do:
1. Add `kn` to i18next. Extract every owner-facing string to keys (no inline English in owner routes). CI check: owner-route keys 100% present in `kn`.
2. Produce `i18n/kn_review.csv` (key, English, context, screenshot path, Kannada draft = empty) for a native speaker to fill. Claude may propose drafts in a separate column marked "machine draft — needs review", never shipped as-is.
3. Dates: `ಸೋಮ 18 ಜನ` style; digits stay 0-9; money via `formatPaise` (en-IN grouping).
4. Verdict sentences and WhatsApp templates in Kannada are hand-written by the native speaker, stored as templates with numbered slots.
5. Visual QA at 360 px for Kannada on Today, Collect & Pay, Login, WhatsApp mock.

Exit criteria:
- [ ] 100% owner keys in kn; native speaker name + date recorded in `i18n/SIGNOFF.md`
- [ ] No truncation in Playwright Kannada baselines
