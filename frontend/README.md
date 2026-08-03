# Frontend — Weather Dashboard

React + TypeScript + Vite single-page app for the Weather Tracking & Analysis
Dashboard.

## Development

```bash
npm install
cp .env.example .env
npm run dev        # http://localhost:5173  (proxies /api to :8000)
```

## Scripts

| Command             | Purpose                          |
| ------------------- | -------------------------------- |
| `npm run dev`       | Start the Vite dev server        |
| `npm run build`     | Type-check and build for prod    |
| `npm run preview`   | Preview the production build     |
| `npm run typecheck` | Type-check without emitting      |
| `npm run lint`      | Lint the source                  |
| `npm test`          | Run unit tests                   |

## Layout

```
src/
├── components/   reusable UI + design system   (WBS 1.4)
├── pages/        dashboard, settings           (WBS 1.4 / 1.6)
├── api/          typed API client              (WBS 1.5)
├── hooks/        data-fetching hooks           (WBS 1.5)
└── App.tsx       application shell
```
