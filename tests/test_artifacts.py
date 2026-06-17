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
