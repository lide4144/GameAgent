from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from game_agent.domain import Role


class LLMClient(ABC):
    @abstractmethod
    def complete(self, role: Role, prompt: str) -> str:
        """Return a text completion for the given role and prompt."""
        ...


@dataclass
class FakeLLMClient(LLMClient):
    responses: Dict[Tuple[Role, str], str] = field(default_factory=dict)
    default: str = ""
    calls: List[Tuple[Role, str]] = field(default_factory=list)

    def complete(self, role: Role, prompt: str) -> str:
        self.calls.append((role, prompt))
        return self.responses.get((role, prompt), self.default)
