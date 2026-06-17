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
