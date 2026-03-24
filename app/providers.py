import time
import openai
import anthropic
import groq
from app.config import OPENAI_API_KEY, ANTHROPIC_API_KEY, GROQ_API_KEY, PRICING


def call_openai(model: str, prompt: str) -> dict:
    client = openai.OpenAI(api_key=OPENAI_API_KEY)
    start = time.time()
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1024,
    )
    latency_ms = (time.time() - start) * 1000
    return {
        "text": resp.choices[0].message.content,
        "latency_ms": latency_ms,
        "input_tokens": resp.usage.prompt_tokens,
        "output_tokens": resp.usage.completion_tokens,
    }


def call_anthropic(model: str, prompt: str) -> dict:
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    start = time.time()
    resp = client.messages.create(
        model=model,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    latency_ms = (time.time() - start) * 1000
    return {
        "text": resp.content[0].text,
        "latency_ms": latency_ms,
        "input_tokens": resp.usage.input_tokens,
        "output_tokens": resp.usage.output_tokens,
    }


def call_groq(model: str, prompt: str) -> dict:
    client = groq.Groq(api_key=GROQ_API_KEY)
    start = time.time()
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1024,
    )
    latency_ms = (time.time() - start) * 1000
    return {
        "text": resp.choices[0].message.content,
        "latency_ms": latency_ms,
        "input_tokens": resp.usage.prompt_tokens,
        "output_tokens": resp.usage.completion_tokens,
    }


def call_model(model: str, prompt: str) -> dict:
    if model.startswith("gpt"):
        result = call_openai(model, prompt)
    elif model.startswith("claude"):
        result = call_anthropic(model, prompt)
    else:
        result = call_groq(model, prompt)

    # Calculate cost from pricing table
    inp_cost, out_cost = PRICING.get(model, (0.001, 0.002))
    result["cost"] = (
        result["input_tokens"] * inp_cost / 1000
        + result["output_tokens"] * out_cost / 1000
    )
    return result
