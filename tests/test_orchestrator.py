from game_agent.agents.designer import DesignerAgent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import GamePrompt, Phase
from game_agent.llm import FakeLLMClient
from game_agent.orchestrator import Orchestrator


def test_orchestrator_runs_design_phase(tmp_path):
    repo = ArtifactRepository(tmp_path / "output")
    llm = FakeLLMClient(default="# Pong\n- Ball bounces")
    agent = DesignerAgent(prompt=GamePrompt("make a pong game"))
    orchestrator = Orchestrator(repo=repo, llm=llm)

    result = orchestrator.run(agent=agent, phase=Phase.DESIGN)

    assert result.success is True
    assert repo.exists("docs/GDD.md")
    assert "Pong" in repo.read_text("docs/GDD.md")


def test_orchestrator_tracks_completed_phase(tmp_path):
    repo = ArtifactRepository(tmp_path / "output")
    llm = FakeLLMClient(default="# Game\n- x")
    agent = DesignerAgent(prompt=GamePrompt("make a game"))
    orchestrator = Orchestrator(repo=repo, llm=llm)

    orchestrator.run(agent=agent, phase=Phase.DESIGN)

    assert orchestrator.completed_phases == [Phase.DESIGN]


def test_orchestrator_does_not_track_failed_phase(tmp_path):
    repo = ArtifactRepository(tmp_path / "output")
    llm = FakeLLMClient(default="# Game\n- x")
    agent = DesignerAgent(prompt=GamePrompt("make a game"))
    orchestrator = Orchestrator(repo=repo, llm=llm)

    result = orchestrator.run(agent=agent, phase=Phase.RED)

    assert result.success is False
    assert orchestrator.completed_phases == []
