# Backend — Weather Dashboard API

FastAPI service that ingests, stores, analyses and serves weather time-series data.

## Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
uvicorn app.main:app --reload
```

- API docs (Swagger): http://localhost:8000/docs
- OpenAPI schema: http://localhost:8000/openapi.json

## Layout

```
app/
├── core/       config, database, security
├── models/     SQLAlchemy ORM models
├── schemas/    Pydantic request/response models
├── providers/  external weather provider clients   (WBS 1.1)
├── ingestion/  scheduler + normalization jobs       (WBS 1.1)
├── analytics/  trends, anomalies, forecast accuracy  (WBS 1.3)
├── services/   business logic
└── api/        HTTP routers
```

## Testing & quality

```bash
pytest            # unit + integration tests
ruff check .      # lint
mypy app          # type-check
```
