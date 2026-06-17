# tests/test_programmer.py
from game_agent.agents.programmer import ProgrammerAgent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import Phase
from game_agent.llm import FakeLLMClient


def test_programmer_agent_writes_implementation(tmp_path):
    repo = ArtifactRepository(tmp_path)
    repo.write_text("docs/GDD.md", "# Pong\n- Ball bounces")
    repo.write_text("godot_project/tests/unit/test_paddle.gd", "extends GutTest\n")
    llm = FakeLLMClient(
        default='''=== scripts/paddle.gd ===
class_name Paddle
extends ColorRect

func move_up(delta: float) -> void:
    position.y -= 200 * delta
=== scenes/main.tscn ===
[gd_scene load_steps=1 format=3]
'''
    )
    agent = ProgrammerAgent()

    result = agent.execute(Phase.GREEN, repo, llm)

    assert result.success is True
    assert repo.exists("godot_project/scripts/paddle.gd")
    assert repo.exists("godot_project/scenes/main.tscn")


def test_programmer_agent_rejects_non_green_phase(tmp_path):
    repo = ArtifactRepository(tmp_path)
    llm = FakeLLMClient(default="x")
    agent = ProgrammerAgent()

    result = agent.execute(Phase.RED, repo, llm)

    assert result.success is False
    assert "GREEN" in (result.error or "")
