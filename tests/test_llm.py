import json
from unittest.mock import MagicMock, patch

import pytest

from game_agent.domain import Role
from game_agent.llm import FakeLLMClient, LLMClient, SiliconFlowLLMClient


def test_llm_client_is_abstract():
    with pytest.raises(TypeError):
        LLMClient()


def test_fake_client_returns_deterministic_response():
    client = FakeLLMClient(responses={
        (Role.DESIGNER, "pong"): "# Pong Game\n- ball bounces"
    })
    result = client.complete(Role.DESIGNER, "pong")
    assert result == "# Pong Game\n- ball bounces"


def test_fake_client_returns_default_when_no_match():
    client = FakeLLMClient(default="default response")
    result = client.complete(Role.DESIGNER, "unknown")
    assert result == "default response"


def test_fake_client_records_calls():
    client = FakeLLMClient(default="x")
    client.complete(Role.DESIGNER, "pong")
    client.complete(Role.PROGRAMMER, "code")
    assert len(client.calls) == 2
    assert client.calls[0] == (Role.DESIGNER, "pong")


def test_silicon_flow_client_calls_api():
    client = SiliconFlowLLMClient(
        api_key="test-key",
        model="test-model",
        base_url="https://example.com/v1",
    )

    class FakeResponse:
        def read(self):
            return json.dumps({
                "choices": [{"message": {"content": "hello"}}]
            }).encode("utf-8")

    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_urlopen.return_value.__enter__ = lambda self: self
        mock_urlopen.return_value.__exit__ = lambda *args: None
        mock_urlopen.return_value.read = FakeResponse().read
        result = client.complete(Role.DESIGNER, "prompt text")

    assert result == "hello"
    assert mock_urlopen.call_count == 1
    req = mock_urlopen.call_args[0][0]
    assert req.full_url == "https://example.com/v1/chat/completions"
    assert req.headers["Authorization"] == "Bearer test-key"
