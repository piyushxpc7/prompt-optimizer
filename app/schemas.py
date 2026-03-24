from pydantic import BaseModel

DEFAULT_MODELS = [
    "gpt-3.5-turbo",
    "claude-3-haiku-20240307",
    "llama-3.1-8b-instant",
]


class ExperimentRequest(BaseModel):
    base_prompt: str
    test_inputs: list[str]
    models: list[str] = DEFAULT_MODELS
    eval_criteria: str = "accuracy, completeness, and clarity"


class ExperimentStatus(BaseModel):
    experiment_id: str
    status: str
    completed: int
    total: int


class ResultRow(BaseModel):
    model: str
    variant: str
    avg_quality: float
    avg_latency_ms: float
    p95_latency_ms: float
    avg_tokens: int
    cost_per_call: float


class ExperimentResults(BaseModel):
    experiment_id: str
    results: list[ResultRow]
    recommendation: str
