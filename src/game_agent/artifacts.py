from pathlib import Path


class ArtifactRepository:
    def __init__(self, root: Path):
        self.root = Path(root)

    def _resolve(self, relative_path: str) -> Path:
        path = Path(relative_path)
        if path.is_absolute():
            raise ValueError(f"absolute paths are not allowed: {relative_path!r}")

        target = (self.root / relative_path).resolve()
        root = self.root.resolve()
        if not target.is_relative_to(root):
            raise ValueError(f"path escapes repository root: {relative_path!r}")

        return target

    def write_text(self, relative_path: str, content: str) -> None:
        target = self._resolve(relative_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def read_text(self, relative_path: str) -> str:
        target = self._resolve(relative_path)
        return target.read_text(encoding="utf-8")

    def exists(self, relative_path: str) -> bool:
        target = self._resolve(relative_path)
        return target.exists()

    def path(self, relative_path: str) -> Path:
        return self._resolve(relative_path)
