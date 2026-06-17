from pathlib import Path


class ArtifactRepository:
    """Filesystem storage for agent artifacts, rooted at a single directory.

    All public methods accept only relative paths and reject any path that
    resolves outside the repository root, including absolute paths and paths
    containing ``..`` segments that escape the root.

    Note:
        ``pathlib.Path.resolve()`` follows symlinks. Callers must trust the
        root directory and any symlinks within it; symlink-based escapes are
        not mitigated in this phase.
    """

    def __init__(self, root: Path):
        """Initialize the repository with the given root directory.

        Args:
            root: Directory under which all artifacts are stored.
        """
        self.root = Path(root)
        self._root = self.root.resolve()

    def _resolve(self, relative_path: str) -> Path:
        """Validate ``relative_path`` and return its resolved absolute location.

        Args:
            relative_path: Path relative to the repository root.

        Returns:
            Resolved absolute path inside the repository root.

        Raises:
            ValueError: If ``relative_path`` is absolute or resolves outside
                the repository root.
        """
        path = Path(relative_path)
        if path.is_absolute():
            raise ValueError(f"absolute paths are not allowed: {relative_path!r}")

        target = (self._root / relative_path).resolve()
        if not target.is_relative_to(self._root):
            raise ValueError(f"path escapes repository root: {relative_path!r}")

        return target

    def write_text(self, relative_path: str, content: str) -> None:
        """Write ``content`` as UTF-8 text to ``relative_path``.

        Parent directories are created automatically. Raises ``ValueError`` for
        absolute paths or paths that escape the repository root.
        """
        target = self._resolve(relative_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def read_text(self, relative_path: str) -> str:
        """Read and return the UTF-8 text content at ``relative_path``.

        Raises ``ValueError`` for absolute paths or paths that escape the
        repository root, and ``FileNotFoundError`` if the file does not exist.
        """
        target = self._resolve(relative_path)
        return target.read_text(encoding="utf-8")

    def exists(self, relative_path: str) -> bool:
        """Return whether ``relative_path`` exists in the repository.

        Raises ``ValueError`` for absolute paths or paths that escape the
        repository root.
        """
        target = self._resolve(relative_path)
        return target.exists()

    def path(self, relative_path: str) -> Path:
        """Return the resolved absolute repository path for ``relative_path``.

        Raises ``ValueError`` for absolute paths or paths that escape the
        repository root.
        """
        return self._resolve(relative_path)
