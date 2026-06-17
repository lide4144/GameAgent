# src/game_agent/orchestrator.py
from dataclasses import dataclass, field
from typing import Dict, List

from game_agent.agents.base import Agent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import GamePrompt, Phase, TaskResult
from game_agent.llm import LLMClient


@dataclass
class Orchestrator:
    """Drives the multi-phase TDD loop and tracks completed phases.

    The orchestrator executes phases in order: DESIGN → RED → GREEN →
    REFACTOR → ACCEPTANCE. Each phase is delegated to the agent registered
    for that phase. A phase must succeed before the next one starts.
    """

    repo: ArtifactRepository
    llm: LLMClient
    completed_phases: List[Phase] = field(default_factory=list)

    def run(self, agent: Agent, phase: Phase) -> TaskResult:
        """Execute a single phase (backwards-compatible)."""
        result = agent.execute(phase, self.repo, self.llm)
        if result.success:
            self.completed_phases.append(phase)
        return result

    def run_pipeline(
        self,
        prompt: GamePrompt,
        agents: Dict[Phase, Agent],
        phases: List[Phase] | None = None,
    ) -> TaskResult:
        """Run a sequence of phases using the supplied agents.

        Args:
            prompt: The original game description.
            agents: Mapping from phase to the agent responsible for it.
            phases: Ordered phases to run. Defaults to the full TDD loop.

        Returns:
            The final ``TaskResult`` after the last phase.
        """
        if phases is None:
            phases = [Phase.DESIGN, Phase.RED, Phase.GREEN, Phase.REFACTOR]

        for phase in phases:
            agent = agents.get(phase)
            if agent is None:
                return TaskResult(
                    success=False,
                    output="",
                    error=f"No agent registered for phase {phase}",
                )
            result = self.run(agent, phase)
            if not result.success:
                return result

        return TaskResult(
            success=True,
            output=f"Pipeline completed: {', '.join(p.value for p in self.completed_phases)}",
        )
