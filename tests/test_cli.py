from pathlib import Path

from game_agent.cli import main
from game_agent.llm import FakeLLMClient


def test_cli_generates_gdd(tmp_path, monkeypatch):
    output = tmp_path / "out"
    llm = FakeLLMClient(default="# Pong\n- Ball bounces")
    monkeypatch.setattr("game_agent.cli.create_llm_client", lambda: llm)

    main(["--prompt", "make a pong game", "--output", str(output)])

    gdd_path = output / "docs/GDD.md"
    assert gdd_path.exists()
    assert "Pong" in gdd_path.read_text(encoding="utf-8")
