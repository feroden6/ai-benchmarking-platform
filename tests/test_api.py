import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_and_list_run():
    payload = {
        "model_name": "model-a",
        "benchmark_name": "qa",
        "accuracy": 0.9,
        "latency_ms": 120,
        "sample_count": 50,
    }
    created = client.post("/runs", json=payload)
    assert created.status_code == 201
    assert created.json()["model_name"] == "model-a"
    listed = client.get("/runs")
    assert listed.status_code == 200
    assert len(listed.json()) == 1


def test_rejects_invalid_accuracy():
    payload = {
        "model_name": "model-a",
        "benchmark_name": "qa",
        "accuracy": 1.5,
        "latency_ms": 120,
        "sample_count": 50,
    }
    assert client.post("/runs", json=payload).status_code == 422


def test_compare_models():
    for model, accuracy in [("model-a", 0.8), ("model-b", 0.9)]:
        client.post("/runs", json={
            "model_name": model, "benchmark_name": "qa",
            "accuracy": accuracy, "latency_ms": 100, "sample_count": 20
        })
    response = client.get("/compare/qa")
    assert response.status_code == 200
    assert response.json()[0]["model_name"] == "model-b"
