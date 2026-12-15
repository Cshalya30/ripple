## What and why

## How it was tested

- [ ] `python -m pytest tests -q`
- [ ] `cd frontend && npm run build && npm test`
- [ ] Added or updated a test for the change

## Checklist

- [ ] Money fields are `*_paise` integers; no money maths in the browser
- [ ] Queries are scoped by the signed-in business
- [ ] Docs updated (README, `docs/`, `.env.example`) if behaviour or configuration changed
- [ ] No claim in the docs that the code does not support
