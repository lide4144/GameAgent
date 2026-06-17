# GameAgent Phase 1: Core Framework + GDD Generation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the foundational Python framework so that running a CLI command with a natural-language prompt produces a `docs/GDD.md` file inside a target output directory.

**Architecture:** The system is built around an `Orchestrator` that drives a `Phase` state machine. Each phase delegates to an `Agent`. Agents read from and write to an `ArtifactRepository` (filesystem-based). Agents use an `LLMClient` abstraction, which can be swapped between a real LLM provider and a deterministic fake for tests. Phase 1 implements only the `DESIGN` phase and the `DesignerAgent`.

**Tech Stack:** Python 3.10+, pytest, dataclasses, pathlib, optional `pyyaml` for future config. No external LLM SDK in Phase 1; use a pluggable fake client.

---

## File Structure

```
/home/programer/GameAgent/
├── pyproject.toml
├── README.md
├── .gitignore
├── src/
│   └── game_agent/
│       ├── __init__.py
│       ├── domain.py          # Phase, Role, TaskResult, GamePrompt, GDD
│       ├── artifacts.py       # ArtifactRepository
│       ├── llm.py             # LLMClient, FakeLLMClient
│       ├── agents/
│       │   ├── __init__.py
│       │   ├── base.py        # Agent ABC
│       │   └── designer.py    # DesignerAgent
│       └── orchestrator.py    # Orchestrator, PhaseMachine
├── tests/
│   ├── __init__.py
│   ├── test_domain.py
│   ├── test_artifacts.py
│   ├── test_llm.py
│   ├── test_agents.py
│   └── test_orchestrator.py
└── cli.py                     # CLI entry point
```

---

## Task 1: Bootstrap Project

**Files:**
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `src/game_agent/__init__.py`
- Create: `tests/__init__.py`

- [ ] **Step 1: Write the failing test**

Create `tests/test_bootstrap.py`:

```python
def test_pyproject_exists():
    from pathlib import Path
    assert Path("pyproject.toml").exists()

def test_package_importable():
    import game_agent
    assert game_agent.__version__ == "0.1.0"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_bootstrap.py -v`

Expected: `ModuleNotFoundError: No module named 'game_agent'` and `AssertionError` on pyproject.

- [ ] **Step 3: Write minimal implementation**

Create `pyproject.toml`:

```toml
[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"

[project]
name = "game_agent"
version = "0.1.0"
description = "Multi-agent automated game development system"
requires-python = ">=3.10"
dependencies = []

[project.optional-dependencies]
dev = ["pytest>=7.0"]

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
```

Create `src/game_agent/__init__.py`:

```python
__version__ = "0.1.0"
```

Create empty `tests/__init__.py` and `src/game_agent/agents/__init__.py`.

Create `.gitignore`:

```gitignore
__pycache__/
*.pyc
*.pyo
*.egg-info/
.pytest_cache/
.venv/
output/
.superpowers/
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_bootstrap.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

Run:

```bash
git init
git add pyproject.toml .gitignore src/game_agent/__init__.py src/game_agent/agents/__init__.py tests/__init__.py tests/test_bootstrap.py
git commit -m "chore: bootstrap project with pytest config"
```

---

## Task 2: Domain Models

**Files:**
- Create: `src/game_agent/domain.py`
- Create: `tests/test_domain.py`

- [ ] **Step 1: Write the failing test**

Create `tests/test_domain.py`:

```python
from game_agent.domain import Phase, Role, TaskResult, GamePrompt, GDD


def test_phase_enum_values():
    assert Phase.DESIGN.value == "design"
    assert Phase.RED.value == "red"
    assert Phase.GREEN.value == "green"


def test_role_enum_values():
    assert Role.DESIGNER.value == "designer"
    assert Role.PROGRAMMER.value == "programmer"


def test_task_result_defaults():
    result = TaskResult(success=True, output="gdd written")
    assert result.success is True
    assert result.output == "gdd written"
    assert result.error is None


def test_game_prompt_creation():
    prompt = GamePrompt(text="make a pong game")
    assert prompt.text == "make a pong game"


def test_gdd_creation():
    gdd = GDD(title="Pong", description="A paddle game", mechanics=["ball bounces"])
    assert gdd.title == "Pong"
    assert gdd.mechanics == ["ball bounces"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_domain.py -v`

Expected: `ModuleNotFoundError: No module named 'game_agent.domain'`

- [ ] **Step 3: Write minimal implementation**

Create `src/game_agent/domain.py`:

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_domain.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

Run:

```bash
git add src/game_agent/domain.py tests/test_domain.py
git commit -m "feat(domain): add Phase, Role, TaskResult, GamePrompt, GDD"
```

---

## Task 3: Artifact Repository

**Files:**
- Create: `src/game_agent/artifacts.py`
- Create: `tests/test_artifacts.py`

- [ ] **Step 1: Write the failing test**

Create `tests/test_artifacts.py`:

```python
from pathlib import Path

import pytest

from game_agent.artifacts import ArtifactRepository


@pytest.fixture
def repo(tmp_path):
    return ArtifactRepository(root=tmp_path / "output")


def test_write_and_read_text(repo):
    repo.write_text("docs/GDD.md", "# Pong\n")
    assert repo.read_text("docs/GDD.md") == "# Pong\n"


def test_write_creates_parent_directories(repo):
    repo.write_text("docs/nested/file.md", "nested")
    assert (repo.root / "docs/nested/file.md").exists()


def test_exists(repo):
    repo.write_text("docs/GDD.md", "x")
    assert repo.exists("docs/GDD.md") is True
    assert repo.exists("docs/missing.md") is False


def test_path(repo):
    assert repo.path("docs/GDD.md") == repo.root / "docs/GDD.md"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_artifacts.py -v`

Expected: `ModuleNotFoundError: No module named 'game_agent.artifacts'`

- [ ] **Step 3: Write minimal implementation**

Create `src/game_agent/artifacts.py`:

```python
from pathlib import Path


class ArtifactRepository:
    def __init__(self, root: Path):
        self.root = Path(root)

    def write_text(self, relative_path: str, content: str) -> None:
        target = self.root / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def read_text(self, relative_path: str) -> str:
        target = self.root / relative_path
        return target.read_text(encoding="utf-8")

    def exists(self, relative_path: str) -> bool:
        return (self.root / relative_path).exists()

    def path(self, relative_path: str) -> Path:
        return self.root / relative_path
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_artifacts.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

Run:

```bash
git add src/game_agent/artifacts.py tests/test_artifacts.py
git commit -m "feat(artifacts): add ArtifactRepository for filesystem-based artifacts"
```

---

## Task 4: LLM Client Abstraction

**Files:**
- Create: `src/game_agent/llm.py`
- Create: `tests/test_llm.py`

- [ ] **Step 1: Write the failing test**

Create `tests/test_llm.py`:

```python
import pytest

from game_agent.domain import Role
from game_agent.llm import FakeLLMClient, LLMClient


def test_llm_client_is_abstract():
    with pytest.raises(TypeError):
        LLMClient()


def test_fake_client_returns_deterministic_response():
    client = FakeLLMClient(responses={
        (Role.DESIGNER, "pong"): "# Pong Game\n- ball bounces"
    })
    result = client.complete(Role.DESIGNER, "pong")
    assert result == "# Pong Game\n- ball bounces"


def test_fake_client_returns_default_when_no_match():
    client = FakeLLMClient(default="default response")
    result = client.complete(Role.DESIGNER, "unknown")
    assert result == "default response"


def test_fake_client_records_calls():
    client = FakeLLMClient(default="x")
    client.complete(Role.DESIGNER, "pong")
    client.complete(Role.PROGRAMMER, "code")
    assert len(client.calls) == 2
    assert client.calls[0] == (Role.DESIGNER, "pong")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_llm.py -v`

Expected: `ModuleNotFoundError: No module named 'game_agent.llm'`

- [ ] **Step 3: Write minimal implementation**

Create `src/game_agent/llm.py`:

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_llm.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

Run:

```bash
git add src/game_agent/llm.py tests/test_llm.py
git commit -m "feat(llm): add LLMClient abstraction and FakeLLMClient"
```

---

## Task 5: Agent Base Class

**Files:**
- Create: `src/game_agent/agents/base.py`
- Modify: `tests/test_agents.py` (create)

- [ ] **Step 1: Write the failing test**

Create `tests/test_agents.py`:

```python
import pytest

from game_agent.agents.base import Agent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import Phase, Role, TaskResult
from game_agent.llm import FakeLLMClient


class StubAgent(Agent):
    role = Role.DESIGNER

    def execute(self, phase: Phase, repo: ArtifactRepository, llm: FakeLLMClient) -> TaskResult:
        repo.write_text("stub.txt", "done")
        return TaskResult(success=True, output="stub")


def test_agent_abstract_class_cannot_be_instantiated():
    with pytest.raises(TypeError):
        Agent()


def test_stub_agent_execution(tmp_path):
    repo = ArtifactRepository(tmp_path)
    agent = StubAgent()
    result = agent.execute(Phase.DESIGN, repo, FakeLLMClient())
    assert result.success is True
    assert repo.read_text("stub.txt") == "done"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_agents.py -v`

Expected: `ModuleNotFoundError: No module named 'game_agent.agents.base'`

- [ ] **Step 3: Write minimal implementation**

Create `src/game_agent/agents/base.py`:

```python
from abc import ABC, abstractmethod
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game_agent.artifacts import ArtifactRepository
    from game_agent.domain import Phase, Role, TaskResult
    from game_agent.llm import LLMClient


class Agent(ABC):
    role: "Role"

    @abstractmethod
    def execute(self, phase: "Phase", repo: "ArtifactRepository", llm: "LLMClient") -> "TaskResult":
        ...
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_agents.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

Run:

```bash
git add src/game_agent/agents/base.py tests/test_agents.py
git commit -m "feat(agents): add Agent ABC"
```

---

## Task 6: Designer Agent

**Files:**
- Create: `src/game_agent/agents/designer.py`
- Modify: `tests/test_agents.py`

- [ ] **Step 1: Write the failing test**

Append to `tests/test_agents.py`:

```python
from game_agent.agents.designer import DesignerAgent
from game_agent.domain import GamePrompt, Phase, Role


def test_designer_agent_writes_gdd(tmp_path):
    repo = ArtifactRepository(tmp_path)
    llm = FakeLLMClient(
        responses={
            (Role.DESIGNER, "make a pong game"): "# Pong\n- Ball bounces between paddles"
        },
        default="# Game\n- default"
    )
    agent = DesignerAgent(prompt=GamePrompt("make a pong game"))
    result = agent.execute(Phase.DESIGN, repo, llm)

    assert result.success is True
    assert repo.exists("docs/GDD.md") is True
    assert "Pong" in repo.read_text("docs/GDD.md")


def test_designer_agent_stores_prompt_metadata(tmp_path):
    repo = ArtifactRepository(tmp_path)
    llm = FakeLLMClient(default="# Game\n- x")
    agent = DesignerAgent(prompt=GamePrompt("make a pong game"))
    agent.execute(Phase.DESIGN, repo, llm)

    assert "make a pong game" in repo.read_text("docs/prompt.txt")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_agents.py::test_designer_agent_writes_gdd -v`

Expected: `ModuleNotFoundError: No module named 'game_agent.agents.designer'`

- [ ] **Step 3: Write minimal implementation**

Create `src/game_agent/agents/designer.py`:

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_agents.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

Run:

```bash
git add src/game_agent/agents/designer.py tests/test_agents.py
git commit -m "feat(agents): add DesignerAgent that writes GDD from prompt"
```

---

## Task 7: Orchestrator

**Files:**
- Create: `src/game_agent/orchestrator.py`
- Create: `tests/test_orchestrator.py`

- [ ] **Step 1: Write the failing test**

Create `tests/test_orchestrator.py`:

```python
from game_agent.agents.designer import DesignerAgent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import GamePrompt, Phase
from game_agent.llm import FakeLLMClient
from game_agent.orchestrator import Orchestrator


def test_orchestrator_runs_design_phase(tmp_path):
    repo = ArtifactRepository(tmp_path / "output")
    llm = FakeLLMClient(default="# Pong\n- Ball bounces")
    agent = DesignerAgent(prompt=GamePrompt("make a pong game"))
    orchestrator = Orchestrator(repo=repo, llm=llm)

    result = orchestrator.run(agent=agent, phase=Phase.DESIGN)

    assert result.success is True
    assert repo.exists("docs/GDD.md")
    assert "Pong" in repo.read_text("docs/GDD.md")


def test_orchestrator_tracks_completed_phase(tmp_path):
    repo = ArtifactRepository(tmp_path / "output")
    llm = FakeLLMClient(default="# Game\n- x")
    agent = DesignerAgent(prompt=GamePrompt("make a game"))
    orchestrator = Orchestrator(repo=repo, llm=llm)

    orchestrator.run(agent=agent, phase=Phase.DESIGN)

    assert orchestrator.completed_phases == [Phase.DESIGN]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_orchestrator.py -v`

Expected: `ModuleNotFoundError: No module named 'game_agent.orchestrator'`

- [ ] **Step 3: Write minimal implementation**

Create `src/game_agent/orchestrator.py`:

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_orchestrator.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

Run:

```bash
git add src/game_agent/orchestrator.py tests/test_orchestrator.py
git commit -m "feat(orchestrator): add Orchestrator that runs a single phase"
```

---

## Task 8: CLI Entry Point

**Files:**
- Create: `cli.py`
- Create: `tests/test_cli.py`

- [ ] **Step 1: Write the failing test**

Create `tests/test_cli.py`:

```python
from pathlib import Path

from game_agent.cli import main
from game_agent.llm import FakeLLMClient


def test_cli_generates_gdd(tmp_path, monkeypatch):
    output = tmp_path / "out"
    llm = FakeLLMClient(default="# Pong\n- Ball bounces")
    monkeypatch.setattr("game_agent.cli.create_llm_client", lambda: llm)

    main(["--prompt", "make a pong game", "--output", str(output)])

    gdd_path = output / "docs/GDD.md"
    assert gdd_path.exists()
    assert "Pong" in gdd_path.read_text(encoding="utf-8")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_cli.py -v`

Expected: `ModuleNotFoundError: No module named 'game_agent.cli'`

- [ ] **Step 3: Write minimal implementation**

Create `src/game_agent/cli.py`:

```python
import argparse
from pathlib import Path

from game_agent.agents.designer import DesignerAgent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import GamePrompt, Phase
from game_agent.llm import FakeLLMClient
from game_agent.orchestrator import Orchestrator


def create_llm_client():
    # Phase 1 uses a fake client by default.
    return FakeLLMClient(default="# Game\n- Generated design")


def main(argv=None):
    parser = argparse.ArgumentParser(description="GameAgent: automated game development")
    parser.add_argument("--prompt", required=True, help="Natural language game description")
    parser.add_argument("--output", default="output", help="Output directory")
    args = parser.parse_args(argv)

    repo = ArtifactRepository(Path(args.output))
    llm = create_llm_client()
    agent = DesignerAgent(prompt=GamePrompt(args.prompt))
    orchestrator = Orchestrator(repo=repo, llm=llm)

    result = orchestrator.run(agent=agent, phase=Phase.DESIGN)
    if not result.success:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_cli.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

Run:

```bash
git add src/game_agent/cli.py tests/test_cli.py
git commit -m "feat(cli): add CLI entry point for prompt-to-GDD"
```

---

## Task 9: End-to-End Smoke Test

**Files:**
- Create: `tests/test_end_to_end.py`

- [ ] **Step 1: Write the failing test**

Create `tests/test_end_to_end.py`:

```python
from game_agent.cli import main
from game_agent.llm import FakeLLMClient


def test_end_to_end_pong(tmp_path, monkeypatch):
    output = tmp_path / "pong"
    llm = FakeLLMClient(default="""# Pong

## Description
A classic two-player paddle game.

## Mechanics
- Ball bounces between paddles
- Player uses W/S to move
- First to 5 points wins
""")
    monkeypatch.setattr("game_agent.cli.create_llm_client", lambda: llm)

    result = main(["--prompt", "make a pong game", "--output", str(output)])

    gdd = output / "docs/GDD.md"
    prompt_file = output / "docs/prompt.txt"

    assert result == str(output)
    assert gdd.exists()
    assert "Pong" in gdd.read_text(encoding="utf-8")
    assert prompt_file.exists()
    assert "make a pong game" in prompt_file.read_text(encoding="utf-8")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_end_to_end.py::test_end_to_end_pong -v`

Expected: FAIL — `main()` currently returns `None`, test expects the output path.

- [ ] **Step 3: Write minimal implementation**

Modify `src/game_agent/cli.py`: change the end of `main()` to return the output path.

```python
    result = orchestrator.run(agent=agent, phase=Phase.DESIGN)
    if not result.success:
        raise SystemExit(1)
    return args.output
```

- [ ] **Step 4: Run full test suite**

Run: `pytest -v`

Expected: ALL PASS

- [ ] **Step 5: Commit**

Run:

```bash
git add tests/test_end_to_end.py
git commit -m "test(e2e): add end-to-end smoke test for prompt-to-GDD"
```

---

## Self-Review Checklist

- [ ] **Spec coverage:**
  - Hybrid orchestration → Phase 1 implements single-phase orchestrator, multi-phase in future plan.
  - Agent roles → Designer implemented; others in future plans.
  - Artifact Repository → implemented.
  - LLM routing abstraction → implemented as pluggable client.
  - TDD build mode → every task follows red-green-refactor with explicit test and commit steps.

- [ ] **Placeholder scan:**
  - No TBD/TODO/"implement later"/"similar to Task N".
  - Every code step shows actual code.

- [ ] **Type consistency:**
  - `Phase` enum values match across domain and orchestrator tests.
  - `Role` used consistently in LLM client and agents.
  - `TaskResult` signature stable.

## Known Limitations / Next Plans

- This plan intentionally implements only the `DESIGN` phase and `DesignerAgent`.
- Future plans will add:
  - `ProgrammerAgent` (Green phase)
  - `TesterAgent` (Red phase)
  - `ReviewerAgent` (Refactor phase)
  - `ArtistAgent` (Asset phase)
  - `TestRunner` integration with Unity Test Framework
  - Multi-phase loop with failure recovery
