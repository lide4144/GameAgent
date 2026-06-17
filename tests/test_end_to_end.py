from game_agent.cli import main
from game_agent.llm import FakeLLMClient


def test_end_to_end_pong(tmp_path, monkeypatch):
    output = tmp_path / "pong"
    llm = FakeLLMClient(default="""# Pong

## Description
A classic two-player paddle game.

## Mechanics
- Ball bounces between paddles
- Player uses W/S to move
- First to 5 points wins
""")
    monkeypatch.setattr("game_agent.cli.create_llm_client", lambda: llm)

    result = main(["--prompt", "make a pong game", "--output", str(output)])

    assert result == str(output)

    gdd = output / "docs/GDD.md"
    prompt_file = output / "docs/prompt.txt"

    assert gdd.exists()
    assert "Pong" in gdd.read_text(encoding="utf-8")
    assert prompt_file.exists()
    assert "make a pong game" in prompt_file.read_text(encoding="utf-8")
