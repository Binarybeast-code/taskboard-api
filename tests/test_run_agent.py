from types import SimpleNamespace

from app import agent


def make_response(stop_reason, blocks, input_tokens, output_tokens):
    return SimpleNamespace(
        stop_reason=stop_reason,
        content=blocks,
        usage=SimpleNamespace(input_tokens=input_tokens, output_tokens=output_tokens),
    )


def text_block(text):
    return SimpleNamespace(type="text", text=text)


class FakeClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []
        self.messages = self  # makes client.messages.create(...) work

    def create(self, **kwargs):
        self.calls.append({**kwargs, "messages": list(kwargs["messages"])})
        return self.responses.pop(0)


def test_run_agent_sends_user_message_and_returns_reply(monkeypatch):
    fake = FakeClient([make_response("end_turn", [text_block("Hello!")], 10, 5)])
    monkeypatch.setattr(agent.anthropic, "Anthropic", lambda **kwargs: fake)

    result = agent.run_agent("Add milk", db=None, user=SimpleNamespace(id=1))

    assert fake.calls[0]["messages"] == [{"role": "user", "content": "Add milk"}]
    assert result.reply == "Hello!"
    assert result.input_tokens == 10
    assert result.output_tokens == 5