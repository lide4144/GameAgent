import pytest

from game_agent.agents.base import Agent
from game_agent.agents.designer import DesignerAgent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import GamePrompt, Phase, Role, TaskResult
from game_agent.llm import FakeLLMClient, LLMClient


class StubAgent(Agent):
    role = Role.DESIGNER

    def execute(self, phase: Phase, repo: ArtifactRepository, llm: LLMClient) -> TaskResult:
        repo.write_text("stub.txt", "done")
        return TaskResult(success=True, output="stub")


def test_agent_abstract_class_cannot_be_instantiated():
    with pytest.raises(TypeError):
        Agent()


def test_stub_agent_execution(tmp_path):
    repo = ArtifactRepository(tmp_path)
    agent = StubAgent()
    result = agent.execute(Phase.DESIGN, repo, FakeLLMClient())
    assert result.success is True
    assert repo.read_text("stub.txt") == "done"


def test_designer_agent_writes_gdd(tmp_path):
    repo = ArtifactRepository(tmp_path)
    llm = FakeLLMClient(
        responses={
            (Role.DESIGNER, "make a pong game"): "# Pong\n- Ball bounces between paddles"
        },
        default="# Game\n- default"
    )
    agent = DesignerAgent(prompt=GamePrompt("make a pong game"))
    result = agent.execute(Phase.DESIGN, repo, llm)

    assert result.success is True
    assert repo.exists("docs/GDD.md") is True
    assert "Pong" in repo.read_text("docs/GDD.md")
    assert (Role.DESIGNER, "make a pong game") in llm.calls


def test_designer_agent_stores_prompt_metadata(tmp_path):
    repo = ArtifactRepository(tmp_path)
    llm = FakeLLMClient(default="# Game\n- x")
    agent = DesignerAgent(prompt=GamePrompt("make a pong game"))
    agent.execute(Phase.DESIGN, repo, llm)

    assert "make a pong game" in repo.read_text("docs/prompt.txt")


def test_designer_agent_rejects_unsupported_phase(tmp_path):
    repo = ArtifactRepository(tmp_path)
    llm = FakeLLMClient(default="# Game\n- x")
    agent = DesignerAgent(prompt=GamePrompt("make a pong game"))
    result = agent.execute(Phase.RED, repo, llm)

    assert result.success is False
    assert result.error is not None
    assert "RED" in result.error
    assert not repo.exists("docs/prompt.txt")
    assert not repo.exists("docs/GDD.md")


class RaisingLLMClient(LLMClient):
    def complete(self, role: Role, prompt: str) -> str:
        raise RuntimeError("llm failure")


def test_designer_agent_returns_failure_when_llm_raises(tmp_path):
    repo = ArtifactRepository(tmp_path)
    agent = DesignerAgent(prompt=GamePrompt("make a pong game"))
    result = agent.execute(Phase.DESIGN, repo, RaisingLLMClient())

    assert result.success is False
    assert result.error is not None
    assert "llm failure" in result.error
    assert not repo.exists("docs/prompt.txt")
    assert not repo.exists("docs/GDD.md")


class FailingAfterFirstWriteRepository(ArtifactRepository):
    def __init__(self, root):
        super().__init__(root)
        self._writes = 0

    def write_text(self, relative_path: str, content: str) -> None:
        self._writes += 1
        if self._writes > 1:
            raise OSError("disk full")
        super().write_text(relative_path, content)


def test_designer_agent_cleans_up_partial_artifacts_on_write_failure(tmp_path):
    repo = FailingAfterFirstWriteRepository(tmp_path)
    llm = FakeLLMClient(default="# Pong\n- x")
    agent = DesignerAgent(prompt=GamePrompt("make a pong game"))
    result = agent.execute(Phase.DESIGN, repo, llm)

    assert result.success is False
    assert result.error is not None
    assert "disk full" in result.error
    assert not repo.exists("docs/prompt.txt")
    assert not repo.exists("docs/GDD.md")
