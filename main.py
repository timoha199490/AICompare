import json
import time
from dataclasses import dataclass, asdict

import anthropic
import openai
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_MODEL = "claude-opus-4-6"
OPENAI_MODEL = "gpt-4o"

PROMPT_FILE = "prompt.txt"
RESULT_FILE = "prompt_result.txt"
JSON_FILE = "results.json"

# Prices per 1M tokens (USD)
PRICING = {
    ANTHROPIC_MODEL: {"input": 15.0, "output": 75.0},
    OPENAI_MODEL:    {"input": 2.5,  "output": 10.0},
}


@dataclass
class ModelResult:
    model: str
    text: str
    time: float
    input_tokens: int
    output_tokens: int
    cost: float


def read_prompt() -> str:
    with open(PROMPT_FILE, "r", encoding="utf-8") as f:
        return f.read().strip()


def calculate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    p = PRICING[model]
    return (input_tokens * p["input"] + output_tokens * p["output"]) / 1_000_000


def query_anthropic(prompt: str) -> ModelResult:
    client = anthropic.Anthropic()
    start = time.perf_counter()
    response = client.messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    elapsed = time.perf_counter() - start
    text = next((b.text for b in response.content if b.type == "text"), "")
    input_tokens = response.usage.input_tokens
    output_tokens = response.usage.output_tokens
    return ModelResult(
        model=ANTHROPIC_MODEL,
        text=text,
        time=elapsed,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cost=calculate_cost(ANTHROPIC_MODEL, input_tokens, output_tokens),
    )


def query_openai(prompt: str) -> ModelResult:
    client = openai.OpenAI()
    start = time.perf_counter()
    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1024,
    )
    elapsed = time.perf_counter() - start
    text = response.choices[0].message.content or ""
    input_tokens = response.usage.prompt_tokens
    output_tokens = response.usage.completion_tokens
    return ModelResult(
        model=OPENAI_MODEL,
        text=text,
        time=elapsed,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cost=calculate_cost(OPENAI_MODEL, input_tokens, output_tokens),
    )


def write_text_results(prompt: str, a: ModelResult, o: ModelResult) -> None:
    sep = "=" * 60
    faster = "Anthropic" if a.time < o.time else "OpenAI"
    cheaper = "Anthropic" if a.cost < o.cost else "OpenAI"

    with open(RESULT_FILE, "w", encoding="utf-8") as f:
        f.write(f"PROMPT\n{sep}\n{prompt}\n\n")

        f.write(f"ANTHROPIC ({a.model})\n{sep}\n")
        f.write(f"Time:   {a.time:.2f}s\n")
        f.write(f"Tokens: {a.input_tokens} in / {a.output_tokens} out\n")
        f.write(f"Cost:   ${a.cost:.6f}\n\n")
        f.write(f"{a.text}\n\n")

        f.write(f"OPENAI ({o.model})\n{sep}\n")
        f.write(f"Time:   {o.time:.2f}s\n")
        f.write(f"Tokens: {o.input_tokens} in / {o.output_tokens} out\n")
        f.write(f"Cost:   ${o.cost:.6f}\n\n")
        f.write(f"{o.text}\n\n")

        f.write(f"SUMMARY\n{sep}\n")
        f.write(f"Faster:  {faster} (by {abs(a.time - o.time):.2f}s)\n")
        f.write(f"Cheaper: {cheaper} (by ${abs(a.cost - o.cost):.6f})\n")


def write_json_results(prompt: str, a: ModelResult, o: ModelResult) -> None:
    faster = "Anthropic" if a.time < o.time else "OpenAI"
    cheaper = "Anthropic" if a.cost < o.cost else "OpenAI"
    data = {
        "prompt": prompt,
        "anthropic": asdict(a),
        "openai": asdict(o),
        "winner": {"speed": faster, "cost": cheaper},
    }
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def main():
    print(f"Reading prompt from {PROMPT_FILE}...")
    prompt = read_prompt()
    print(f"Prompt: {prompt[:80]}{'...' if len(prompt) > 80 else ''}\n")

    print(f"Querying Anthropic ({ANTHROPIC_MODEL})...")
    a = query_anthropic(prompt)
    print(f"  {a.time:.2f}s  |  {a.input_tokens} in / {a.output_tokens} out  |  ${a.cost:.6f}")

    print(f"Querying OpenAI ({OPENAI_MODEL})...")
    o = query_openai(prompt)
    print(f"  {o.time:.2f}s  |  {o.input_tokens} in / {o.output_tokens} out  |  ${o.cost:.6f}")

    write_text_results(prompt, a, o)
    write_json_results(prompt, a, o)

    faster = "Anthropic" if a.time < o.time else "OpenAI"
    cheaper = "Anthropic" if a.cost < o.cost else "OpenAI"
    print(f"\nFaster:  {faster}")
    print(f"Cheaper: {cheaper}")
    print(f"Results saved to {RESULT_FILE} and {JSON_FILE}")


if __name__ == "__main__":
    main()
