"""Headless GUT execution benchmark: NL prompt -> GDD -> tests -> code -> GUT headless run.

Proves the GameAgent pipeline's full loop with a real Godot 4 binary:
    GODOT_BIN env or --godot points to the editor binary.
Zero external APIs: uses the repo's own FakeLLM responses (deterministic),
so what is measured is the ENGINE loop, not LLM quality.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from game_agent.cli import main  # noqa: E402
from game_agent.domain import Role  # noqa: E402
from game_agent.llm import LLMClient  # noqa: E402
from game_agent.engines.godot import GodotEngine  # noqa: E402

DESIGN = """# Pong

## Description
Two paddles, one ball, first to 5 wins.

## Mechanics
- Player paddle moves with W/S
- Ball resets to center after scoring
"""

TESTER = (
    "=== tests/unit/test_paddle.gd ===\n"
    "extends GutTest\n"
    "func test_paddle_moves_up():\n"
    "    var paddle = Paddle.new()\n"
    "    paddle.move_up(1.0)\n"
    "    assert_eq(paddle.position.y, -200.0)\n"
    "=== tests/unit/test_ball.gd ===\n"
    "extends GutTest\n"
    "func test_ball_resets_to_center():\n"
    "    var ball = Ball.new()\n"
    "    ball.position = Vector2(500, 500)\n"
    "    ball.reset()\n"
    "    assert_eq(ball.position, Vector2.ZERO)\n"
)

PROGRAMMER = (
    "=== scripts/paddle.gd ===\n"
    "class_name Paddle\n"
    "extends ColorRect\n"
    "func move_up(delta: float) -> void:\n"
    "\tposition.y -= 200 * delta\n"
    "=== scripts/ball.gd ===\n"
    "class_name Ball\n"
    "extends ColorRect\n"
    "func reset() -> void:\n"
    "\tposition = Vector2.ZERO\n"
    "=== scripts/game_manager.gd ===\n"
    "extends Node\n"
    "=== scenes/main.tscn ===\n"
    "[gd_scene load_steps=2 format=3]\n"
    "[ext_resource type=\"Script\" path=\"res://scripts/game_manager.gd\" id=\"1_abc\"]\n"
    "[node name=\"Main\" type=\"Node2D\"]\n"
    "[node name=\"GameManager\" type=\"Node\" parent=\".\"]\n"
    "script = ExtResource(\"1_abc\")\n"
)


class RoleFake(LLMClient):
    def __init__(self):
        self.calls = 0

    def complete(self, role: Role, prompt: str) -> str:
        self.calls += 1
        return {Role.DESIGNER: DESIGN, Role.TESTER: TESTER, Role.PROGRAMMER: PROGRAMMER}.get(role, "")


def ensure_gut(proj: Path, gut_ver: str):
    """Ensure project uses GUT >= 9.6 (Godot 4.7 compatible): gut.gd 9.3 crashes
    in GutRunner._setup_gui against 4.7's removed editor APIs."""
    import urllib.request
    import zipfile
    import shutil
    gut_dir = proj / 'addons' / 'gut'
    cache = Path.home() / '.cache' / 'game_agent' / f'gut-{gut_ver}.zip'
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(f'https://github.com/bitwes/Gut/archive/refs/tags/v{gut_ver}.zip', cache)
    if gut_dir.exists():
        shutil.rmtree(gut_dir)
    with zipfile.ZipFile(cache) as zf:
        prefix = f'Gut-{gut_ver}/addons/gut/'
        addons_dir = proj / 'addons'
        addons_dir.mkdir(exist_ok=True)
        for name in zf.namelist():
            if name.startswith(prefix) and not name.endswith('/'):
                target = addons_dir / 'gut' / name[len(prefix):]
                target.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(name) as src, open(target, 'wb') as dst:
                    dst.write(src.read())


def run(out_dir: str, godot: str):
    os.environ['GODOT_BINARY'] = godot
    fake = RoleFake()
    import game_agent.cli as cli
    cli.create_llm_client = lambda: fake
    t0 = time.perf_counter()
    main(['--prompt', 'make a pong game', '--output', out_dir])
    gen_s = time.perf_counter() - t0

    proj = Path(out_dir) / 'godot_project'
    ensure_gut(proj, '9.6.1')
    errors = GodotEngine().validate_project(proj)
    t1 = time.perf_counter()
    ok, output = GodotEngine().run_tests(proj)
    test_s = time.perf_counter() - t1

    tail = [l for l in output.splitlines() if l.strip()][-12:]
    print(f'generation: {gen_s:.1f}s | llm calls: {fake.calls} | validate errors: {errors}')
    print(f'GUT headless run: {test_s:.1f}s | success: {ok}')
    print('\n'.join('  ' + l for l in tail))
    import json
    json.dump({'name': 'gameagent_headless_gut', 'stamp': time.strftime('%Y-%m-%d'),
               'godot': subprocess.run([godot, '--headless', '--version'], capture_output=True, text=True).stdout.strip().splitlines()[-1],
               'gut': '9.6.1 (upgraded from 9.3.0 for Godot 4.7 compat)',
               'pipeline_generation_seconds': round(gen_s, 2),
               'gut_run_seconds': round(test_s, 1),
               'all_tests_passed': bool(ok),
               'validate_errors': errors,
               'gut_tail': tail},
              open(Path(__file__).resolve().parents[1] / '.gut_result.json', 'w'), indent=1)
    return 0 if ok else 1


if __name__ == '__main__':
    godot = os.environ.get('GODOT_BIN', '/home/lide/tools/godot4')
    sys.exit(run('/tmp/gameagent_pong', godot))
