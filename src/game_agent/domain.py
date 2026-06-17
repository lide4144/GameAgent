from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class Phase(Enum):
    DESIGN = "design"
    RED = "red"
    GREEN = "green"
    REFACTOR = "refactor"
    ASSET = "asset"
    ACCEPTANCE = "acceptance"


class Role(Enum):
    DESIGNER = "designer"
    PROGRAMMER = "programmer"
    TESTER = "tester"
    REVIEWER = "reviewer"
    ARTIST = "artist"
    ORCHESTRATOR = "orchestrator"


@dataclass(frozen=True)
class GamePrompt:
    text: str


@dataclass(frozen=True)
class GDD:
    title: str
    description: str
    mechanics: List[str] = field(default_factory=list)
    inputs: List[str] = field(default_factory=list)
    win_condition: str = ""


@dataclass(frozen=True)
class TaskResult:
    success: bool
    output: str
    error: Optional[str] = None
