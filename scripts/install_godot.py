# scripts/install_godot.py
import os
import urllib.request
import zipfile
from pathlib import Path

GODOT_URL = "https://github.com/godotengine/godot/releases/download/4.2.2-stable/Godot_v4.2.2-stable_linux.x86_64.zip"
VERSION = "4.2.2"


def main() -> None:
    tools_dir = Path(".tools")
    tools_dir.mkdir(exist_ok=True)
    zip_path = tools_dir / "godot4.zip"
    binary_path = tools_dir / "Godot_v4.2.2-stable_linux.x86_64"
    symlink_path = tools_dir / "godot"

    if binary_path.exists() and symlink_path.exists():
        print(f"Godot {VERSION} already installed at {binary_path}")
        return

    print(f"Downloading Godot {VERSION}...")
    urllib.request.urlretrieve(GODOT_URL, zip_path)

    print("Extracting...")
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(tools_dir)

    binary_path = binary_path.resolve()
    binary_path.chmod(0o755)
    if symlink_path.exists() or symlink_path.is_symlink():
        symlink_path.unlink()
    symlink_path.symlink_to(binary_path)

    print(f"Godot {VERSION} installed at {symlink_path}")
    print(f"Version: {os.popen(str(symlink_path) + ' --version').read().strip()}")


if __name__ == "__main__":
    main()
