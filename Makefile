.PHONY: help install backend frontend test lint up down

help:
	@echo "Targets:"
	@echo "  install    Install backend and frontend dependencies"
	@echo "  backend    Run the FastAPI dev server"
	@echo "  frontend   Run the Vite dev server"
	@echo "  test       Run backend and frontend tests"
	@echo "  lint       Run linters"
	@echo "  up / down  Start / stop the full docker-compose stack"

install:
	cd backend && python -m venv .venv && . .venv/bin/activate && pip install -e ".[dev]"
	cd frontend && npm install

backend:
	cd backend && . .venv/bin/activate && uvicorn app.main:app --reload

frontend:
	cd frontend && npm run dev

test:
	cd backend && . .venv/bin/activate && pytest
	cd frontend && npm test

lint:
	cd backend && . .venv/bin/activate && ruff check .
	cd frontend && npm run lint

up:
	docker compose up --build

down:
	docker compose down
