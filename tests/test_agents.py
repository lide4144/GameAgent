import pytest

from game_agent.agents.base import Agent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import Phase, Role, TaskResult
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
