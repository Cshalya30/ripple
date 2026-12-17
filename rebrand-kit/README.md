# Ripple rebrand kit v2 — start here (17 Dec 2026)

**The uncomfortable part first:** 11 prompts in 4 weekend days (19-20 Dec, 26-27 Dec, 2-3 Jan, 9 Jan) is more than two people finish. Plan to hit the **never-cut** list and treat the rest as a bonus. The rollback means a half-finished rebrand costs nothing: the old build stays live.

Built from:
- research 01-08 in `reference/research/` (academic, practitioner, palettes, effects, brand science, deck playbook, committee verdict);
- the **simulated** persona panel in `reference/personas/`. These personas are Claude simulations of public frameworks, not real people's views. Never quote them.

## The definite start
1. Unzip into the repo root as `/rebrand-kit/`.
2. **Before anything else**, open `brand/preview.html` in a browser to see directions A/B/C side by side. It's a rough render of the spec, not final art.
3. Read `ROLLBACK.md` (5 minutes).
4. In VS Code with Claude Code, paste `prompts/PROMPT_00_SAFETY_NET.md`. It tags `pre-rebrand`, creates `rebrand/main`, and writes no app code.
5. Run the prompts **in order**, one PR each, **into `rebrand/main`**. Don't start the next prompt until the previous PR's exit criteria are ticked and merged.

## The sequence
| # | Prompt | Owner | When | Exit (summary) |
|---|---|---|---|---|
| 00 | **Safety net**: tag `pre-rebrand`, `rebrand/main`, CLAUDE.md rules | Chirantan | Sat 19 Dec AM | Tag on origin, tests green, legacy deploy noted |
| 01 | Foundations: brand switch skeleton, **legacy screenshot lock**, CI, budgets | Parthiv | Sat 19 Dec | `VITE_BRAND=legacy` = pixel-identical old UI, CI green |
| 02 | Brand tokens A/B/C, grain/kraft/ring effects, Anek, money | Parthiv | Sun 20 Dec | `/_brand` renders A/B/C; contrast passes; zero "k" |
| 03 | **Website first** (Astro `/site`), grainy hero, ripple-chain section | Chirantan | Sun 20 Dec, 26-27 Dec | 3 preview URLs (A/B/C); LCP ≤2.0 s; CLAIMS.md |
| — | **Founders pick A/B/C** from `/_brand` + site previews; write it in DECISIONS.md #13 | both | by 26 Dec | — |
| 04 | Corrugated box demo data (textile kept as `legacy_textile`) | Chirantan | Sat 26 Dec | No textile word in rebrand; legacy seed still loads |
| 05 | CC limit + drawing power + printable stock statement | Parthiv | 26-27 Dec | Limit card on Today; A4 PDF; CA checked one sample |
| 06 | App screens: 5 destinations, Today (6 states), login hero, mobile | both | 27 Dec-2 Jan | Deck screenshots exported by **2 Jan** |
| 07 | Kannada (native speaker sign-off) | Chirantan | 2-3 Jan | Owner keys 100% `kn`, signed |
| 08 | Munim grounding + eval | Parthiv | 3 Jan / 9 Jan | 0 unsupported numbers in 60 questions |
| 09 | Simulated review panel (repeat after 03 and 06) | either | any time | Owner usability and trust ≥3.5 (internal only) |
| 10 | Freeze: one merge commit to `main`, tag, exports | both | Sat 9 Jan | Submitted before **10 Jan 11:59 AM** |

**Deck deadlines this kit serves:**
- Conceptiō R1 deck: **3 Jan** (needs PROMPT 06 screenshots by 2 Jan).
- Pitch Tank R2 deck + video: **10 Jan 11:59 AM**.
- Pitch Tank R1 (22 Dec) is text only. Do it Mon-Tue 21-22 Dec; the rebrand doesn't help it.

Deck rules, context and the screenshot evaluator are in `DECK_MASTER.md`. Paste that into the other Claude account.

## Rollback in one line
Don't like it? Set `VITE_BRAND=legacy` and redeploy. Want it all gone? Revert the one merge commit on `main`. Pitch-day disaster? Deploy tag `pre-rebrand`. Details are in `ROLLBACK.md`, and `scripts/rollback_check.sh` tells you where you stand.

## The definite end
Done when every box in `DONE.md` is ticked. Anything not in it is out of scope until after 5 Feb.

## Files
- `brand/tokens.css`: app content tokens (ledger light; night).
- `brand/brands.css`: A/B/C brand layer, with contrast table in the header.
- `brand/effects.css`: grain, kraft, flute and rings recipes.
- `brand/assets/`: device SVGs (starting points, not final logos).
- `brand/preview.html`: open it locally.
- `scripts/rollback_check.sh` (read-only) and `scripts/backup_db.sh`.
- `BASELINE.md`: filled in by PROMPT 00 and PROMPT 10.

## If you fall behind, cut in this order
1. Directions B/C previews (just build A)
2. Hindi and Tamil site pages
3. Night theme restyle
4. Engine restyle
5. Site divider band (section 7)
6. Ripple-chain animation (keep it static)
7. `/for-ca` page
8. Munim eval beyond 20 questions
9. Most screenshot tests (keep the legacy lock and Today)

**Never cut:**
- PROMPT 00 safety net and the legacy screenshot lock;
- money formatter;
- box demo data;
- drawing-power card;
- source labels and the Munim number check;
- CLAIMS.md;
- the freeze in PROMPT 10.
