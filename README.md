# GameAgent

Multi-agent automated game development system.

## Phase 1: Core Framework + GDD Generation

GameAgent takes a natural-language game description and produces a Game Design Document (GDD) in a target output directory.

## Installation

```bash
pip install -e ".[dev]"
```

## Usage

```bash
game-agent --prompt "make a pong game" --output ./output
```

After running, check `./output/docs/GDD.md` for the generated design.

You can also run the package as a module:

```bash
python -m game_agent --prompt "make a pong game" --output ./output
```

## Running Tests

```bash
pytest -v
```

## Phase 1 Scope

- Domain models for phases, roles, prompts, GDD, and task results
- Filesystem artifact repository with path-traversal protection
- Pluggable LLM client abstraction with a deterministic fake for tests
- Agent base class and Designer agent
- Orchestrator that runs a single phase
- CLI entry point

## Known Limitations

- Only the `DESIGN` phase is implemented.
- The LLM client defaults to a fake implementation.
- Generated GDD is raw markdown; structured parsing is planned for later phases.
