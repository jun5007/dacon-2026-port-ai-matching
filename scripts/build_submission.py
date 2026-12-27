"""Build the final DACON code-submission archive from a frozen base ZIP."""
from __future__ import annotations

import argparse
import hashlib
import shutil
import tempfile
import zipfile
from pathlib import Path


REPOSITORY = Path(__file__).resolve().parents[1]
POLICY = REPOSITORY / "src" / "final_policy.py"
REQUIREMENTS = REPOSITORY / "requirements.txt"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build(base: Path, output: Path) -> None:
    if base.resolve() == output.resolve():
        raise ValueError("Output must not overwrite the base archive")
    if not base.is_file():
        raise FileNotFoundError(base)
    if not POLICY.is_file() or not REQUIREMENTS.is_file():
        raise RuntimeError("Repository source files are incomplete")

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="vessel-submit-") as temporary:
        stage = Path(temporary)
        model = stage / "model"
        model.mkdir()
        shutil.copy2(POLICY, stage / "script.py")
        shutil.copy2(REQUIREMENTS, stage / "requirements.txt")
        shutil.copy2(base, model / "base_prod40.zip")

        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED) as archive:
            archive.write(stage / "script.py", "script.py")
            archive.write(stage / "requirements.txt", "requirements.txt")
            archive.write(model / "base_prod40.zip", "model/base_prod40.zip")

    with zipfile.ZipFile(output) as archive:
        broken = archive.testzip()
        if broken is not None:
            raise RuntimeError(f"CRC verification failed: {broken}")

    print(f"built={output}")
    print(f"bytes={output.stat().st_size}")
    print(f"sha256={sha256(output)}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_args()
    build(arguments.base.resolve(), arguments.output.resolve())

