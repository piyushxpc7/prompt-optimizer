import numpy as np
from collections import defaultdict
from app.providers import call_model
from app.variants import generate_variants
from app.schemas import ResultRow

# Shared in-memory store — main.py writes config, runner updates progress/results
experiments: dict = {}


def judge_response(response_text: str, test_input: str, criteria: str) -> float:
    """Uses GPT-3.5 to score a response 1-10."""
    judge_prompt = (
        f"Rate the following response on a scale of 1-10 based on: {criteria}.\n\n"
        f"Original input: {test_input}\n"
        f"Response: {response_text}\n\n"
        f"Reply with ONLY a number between 1 and 10."
    )
    try:
        result = call_model("gpt-3.5-turbo", judge_prompt)
        score = float(result["text"].strip())
        return max(1.0, min(10.0, score))
    except Exception:
        return 5.0


def run_experiment(experiment_id: str):
    exp = experiments[experiment_id]
    exp["status"] = "running"
    config = exp["config"]

    models = config["models"]
    test_inputs = config["test_inputs"]
    base_prompt = config["base_prompt"]
    criteria = config["eval_criteria"]
    variant_names = ["direct", "cot", "few_shot", "structured"]

    total = len(models) * len(variant_names) * len(test_inputs)
    exp["total"] = total
    exp["completed"] = 0

    # Collect raw results keyed by (model, variant)
    raw: dict[tuple, list] = defaultdict(list)

    for model in models:
        for test_input in test_inputs:
            variants = generate_variants(base_prompt, test_input)
            for v_name in variant_names:
                try:
                    result = call_model(model, variants[v_name])
                    score = judge_response(result["text"], test_input, criteria)
                    raw[(model, v_name)].append({
                        "quality": score,
                        "latency_ms": result["latency_ms"],
                        "tokens": result["input_tokens"] + result["output_tokens"],
                        "cost": result["cost"],
                    })
                except Exception:
                    raw[(model, v_name)].append({
                        "quality": 5.0, "latency_ms": 0, "tokens": 0, "cost": 0,
                    })
                exp["completed"] += 1

    # Aggregate into ResultRows
    rows = []
    for (model, variant), runs in raw.items():
        latencies = [r["latency_ms"] for r in runs]
        rows.append(ResultRow(
            model=model,
            variant=variant,
            avg_quality=round(np.mean([r["quality"] for r in runs]), 2),
            avg_latency_ms=round(np.mean(latencies), 1),
            p95_latency_ms=round(float(np.percentile(latencies, 95)), 1),
            avg_tokens=int(np.mean([r["tokens"] for r in runs])),
            cost_per_call=round(np.mean([r["cost"] for r in runs]), 6),
        ))

    # Sort: best quality first, then cheapest
    rows.sort(key=lambda r: (-r.avg_quality, r.cost_per_call))

    best = rows[0]
    exp["results"] = rows
    exp["recommendation"] = (
        f"Best combo: {best.model} + {best.variant} "
        f"(quality: {best.avg_quality}/10, cost: ${best.cost_per_call:.4f}/call)"
    )
    exp["status"] = "completed"
