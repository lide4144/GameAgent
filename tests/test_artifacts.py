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
    assert repo.exists("docs/nested/file.md") is True


def test_exists(repo):
    repo.write_text("docs/GDD.md", "x")
    assert repo.exists("docs/GDD.md") is True
    assert repo.exists("docs/missing.md") is False


def test_path(repo):
    assert repo.path("docs/GDD.md") == (repo.root / "docs/GDD.md").resolve()


def test_relative_path_with_dotdot_stays_inside_root(repo):
    repo.write_text("docs/../GDD.md", "# Pong\n")
    assert repo.read_text("GDD.md") == "# Pong\n"


def test_read_missing_file_raises(repo):
    with pytest.raises(FileNotFoundError):
        repo.read_text("missing.md")


def test_write_text_with_dotdot_raises(repo):
    with pytest.raises(ValueError):
        repo.write_text("../escape.txt", "x")


def test_read_text_with_dotdot_raises(repo):
    with pytest.raises(ValueError):
        repo.read_text("../escape.txt")


def test_exists_with_dotdot_raises(repo):
    with pytest.raises(ValueError):
        repo.exists("../escape.txt")


def test_path_with_dotdot_raises(repo):
    with pytest.raises(ValueError):
        repo.path("../escape.txt")


def test_absolute_path_raises(repo):
    absolute_path = Path.cwd() / "evil.txt"
    with pytest.raises(ValueError):
        repo.write_text(str(absolute_path), "x")


def test_external_absolute_path_raises(repo):
    with pytest.raises(ValueError):
        repo.write_text("/tmp/evil.txt", "x")
