# AI Benchmarking Platform

A small FastAPI service for storing and comparing repeatable AI model benchmark runs. The API accepts evaluation summaries, validates measurements, exposes comparison endpoints, and provides a compact browser dashboard.

## Features
- REST API for benchmark runs
- SQLite persistence with SQLAlchemy
- Input validation using Pydantic
- Aggregate comparisons by model and benchmark
- Simple HTML dashboard and health endpoint
- Automated API tests

## Quick start
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
pytest
```
Open `http://127.0.0.1:8000/docs` for interactive API docs and `http://127.0.0.1:8000/` for the dashboard.

## Example request
```bash
curl -X POST http://127.0.0.1:8000/runs \
  -H "Content-Type: application/json" \
  -d '{"model_name":"demo-model","benchmark_name":"general-qa","accuracy":0.86,"latency_ms":240,"sample_count":100}'
```

## API
- `GET /health` — service health
- `POST /runs` — create a benchmark run
- `GET /runs` — list runs, newest first
- `GET /compare/{benchmark_name}` — aggregate metrics by model for a benchmark

## Measurement notes
Accuracy is a caller-supplied score in [0, 1], latency is milliseconds, and sample_count is the number of evaluated examples. Comparisons are meaningful only when runs use compatible datasets, prompts, scoring rules and hardware. The service records metadata but does not itself run or validate an LLM.

## Configuration
Set `DATABASE_URL` to override the default SQLite database. The default is `sqlite:///./benchmarks.db`.

## Author
Jannatul Firdows
