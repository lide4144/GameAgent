from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game_agent.artifacts import ArtifactRepository
    from game_agent.domain import Phase, Role, TaskResult
    from game_agent.llm import LLMClient


class Agent(ABC):
    role: "Role"

    @abstractmethod
    def execute(self, phase: "Phase", repo: "ArtifactRepository", llm: "LLMClient") -> "TaskResult":
        ...
