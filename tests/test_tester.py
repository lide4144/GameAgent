# tests/test_tester.py
from game_agent.agents.tester import TesterAgent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import Phase
from game_agent.llm import FakeLLMClient


def _red_gdd() -> str:
    return """# Pong

## Description
A classic two-player paddle game.

## Mechanics
- Ball bounces between paddles
- Player uses W/S to move
- First to 5 points wins
"""


def test_tester_agent_writes_failing_gut_tests(tmp_path):
    repo = ArtifactRepository(tmp_path)
    repo.write_text("docs/GDD.md", _red_gdd())
    llm = FakeLLMClient(
        default='''=== tests/unit/test_paddle.gd ===
class_name TestPaddle
extends GutTest

func test_paddle_moves_up():
    var paddle = Paddle.new()
    paddle.move_up(1.0)
    assert_eq(paddle.position.y, -10.0)
'''
    )
    agent = TesterAgent()

    result = agent.execute(Phase.RED, repo, llm)

    assert result.success is True
    assert repo.exists("godot_project/tests/unit/test_paddle.gd")
    assert "extends GutTest" in repo.read_text("godot_project/tests/unit/test_paddle.gd")


def test_tester_agent_rejects_non_red_phase(tmp_path):
    repo = ArtifactRepository(tmp_path)
    llm = FakeLLMClient(default="x")
    agent = TesterAgent()

    result = agent.execute(Phase.GREEN, repo, llm)

    assert result.success is False
    assert "RED" in (result.error or "")
