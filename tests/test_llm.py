import pytest

from game_agent.domain import Role
from game_agent.llm import FakeLLMClient, LLMClient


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
