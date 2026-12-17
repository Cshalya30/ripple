# PROMPT 09 — Run the simulated review panel on what you built (repeat after 03 and 06)

These personas are SIMULATIONS. Their output is for your own improvement only. Never quote them publicly.

Instructions to Claude Code:
1. Read `rebrand-kit/reference/personas/00_PERSONA_FRAMEWORK.md` (protocol + rubric).
2. Capture fresh screenshots (Playwright) of: site home (en, kn), Login, Today (all 6 states, mobile + desktop), Collect & Pay, Bank & CA printable, Ask Munim.
3. Run seats B5 (owner), B6 (CA), B7 (banker), C8 (product designer), C10 (vernacular type), D15 (performance) first. Then A1-A4 on the site home + `/about`.
4. For each seat: ≤200 words, rubric scores, top 3 changes, kill question. Write to `rebrand-kit/reviews/<date>_review.md`.
5. Produce a ranked fix list (max 10) mapped to files. Do not start fixing in the same PR.

Target before freeze: owner usability ≥3.5 and trust ≥3.5 on B5-B7 averages. Previous baseline (16 Dec, old UI): owner usability 1.75, trust ~1.7.
