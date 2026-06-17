from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game_agent.artifacts import ArtifactRepository
    from game_agent.domain import Phase, Role, TaskResult
    from game_agent.llm import LLMClient


class Agent(ABC):
    """Abstract base class for all game-building agents.

    Each concrete agent specializes in a single ``Role`` and implements
    ``execute`` to perform work for a given project ``Phase`` using the
    shared ``ArtifactRepository`` and ``LLMClient``.
    """

    role: "Role"

    @abstractmethod
    def execute(self, phase: "Phase", repo: "ArtifactRepository", llm: "LLMClient") -> "TaskResult":
        """Run this agent's work for the given phase.

        Args:
            phase: The current project phase (e.g., ``Phase.DESIGN``).
            repo: Shared artifact storage for reading and writing files.
            llm: Client for requesting LLM completions.

        Returns:
            A ``TaskResult`` describing whether the work succeeded and any
            output or error message.
        """
        ...
