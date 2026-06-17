# tests/test_end_to_end.py
from pathlib import Path

from game_agent.cli import main
from game_agent.domain import Role
from game_agent.llm import LLMClient


class RoleFakeLLMClient(LLMClient):
    """Fake LLM client that responds based solely on the requested role."""

    def __init__(self, responses_by_role):
        self._responses = responses_by_role
        self.calls = []

    def complete(self, role: Role, prompt: str) -> str:
        self.calls.append((role, prompt))
        return self._responses.get(role, "")


def test_end_to_end_pong(tmp_path, monkeypatch):
    output = tmp_path / "pong"
    llm = RoleFakeLLMClient(
        responses_by_role={
            Role.DESIGNER: """# Pong

## Description
A classic two-player paddle game.

## Mechanics
- Ball bounces between paddles
- Player uses W/S to move
- First to 5 points wins
""",
            Role.TESTER: (
                "=== tests/unit/test_paddle.gd ===\n"
                "extends GutTest\n"
                "func test_paddle_moves_up():\n"
                "    var paddle = Paddle.new()\n"
                "    paddle.move_up(1.0)\n"
                "    assert_eq(paddle.position.y, -10.0)\n"
            ),
            Role.PROGRAMMER: (
                "=== scripts/paddle.gd ===\n"
                "class_name Paddle\n"
                "extends ColorRect\n"
                "func move_up(delta: float) -> void:\n"
                "    position.y -= 200 * delta\n"
                "=== scripts/ball.gd ===\n"
                "class_name Ball\n"
                "extends ColorRect\n"
                "=== scripts/game_manager.gd ===\n"
                "extends Node\n"
                "=== scenes/main.tscn ===\n"
                "[gd_scene load_steps=2 format=3]\n"
                "[ext_resource type=\"Script\" path=\"res://scripts/game_manager.gd\" id=\"1_abc\"]\n"
                "[node name=\"Main\" type=\"Node2D\"]\n"
                "[node name=\"GameManager\" type=\"Node\" parent=\".\"]\n"
                "script = ExtResource(\"1_abc\")\n"
            ),
        }
    )
    monkeypatch.setattr("game_agent.cli.create_llm_client", lambda: llm)

    main(["--prompt", "make a pong game", "--output", str(output)])

    assert (output / "docs" / "GDD.md").exists()
    assert (output / "docs" / "prompt.txt").exists()
    assert (output / "godot_project" / "project.godot").exists()
    assert (output / "godot_project" / "scripts" / "paddle.gd").exists()
    assert (output / "godot_project" / "tests" / "unit" / "test_paddle.gd").exists()
