# src/game_agent/engines/base.py
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List


class GameEngine(ABC):
    """Engine-agnostic port for bootstrapping and validating a game project."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable engine name."""
        ...

    @abstractmethod
    def bootstrap(self, project_root: Path) -> None:
        """Create the minimal project files required by the engine."""
        ...

    @abstractmethod
    def run_tests(self, project_root: Path) -> tuple[bool, str]:
        """Run the project's test suite and return (success, raw_output)."""
        ...

    @abstractmethod
    def validate_project(self, project_root: Path) -> List[str]:
        """Return a list of validation errors; empty means valid."""
        ...
