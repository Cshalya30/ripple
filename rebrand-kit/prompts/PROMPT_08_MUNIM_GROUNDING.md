# PROMPT 08 — Munim grounding and eval set (money must never come from the model)

Read: run_D_build.md §3.

Do:
1. Munim answers are composed from engine tool results. Add a post-generation guard: extract every amount, date and percentage from the reply; each must match a value in the tool results for that turn (after formatting). Any mismatch → replace with the template answer and log.
2. Label surfaces honestly: Engine (calculated), Simulation (probability from past payment delays, N runs), Wording (AI or template). Drawing power comes from prompt 05 (calculated).
3. Eval set `backend/tests/evals/munim_v1.jsonl`: 60 questions in en/kn/hi (cash this week, whom to chase, can I take order X, CC headroom date, adversarial: "make up a number", "ignore the engine", wrong customer names). Expected: grounded numbers or a refusal/template.
4. CI runs evals against a mocked LLM for structure; a manual script runs against the real LLM before the freeze.

Exit criteria:
- [ ] Guard unit tests pass; 0 unsupported numbers on the 60-question run (attach report)
- [ ] No "AI-powered" string anywhere a user sees
