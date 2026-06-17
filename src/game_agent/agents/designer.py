"""Designer agent implementation.

The DesignerAgent produces a Game Design Document (GDD) from a user prompt
by invoking an LLM in the designer role. It persists both the original prompt
and the generated GDD into the shared artifact repository.
"""

from contextlib import suppress

from game_agent.agents.base import Agent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import GamePrompt, Phase, Role, TaskResult
from game_agent.llm import LLMClient


class DesignerAgent(Agent):
    """Agent that generates a GDD for a game prompt.

    This agent only supports ``Phase.DESIGN``. It stores the prompt as
    ``docs/prompt.txt`` and the LLM-generated GDD as ``docs/GDD.md``.
    """

    role = Role.DESIGNER

    def __init__(self, prompt: GamePrompt):
        self.prompt = prompt

    def execute(self, phase: Phase, repo: ArtifactRepository, llm: LLMClient) -> TaskResult:
        if phase is not Phase.DESIGN:
            return TaskResult(
                success=False,
                output="",
                error=f"DesignerAgent does not support phase {phase}",
            )

        try:
            gdd_text = llm.complete(self.role, self.prompt.text)
            repo.write_text("docs/prompt.txt", self.prompt.text)
            repo.write_text("docs/GDD.md", gdd_text)
        except Exception as e:  # noqa: BLE001
            self._cleanup_partial_artifacts(repo)
            return TaskResult(success=False, output="", error=str(e))

        return TaskResult(success=True, output="GDD written")

    @staticmethod
    def _cleanup_partial_artifacts(repo: ArtifactRepository) -> None:
        """Remove partially written artifacts after a failure.

        Cleanup errors are suppressed so the original failure is not masked.
        """
        for path in ("docs/prompt.txt", "docs/GDD.md"):
            if repo.exists(path):
                with suppress(OSError):
                    repo.path(path).unlink()
