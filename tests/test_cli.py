from pathlib import Path

import pytest

from game_agent.cli import main
from game_agent.domain import Phase, TaskResult
from game_agent.llm import FakeLLMClient


def test_cli_generates_gdd(tmp_path, monkeypatch):
    output = tmp_path / "out"
    llm = FakeLLMClient(default="# Pong\n- Ball bounces")
    monkeypatch.setattr("game_agent.cli.create_llm_client", lambda: llm)

    main(["--prompt", "make a pong game", "--output", str(output)])

    gdd_path = output / "docs/GDD.md"
    prompt_path = output / "docs/prompt.txt"

    assert gdd_path.exists()
    assert "Pong" in gdd_path.read_text(encoding="utf-8")
    assert prompt_path.exists()
    assert "make a pong game" in prompt_path.read_text(encoding="utf-8")


def test_cli_exits_with_error_on_failure(tmp_path, monkeypatch):
    output = tmp_path / "out"

    def failing_orchestrator_run(*args, **kwargs):
        return TaskResult(success=False, output="", error="designer failed")

    monkeypatch.setattr("game_agent.cli.create_llm_client", lambda: FakeLLMClient())
    monkeypatch.setattr("game_agent.orchestrator.Orchestrator.run", failing_orchestrator_run)

    with pytest.raises(SystemExit) as exc_info:
        main(["--prompt", "make a pong game", "--output", str(output)])

    assert exc_info.value.code == 1


def test_cli_rejects_empty_prompt(tmp_path, monkeypatch):
    output = tmp_path / "out"
    monkeypatch.setattr("game_agent.cli.create_llm_client", lambda: FakeLLMClient())

    with pytest.raises(SystemExit) as exc_info:
        main(["--prompt", "", "--output", str(output)])

    assert exc_info.value.code == 2


def test_cli_requires_prompt():
    with pytest.raises(SystemExit):
        main([])
