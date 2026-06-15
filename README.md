# promptly

**Automated prompt optimization.** Give it a prompt and a goal; `promptly` iteratively rewrites, tests, and scores variants until the prompt reliably does what you want — exposed as a small FastAPI service.

**Stack:** Python · FastAPI · Docker

## What it does
- Iterative refinement loop over candidate prompts
- Evaluation/scoring of each variant against your objective
- HTTP API so it drops into any pipeline

## Quick start
```bash
cp .env.example .env          # add your LLM API key
docker compose up --build
# or, locally:
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API docs at `http://localhost:8000/docs`.
