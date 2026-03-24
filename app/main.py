import uuid
from fastapi import FastAPI, BackgroundTasks, HTTPException
from app.schemas import ExperimentRequest, ExperimentStatus, ExperimentResults
from app.runner import experiments, run_experiment

app = FastAPI(title="Multi-Model Prompt Optimizer", version="1.0.0")


@app.get("/health")
def health():
    return {"status": "alive"}


@app.post("/experiment/create")
def create_experiment(req: ExperimentRequest):
    exp_id = str(uuid.uuid4())
    experiments[exp_id] = {
        "config": req.model_dump(),
        "status": "created",
        "completed": 0,
        "total": 0,
        "results": [],
        "recommendation": "",
    }
    return {"experiment_id": exp_id}


@app.post("/experiment/run/{experiment_id}")
def run(experiment_id: str, bg: BackgroundTasks):
    if experiment_id not in experiments:
        raise HTTPException(404, "Experiment not found")
    if experiments[experiment_id]["status"] == "running":
        raise HTTPException(409, "Experiment already running")
    bg.add_task(run_experiment, experiment_id)
    return {"status": "running", "experiment_id": experiment_id}


@app.get("/experiment/status/{experiment_id}", response_model=ExperimentStatus)
def status(experiment_id: str):
    if experiment_id not in experiments:
        raise HTTPException(404, "Experiment not found")
    exp = experiments[experiment_id]
    return ExperimentStatus(
        experiment_id=experiment_id,
        status=exp["status"],
        completed=exp["completed"],
        total=exp["total"],
    )


@app.get("/experiment/results/{experiment_id}", response_model=ExperimentResults)
def results(experiment_id: str):
    if experiment_id not in experiments:
        raise HTTPException(404, "Experiment not found")
    exp = experiments[experiment_id]
    if exp["status"] != "completed":
        raise HTTPException(400, f"Experiment status: {exp['status']}")
    return ExperimentResults(
        experiment_id=experiment_id,
        results=exp["results"],
        recommendation=exp["recommendation"],
    )
