from pathlib import Path


class ArtifactRepository:
    def __init__(self, root: Path):
        self.root = Path(root)

    def write_text(self, relative_path: str, content: str) -> None:
        target = self.root / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def read_text(self, relative_path: str) -> str:
        target = self.root / relative_path
        return target.read_text(encoding="utf-8")

    def exists(self, relative_path: str) -> bool:
        return (self.root / relative_path).exists()

    def path(self, relative_path: str) -> Path:
        return self.root / relative_path
