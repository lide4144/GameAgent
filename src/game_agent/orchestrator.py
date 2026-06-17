from dataclasses import dataclass, field
from typing import List

from game_agent.agents.base import Agent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import Phase, TaskResult
from game_agent.llm import LLMClient


@dataclass
class Orchestrator:
    """Drives agent execution for a single phase and tracks completed phases.

    The orchestrator delegates phase execution to the supplied agent and records
    the phase as completed only when the agent reports success.
    """

    repo: ArtifactRepository
    llm: LLMClient
    completed_phases: List[Phase] = field(default_factory=list)

    def run(self, agent: Agent, phase: Phase) -> TaskResult:
        """Execute ``phase`` using ``agent`` and track success.

        Args:
            agent: The agent responsible for executing the phase.
            phase: The phase to execute.

        Returns:
            The ``TaskResult`` returned by the agent.
        """
        result = agent.execute(phase, self.repo, self.llm)
        if result.success:
            self.completed_phases.append(phase)
        return result
