from dataclasses import dataclass, field
from typing import List

from game_agent.agents.base import Agent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import Phase, TaskResult
from game_agent.llm import LLMClient


@dataclass
class Orchestrator:
    repo: ArtifactRepository
    llm: LLMClient
    completed_phases: List[Phase] = field(default_factory=list)

    def run(self, agent: Agent, phase: Phase) -> TaskResult:
        result = agent.execute(phase, self.repo, self.llm)
        if result.success:
            self.completed_phases.append(phase)
        return result
