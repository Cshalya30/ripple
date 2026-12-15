# Ripple frontend

React 18 + TypeScript (strict) + Vite 5. In production the built app (`dist/`) is served by the FastAPI backend from the
same origin, so there is no separate frontend deployment.

## Run

```bash
npm ci
npm run dev        # http://localhost:5173, proxies /api to http://127.0.0.1:8000
npm run build      # tsc -b && vite build -> dist/ (this is also the type check)
npm test           # vitest run
```

Start the backend first (`uvicorn backend.app.main:app` from the repo root); the dev server only proxies to it.
Vite cannot build or test from a path that contains `#`.

## Where things are

| Path | What lives there |
| --- | --- |
| `src/App.tsx` | Routes: `/login`, `/setup`, `/privacy`, `/terms`, and `/app/{today,engine,book,khata,orders,inventory,settings}`. Supervisors cannot open the money pages. |
| `src/pages/` | One file per screen. |
| `src/engine/` | The Engine screen's views: flow, network, timeline, decisions, inspector, scenario bar. `model.ts` and `router.ts` hold pure logic with tests. |
| `src/guard/` | Risk & Finance tab (Book > Risk & Finance): risk panels, simulated futures, the "if I make this payment" check. |
| `src/components/` | Shared UI: shell, Munim assistant, reminder composer, party drawer, dialogs, charts. |
| `src/lib/api.ts` | The only place that calls the backend. Adds the `X-Ripple: 1` header and throws `ApiError(status, code, details)`. |
| `src/lib/queries.ts` | TanStack Query hooks for every endpoint. |
| `src/lib/format.ts` | The only place paise become rupees. Never do money arithmetic in a component. |
| `src/lib/i18n.ts` | UI strings in English, Tamil and Hindi. |
| `src/lib/voice.ts` | Browser speech input and output language codes (see the root README for the exact list). |
| `src/styles/` | Plain CSS with design tokens; no CSS framework. |

## Rules

- Every amount and date shown comes from the API. Do not compute money or forecasts in the browser.
- Money fields from the API are integer paise (`*_paise`). Convert only through `lib/format.ts`.
- Charts are hand-drawn SVG; there is no chart library.
- Add new UI strings to all three languages in `lib/i18n.ts`.
