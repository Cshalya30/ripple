# PROMPT 06 — App screens: IA, Today, Login, Collect & Pay, Munim, mobile

Read: CLAUDE.md; run_C_design.md §B.6-B.10; run_B_users.md must-kill list.

Do:
1. Navigation: exactly 5 destinations with icon + label (Today, Collect & Pay, Orders & Stock, Bank & CA, Ask Munim). Bottom bar on mobile, rail on desktop. Engine reachable only via "See why"/chain nodes and Settings › Advanced. Remove command bar from owner header (keep `/` shortcut for founders).
2. Today per §B.10: header with "Updated <time> from Tally", verdict card (status chip icon+word + sentence template), "See why" opening the ripple chain inline, ≤3 move cards each with ONE primary action (WhatsApp reminder / Hold order / Arrange cash), closed loop after action, week strip with exact rupees, limit card, provenance footer. Design and implement all 6 states: all-clear, watch, short, stale, empty/first-day, offline. Remove the contradiction of "you can cover everything" next to a red banner.
3. Ripple chain component: inline SVG + CSS, motion tokens from tokens.css, plays once per day on first view, "Replay" link, reduced-motion shows final numbered state. ≤4 KB. Expose a route `/_export/chain` that renders it 1920×1080 for video capture.
4. Login: light theme, AA contrast, language choice (ಕನ್ನಡ · हिन्दी · English) before sign-in, a named WhatsApp help contact.
5. Collect & Pay (Khata): keep the 45-day MSMED clock as a visible feature; remove tiny "Last 6" boxes; amounts exact.
6. Ask Munim: remove "AI service not configured" from users; if the LLM is unavailable, fall back to template answers silently and log it.
7. Hide dev status bar unless `?debug=1` or founder role. Replace run IDs with provenance text. Rename "Runway" → "Cash lasts till <date>"; drop "Day 0 of 90", "D34" from owner screens; demo mode shows a clear "Demo data" ribbon.
8. Mobile: test at 360×800 with Kannada and Tamil strings (1.4× length). No truncated money or labels.
9. Update Playwright baselines; enforce budgets from prompt 01 now. Every visual change must live under the rebrand theme (`[data-brand]` selectors or rebrand-only components behind `isRebrand()`), so `VITE_BRAND=legacy` still renders the old screens.

Exit criteria:
- [ ] 6 Today states visible in Playwright baselines (desktop + mobile)
- [ ] grep owner routes for: simulation, Monte Carlo, seed, run-, schema, Runway, "AI service" → 0
- [ ] axe: 0 serious; Today route ≤170 KB gz JS; LCP ≤2.5 s Moto G/Fast 4G
- [ ] Clean screenshots exported for the deck (Today verdict card, ripple chain PNG + 2 s MP4, WhatsApp message mock) into `rebrand-kit/exports/` by 2 Jan (Conceptiō R1 deck is due 3 Jan)
