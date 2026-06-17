# src/game_agent/cli.py
import argparse
import sys
from pathlib import Path
from typing import Optional

from game_agent.agents.designer import DesignerAgent
from game_agent.agents.programmer import ProgrammerAgent
from game_agent.agents.tester import TesterAgent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import GamePrompt, Phase
from game_agent.engines.godot import GodotEngine
from game_agent.llm import FakeLLMClient, LLMClient
from game_agent.orchestrator import Orchestrator


def create_llm_client() -> LLMClient:
    """Return the LLM client used by the CLI."""
    return FakeLLMClient(default="# Game\n- Generated design")


def main(argv: Optional[list[str]] = None) -> None:
    """Run GameAgent from the command line."""
    parser = argparse.ArgumentParser(description="GameAgent: automated game development")
    parser.add_argument("--prompt", required=True, help="Natural language game description")
    parser.add_argument("--output", default="output", help="Output directory")
    parser.add_argument(
        "--engine",
        default="godot",
        choices=["godot"],
        help="Target game engine (default: godot)",
    )
    args = parser.parse_args(argv)

    if not args.prompt.strip():
        parser.error("--prompt must be a non-empty string")

    output_root = Path(args.output)
    repo = ArtifactRepository(output_root)
    llm = create_llm_client()
    engine = GodotEngine()
    engine.bootstrap(output_root / "godot_project")

    prompt = GamePrompt(args.prompt)
    orchestrator = Orchestrator(repo=repo, llm=llm)
    result = orchestrator.run_pipeline(
        prompt=prompt,
        agents={
            Phase.DESIGN: DesignerAgent(prompt=prompt),
            Phase.RED: TesterAgent(),
            Phase.GREEN: ProgrammerAgent(),
        },
        phases=[Phase.DESIGN, Phase.RED, Phase.GREEN],
    )

    if not result.success:
        print(result.error or "GameAgent failed", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
