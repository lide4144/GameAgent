# src/game_agent/agents/tester.py
from contextlib import suppress

from game_agent.agents.base import Agent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import Phase, Role, TaskResult
from game_agent.llm import LLMClient


class TesterAgent(Agent):
    """Agent that generates failing GUT tests from the GDD during the RED phase."""

    role = Role.TESTER

    def execute(self, phase: Phase, repo: ArtifactRepository, llm: LLMClient) -> TaskResult:
        if phase is not Phase.RED:
            return TaskResult(
                success=False,
                output="",
                error=f"TesterAgent only supports phase RED, got {phase}",
            )

        try:
            gdd = repo.read_text("docs/GDD.md")
        except FileNotFoundError:
            return TaskResult(
                success=False,
                output="",
                error="GDD not found; run DESIGN phase first",
            )

        prompt = (
            "You are a Godot/GDScript test engineer using GUT (Godot Unit Test).\n"
            "Given the following Game Design Document, write failing GUT test scripts\n"
            "for a Pong game. Output ONLY the file contents in the format:\n\n"
            "=== tests/unit/test_paddle.gd ===\n"
            "<GDScript content>\n"
            "=== tests/unit/test_ball.gd ===\n"
            "<GDScript content>\n\n"
            "Rules:\n"
            "- Each test file must begin with `extends GutTest`.\n"
            "- Tests should initially FAIL because the implementation does not exist.\n"
            "- Use only ColorRect-based nodes; no external assets.\n"
            "- Include unit, integration, and one simple playmode test.\n\n"
            f"GDD:\n{gdd}"
        )

        files: dict[str, str] = {}
        try:
            response = llm.complete(self.role, prompt)
            files = self._parse_file_sections(response)
            for relative_path, content in files.items():
                repo.write_text(f"godot_project/{relative_path}", content)
        except Exception as e:  # noqa: BLE001
            self._cleanup_partial_artifacts(repo, files.keys())
            return TaskResult(success=False, output="", error=str(e))

        return TaskResult(success=True, output=f"{len(files)} test files written")

    @staticmethod
    def _parse_file_sections(response: str) -> dict[str, str]:
        files: dict[str, str] = {}
        current_path: str | None = None
        current_lines: list[str] = []
        for line in response.splitlines():
            stripped = line.strip()
            if stripped.startswith("===") and stripped.endswith("==="):
                if current_path is not None:
                    files[current_path] = "\n".join(current_lines).strip() + "\n"
                current_path = stripped.strip("= ").strip()
                current_lines = []
            elif current_path is not None:
                current_lines.append(line)
        if current_path is not None:
            files[current_path] = "\n".join(current_lines).strip() + "\n"
        return files

    @staticmethod
    def _cleanup_partial_artifacts(repo: ArtifactRepository, paths) -> None:
        for path in paths:
            if repo.exists(path):
                with suppress(OSError):
                    repo.path(path).unlink()
