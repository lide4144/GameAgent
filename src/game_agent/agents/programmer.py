# src/game_agent/agents/programmer.py
from contextlib import suppress

from game_agent.agents.base import Agent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import Phase, Role, TaskResult
from game_agent.llm import LLMClient


class ProgrammerAgent(Agent):
    """Agent that writes the minimal GDScript implementation to make tests pass."""

    role = Role.PROGRAMMER

    def execute(self, phase: Phase, repo: ArtifactRepository, llm: LLMClient) -> TaskResult:
        if phase is not Phase.GREEN:
            return TaskResult(
                success=False,
                output="",
                error=f"ProgrammerAgent only supports phase GREEN, got {phase}",
            )

        try:
            gdd = repo.read_text("docs/GDD.md")
            tests = self._collect_tests(repo)
        except FileNotFoundError as e:
            return TaskResult(
                success=False,
                output="",
                error=f"Missing prerequisite artifact: {e.filename}",
            )

        prompt = (
            "You are a Godot 4 GDScript programmer.\n"
            "Given the GDD and the failing GUT tests below, write the MINIMAL\n"
            "GDScript implementation and a main scene so all tests pass.\n"
            "Use only built-in nodes (ColorRect, CharacterBody2D, Area2D, Label, etc.)\n"
            "and no external assets. Output files in the format:\n\n"
            "=== scripts/paddle.gd ===\n"
            "<content>\n"
            "=== scenes/main.tscn ===\n"
            "<content>\n\n"
            f"GDD:\n{gdd}\n\n"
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

        return TaskResult(success=True, output=f"{len(files)} implementation files written")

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
