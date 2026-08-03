# Weather Tracking & Analysis Dashboard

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

## License

MIT — see [LICENSE](LICENSE).
