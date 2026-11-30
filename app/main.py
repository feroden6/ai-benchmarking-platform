"""FastAPI application for recording and comparing benchmark runs."""

from collections import defaultdict
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import BenchmarkRun
from .schemas import BenchmarkRunCreate, BenchmarkRunRead, ModelComparison

Base.metadata.create_all(bind=engine)
app = FastAPI(title="AI Benchmarking Platform", version="0.1.0",
              description="Record and compare reproducible AI benchmark runs.")


@app.get("/health")
def health():
    return {"status": "ok", "service": "ai-benchmarking-platform"}


@app.post("/runs", response_model=BenchmarkRunRead, status_code=201)
def create_run(payload: BenchmarkRunCreate, db: Session = Depends(get_db)):
    run = BenchmarkRun(**payload.model_dump())
    db.add(run)
    db.commit()
    db.refresh(run)
    return run


@app.get("/runs", response_model=list[BenchmarkRunRead])
def list_runs(limit: int = 100, db: Session = Depends(get_db)):
    if not 1 <= limit <= 500:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 500")
    return list(db.scalars(select(BenchmarkRun).order_by(BenchmarkRun.created_at.desc()).limit(limit)))


@app.get("/compare/{benchmark_name}", response_model=list[ModelComparison])
def compare_models(benchmark_name: str, db: Session = Depends(get_db)):
    rows = db.execute(
        select(
            BenchmarkRun.model_name,
            func.count(BenchmarkRun.id),
            func.avg(BenchmarkRun.accuracy),
            func.avg(BenchmarkRun.latency_ms),
            func.sum(BenchmarkRun.sample_count),
        )
        .where(BenchmarkRun.benchmark_name == benchmark_name)
        .group_by(BenchmarkRun.model_name)
        .order_by(func.avg(BenchmarkRun.accuracy).desc())
    ).all()
    return [
        ModelComparison(
            model_name=row[0], run_count=row[1], mean_accuracy=float(row[2]),
            mean_latency_ms=float(row[3]), total_samples=int(row[4])
        )
        for row in rows
    ]


@app.get("/", response_class=HTMLResponse)
def dashboard(db: Session = Depends(get_db)):
    runs = list(db.scalars(select(BenchmarkRun).order_by(BenchmarkRun.created_at.desc()).limit(20)))
    body_rows = "".join(
        f"<tr><td>{r.model_name}</td><td>{r.benchmark_name}</td>"
        f"<td>{r.accuracy:.3f}</td><td>{r.latency_ms:.1f}</td><td>{r.sample_count}</td></tr>"
        for r in runs
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>AI Benchmarking Platform</title>
<style>
body{{font:15px system-ui;max-width:1100px;margin:40px auto;padding:0 20px;color:#202938;background:#f6f8fb}}
h1{{margin-bottom:6px}}p{{color:#5b6574}}.panel{{background:white;padding:22px;border-radius:12px;box-shadow:0 2px 12px #17203312}}
table{{width:100%;border-collapse:collapse;margin-top:16px}}th,td{{padding:12px;text-align:left;border-bottom:1px solid #e7ebf0}}
th{{color:#526071;font-size:12px;text-transform:uppercase}}code{{background:#eef2f7;padding:3px 6px;border-radius:4px}}
</style></head><body><h1>AI Benchmarking Platform</h1>
<p>Recent benchmark runs · API docs at <code>/docs</code></p><section class="panel">
<h2>Latest runs</h2><table><thead><tr><th>Model</th><th>Benchmark</th><th>Accuracy</th><th>Latency (ms)</th><th>Samples</th></tr></thead>
<tbody>{body_rows or '<tr><td colspan="5">No benchmark runs recorded yet.</td></tr>'}</tbody></table>
</section></body></html>"""
