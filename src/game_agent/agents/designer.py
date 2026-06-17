from game_agent.agents.base import Agent
from game_agent.domain import GamePrompt, Phase, Role, TaskResult
from game_agent.artifacts import ArtifactRepository
from game_agent.llm import LLMClient


class DesignerAgent(Agent):
    role = Role.DESIGNER

    def __init__(self, prompt: GamePrompt):
        self.prompt = prompt

    def execute(self, phase: Phase, repo: ArtifactRepository, llm: LLMClient) -> TaskResult:
        repo.write_text("docs/prompt.txt", self.prompt.text)
        gdd_text = llm.complete(self.role, self.prompt.text)
        repo.write_text("docs/GDD.md", gdd_text)
        return TaskResult(success=True, output="GDD written")
