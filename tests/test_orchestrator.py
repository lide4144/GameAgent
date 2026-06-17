from game_agent.agents.designer import DesignerAgent
from game_agent.agents.programmer import ProgrammerAgent
from game_agent.agents.tester import TesterAgent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import GamePrompt, Phase, Role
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


def test_orchestrator_runs_full_tdd_pipeline(tmp_path):
    repo = ArtifactRepository(tmp_path / "output")
    llm = FakeLLMClient(
        responses={
            (Role.DESIGNER, "make a pong game"): "# Pong\n- Ball bounces",
            (Role.TESTER, "make a pong game"): (
                "=== tests/unit/test_paddle.gd ===\n"
                "extends GutTest\n"
                "func test_paddle_exists():\n"
                "    assert_true(true)\n"
            ),
            (Role.PROGRAMMER, "make a pong game"): (
                "=== scripts/paddle.gd ===\n"
                "extends ColorRect\n"
                "=== scenes/main.tscn ===\n"
                "[gd_scene load_steps=1 format=3]\n"
            ),
        },
        default="# Pong\n- x",
    )

    orchestrator = Orchestrator(repo=repo, llm=llm)
    result = orchestrator.run_pipeline(
        prompt=GamePrompt("make a pong game"),
        agents={
            Phase.DESIGN: DesignerAgent(prompt=GamePrompt("make a pong game")),
            Phase.RED: TesterAgent(),
            Phase.GREEN: ProgrammerAgent(),
        },
        phases=[Phase.DESIGN, Phase.RED, Phase.GREEN],
    )

    assert result.success is True
    assert orchestrator.completed_phases == [Phase.DESIGN, Phase.RED, Phase.GREEN]
