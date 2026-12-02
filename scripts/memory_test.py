import anthropic
from app.config import settings

client = anthropic.Anthropic(api_key=settings.anthropic_api_key, timeout=30.0)

def ask(messages):
    print("sending", len(messages),"messages (s)", messages)
    response = client.messages.create(
        model=settings.anthropic_model,
        max_tokens=100,
        messages=messages,
    )

    return response.content[0].text

#Test A we show the model everything the whole conversation
with_history = [
    {"role": "user", "content": "Hi, my name is Thandi."},
    {"role": "assistant", "content": "Hello Thandi! How can I help you?"},
    {"role": "user", "content": "What is my name"},]

print("With History: ", ask(with_history))

#Test B: we send only the last question

without_history = [{
            "role": "user", "content": "What is my name"
}]

print("Without History: ", ask(without_history))

