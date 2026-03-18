# LLM Comparison Tool

Compares **Claude vs GPT-4o** side by side: response time, token usage, cost, and output quality.

## Usage

```bash
pip install -r requirements.txt
cp .env.example .env   # add your API keys
echo "Your prompt here" > prompt.txt
python main.py
```

## Output

| File | Description |
|------|-------------|
| `prompt_result.txt` | Human-readable report |
| `results.json` | Machine-readable data for further processing |

## Example output

```
Querying Anthropic (claude-opus-4-6)...
  1.23s  |  24 in / 187 out  |  $0.014385
Querying OpenAI (gpt-4o)...
  0.87s  |  24 in / 203 out  |  $0.002090

Faster:  OpenAI
Cheaper: OpenAI
```

## Pricing (as of 2025)

| Model | Input | Output |
|-------|-------|--------|
| claude-opus-4-6 | $15 / 1M tokens | $75 / 1M tokens |
| gpt-4o | $2.5 / 1M tokens | $10 / 1M tokens |

## Tech Stack

- [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python)
- [OpenAI Python SDK](https://github.com/openai/openai-python)
- Python 3.10+
