def test_pyproject_exists():
    from pathlib import Path
    assert Path("pyproject.toml").exists()


def test_package_importable():
    import game_agent
    assert game_agent.__version__ == "0.1.0"
