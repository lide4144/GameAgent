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


class SiliconFlowLLMClient(LLMClient):
    """LLM client that calls the SiliconFlow OpenAI-compatible API."""

    def __init__(
        self,
        api_key: str,
        model: str,
        base_url: str = "https://api.siliconflow.cn/v1",
        temperature: float = 0.3,
        max_tokens: int = 4096,
    ):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.temperature = temperature
        self.max_tokens = max_tokens

    def complete(self, role: Role, prompt: str) -> str:
        import json
        import urllib.request

        url = f"{self.base_url}/chat/completions"
        data = json.dumps({
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }).encode("utf-8")

        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        with urllib.request.urlopen(req, timeout=120) as resp:
            result = json.loads(resp.read().decode("utf-8"))

        return result["choices"][0]["message"]["content"]
