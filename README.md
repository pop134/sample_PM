# Weather Tracking & Analysis Dashboard

[![CI](https://github.com/pop134/sample_PM/actions/workflows/ci.yml/badge.svg)](https://github.com/pop134/sample_PM/actions/workflows/ci.yml)

A web application that ingests weather data from external providers, stores and
analyses time-series history, and presents current conditions, trends and alerts
through an interactive dashboard.

This repository is implemented directly from the project **Work Breakdown
Structure (WBS)**. Each requirement in the WBS is delivered as its own pull
request.

## Architecture

| Layer     | Technology                                                        |
| --------- | ----------------------------------------------------------------- |
| Backend   | Python 3.11, FastAPI, SQLAlchemy, APScheduler, Pydantic           |
| Frontend  | React 18, TypeScript, Vite, TanStack Query, Recharts              |
| Database  | SQLite (dev) / PostgreSQL (prod) — time-series observations       |
| Delivery  | Docker, docker-compose, GitHub Actions CI/CD                      |

```
sample_PM/
├── backend/     FastAPI service: ingestion, REST API, analytics, auth
├── frontend/    React dashboard: widgets, charts, settings
└── docker-compose.yml
```

## WBS → Pull Request mapping

| WBS   | Requirement                          | Area       |
| ----- | ------------------------------------ | ---------- |
| —     | Project scaffolding & tooling        | Foundation |
| 1.1   | Weather Data Ingestion & Integration | Backend    |
| 1.2   | Backend Core API & Data Services     | Backend    |
| 1.3   | Weather Analytics Engine             | Backend    |
| 1.4   | Dashboard UI & Visualization         | Frontend   |
| 1.5   | Frontend Data & State Integration    | Frontend   |
| 1.6   | Alerts & User Preferences            | Full-stack |
| 1.7   | QA, Testing & Deployment             | DevOps/QA  |

## Quick start

### With Docker

```bash
docker compose up --build
# API:      http://localhost:8000  (docs at /docs)
# Frontend: http://localhost:5173
```

### Local development

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

## Testing & quality (WBS 1.7)

```bash
# Backend — 41 tests, ~93% coverage
cd backend && pytest --cov && ruff check .

# Frontend — unit/component tests + production build
cd frontend && npm test && npm run build

# Frontend — end-to-end (needs backend + browsers)
cd frontend && npm run test:e2e
```

## CI/CD

GitHub Actions ([.github/workflows/ci.yml](.github/workflows/ci.yml)) runs on
every push and PR:

1. **backend** — ruff lint + pytest with coverage
2. **frontend** — typecheck, build and unit tests
3. **docker** — builds both container images

Tagged releases (`v*`) publish images to GHCR and run the deploy workflow
([.github/workflows/deploy.yml](.github/workflows/deploy.yml)).

## Monitoring

Structured logging, Prometheus metrics at `/api/metrics`, and health probes.
See [docs/monitoring.md](docs/monitoring.md).

## License

MIT — see [LICENSE](LICENSE).
