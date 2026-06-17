# tests/test_reviewer.py
from game_agent.agents.reviewer import ReviewerAgent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import Phase
from game_agent.llm import FakeLLMClient


def test_reviewer_agent_refactors_code(tmp_path):
    repo = ArtifactRepository(tmp_path)
    repo.write_text("docs/GDD.md", "# Pong")
    repo.write_text("godot_project/scripts/paddle.gd", "extends ColorRect\n\nvar speed = 200\n")
    repo.write_text("godot_project/tests/unit/test_paddle.gd", "extends GutTest\n")
    llm = FakeLLMClient(
        default='''=== scripts/paddle.gd ===
extends ColorRect

const SPEED: float = 200.0
'''
    )
    agent = ReviewerAgent()

    result = agent.execute(Phase.REFACTOR, repo, llm)

    assert result.success is True
    assert "const SPEED" in repo.read_text("godot_project/scripts/paddle.gd")


def test_reviewer_agent_rejects_non_refactor_phase(tmp_path):
    repo = ArtifactRepository(tmp_path)
    llm = FakeLLMClient(default="x")
    agent = ReviewerAgent()

    result = agent.execute(Phase.GREEN, repo, llm)

    assert result.success is False
    assert "REFACTOR" in (result.error or "")
