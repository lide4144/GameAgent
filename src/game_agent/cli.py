import argparse
import sys
from pathlib import Path
from typing import Optional

from game_agent.agents.designer import DesignerAgent
from game_agent.artifacts import ArtifactRepository
from game_agent.domain import GamePrompt, Phase
from game_agent.llm import FakeLLMClient, LLMClient
from game_agent.orchestrator import Orchestrator


def create_llm_client() -> LLMClient:
    """Return the LLM client used by the CLI."""
    # Phase 1 uses a fake client by default.
    return FakeLLMClient(default="# Game\n- Generated design")


def main(argv: Optional[list[str]] = None) -> str:
    """Run GameAgent from the command line.

    Args:
        argv: Command-line arguments. Defaults to ``sys.argv`` when ``None``.

    Returns:
        The output directory path used for generated artifacts.
    """
    parser = argparse.ArgumentParser(description="GameAgent: automated game development")
    parser.add_argument("--prompt", required=True, help="Natural language game description")
    parser.add_argument("--output", default="output", help="Output directory")
    args = parser.parse_args(argv)

    if not args.prompt.strip():
        parser.error("--prompt must be a non-empty string")

    repo = ArtifactRepository(Path(args.output))
    llm = create_llm_client()
    agent = DesignerAgent(prompt=GamePrompt(args.prompt))
    orchestrator = Orchestrator(repo=repo, llm=llm)

    result = orchestrator.run(agent=agent, phase=Phase.DESIGN)
    if not result.success:
        print(result.error or "GameAgent failed", file=sys.stderr)
        raise SystemExit(1)

    return args.output


if __name__ == "__main__":
    main()
