# src/game_agent/agents/reviewer.py
from contextlib import suppress

from game_agent.agents.base import Agent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import Phase, Role, TaskResult
from game_agent.llm import LLMClient


class ReviewerAgent(Agent):
    """Agent that refactors the implementation while preserving behavior."""

    role = Role.REVIEWER

    def execute(self, phase: Phase, repo: ArtifactRepository, llm: LLMClient) -> TaskResult:
        if phase is not Phase.REFACTOR:
            return TaskResult(
                success=False,
                output="",
                error=f"ReviewerAgent only supports phase REFACTOR, got {phase}",
            )

        try:
            gdd = repo.read_text("docs/GDD.md")
            implementation = self._collect_implementation(repo)
            tests = self._collect_tests(repo)
        except FileNotFoundError as e:
            return TaskResult(
                success=False,
                output="",
                error=f"Missing prerequisite artifact: {e.filename}",
            )

        prompt = (
            "You are a code reviewer. Refactor the GDScript implementation below\n"
            "to improve readability and maintainability WITHOUT changing behavior.\n"
            "Keep all tests passing. Output files in the format:\n\n"
            "=== scripts/paddle.gd ===\n"
            "<content>\n\n"
            f"GDD:\n{gdd}\n\n"
            f"Implementation:\n{implementation}\n\n"
            f"Tests:\n{tests}"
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

        return TaskResult(success=True, output=f"{len(files)} files refactored")

    @staticmethod
    def _collect_implementation(repo: ArtifactRepository) -> str:
        parts = []
        for rel in ("godot_project/scripts/paddle.gd", "godot_project/scripts/ball.gd",
                    "godot_project/scripts/game_manager.gd", "godot_project/scenes/main.tscn"):
            if repo.exists(rel):
                parts.append(f"--- {rel} ---\n" + repo.read_text(rel))
        return "\n".join(parts)

    @staticmethod
    def _collect_tests(repo: ArtifactRepository) -> str:
        parts = []
        for rel in ("godot_project/tests/unit/test_paddle.gd", "godot_project/tests/unit/test_ball.gd",
                    "godot_project/tests/integration/test_scene.gd", "godot_project/tests/playmode/test_playable.gd"):
            if repo.exists(rel):
                parts.append(f"--- {rel} ---\n" + repo.read_text(rel))
        return "\n".join(parts)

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
