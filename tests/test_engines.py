# tests/test_engines.py
from abc import ABC

from game_agent.engines.base import GameEngine
from game_agent.engines.godot import GodotEngine


def test_game_engine_is_abstract():
    assert issubclass(GameEngine, ABC)


def test_godot_engine_is_a_game_engine():
    assert issubclass(GodotEngine, GameEngine)
