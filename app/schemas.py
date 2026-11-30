"""Request and response schemas."""

from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class BenchmarkRunCreate(BaseModel):
    model_name: str = Field(min_length=1, max_length=120)
    benchmark_name: str = Field(min_length=1, max_length=120)
    accuracy: float = Field(ge=0, le=1)
    latency_ms: float = Field(ge=0)
    sample_count: int = Field(gt=0)


class BenchmarkRunRead(BenchmarkRunCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class ModelComparison(BaseModel):
    model_name: str
    run_count: int
    mean_accuracy: float
    mean_latency_ms: float
    total_samples: int
