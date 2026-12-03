import anthropic

from app.config import settings

# USD per million tokens (input, output). Update these if pricing changes.

PRICES = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
}

client = anthropic.Anthropic(api_key=settings.anthropic_api_key, timeout=30.0)

response = client.messages.create(
    model=settings.anthropic_model,
    max_tokens=10,
    messages=[
        {"role": "user", "content": "Say hello to a new AI engineer in one sentence."}
    ],
)

print(response.content[0].text)
usage = response.usage

print(f"input tokens: {usage.input_tokens}, output tokes: {usage.output_tokens}")


in_price, out_price = PRICES.get(settings.anthropic_model, (0, 0))
cost = (usage.input_tokens * in_price + usage.output_tokens * out_price) / 1_000_000

print(f"estimated cost: ${cost: .6f}")
print(f"stop reason: {response.stop_reason}")
