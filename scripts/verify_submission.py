"""Verify a packaged submission and optionally execute it on official inputs."""
from __future__ import annotations

import argparse
import hashlib
import py_compile
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path



EXPECTED_MEMBERS = {
    "script.py",
    "requirements.txt",
    "model/base_prod40.zip",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify(archive_path: Path, test: Path | None, catalog: Path | None) -> None:
    if not archive_path.is_file():
        raise FileNotFoundError(archive_path)

    with zipfile.ZipFile(archive_path) as archive:
        entries = archive.infolist()
        names = [member.filename for member in entries if not member.is_dir()]
        if len(names) != len(set(names)):
            raise RuntimeError("Duplicate archive members")
        members = set(names)
        missing = EXPECTED_MEMBERS - members
        if missing:
            raise RuntimeError(f"Missing archive members: {sorted(missing)}")

        if members != EXPECTED_MEMBERS or any(
            stat.S_ISLNK(member.external_attr >> 16)
            or (member.is_dir() and member.filename != "model/")
            for member in entries
        ):
            raise RuntimeError("Unexpected archive members or symlink")
        broken = archive.testzip()
        if broken is not None:
            raise RuntimeError(f"CRC verification failed: {broken}")

        with tempfile.TemporaryDirectory(prefix="vessel-verify-") as temporary:
            root = Path(temporary)
            archive.extractall(root, members=sorted(EXPECTED_MEMBERS))
            py_compile.compile(str(root / "script.py"), doraise=True)

            print("crc=true")
            print("compiled=true")
            print(f"bytes={archive_path.stat().st_size}")
            print(f"sha256={sha256(archive_path)}")

            if test is None and catalog is None:
                return
            if test is None or catalog is None:
                raise ValueError("--test and --catalog must be supplied together")

            data = root / "data"
            data.mkdir()
            shutil.copy2(test, data / "test.csv")
            shutil.copy2(catalog, data / "vessel_catalog.csv")
            started = time.monotonic()
            process = subprocess.run(
                [sys.executable, str(root / "script.py")],
                cwd=root,
                capture_output=True,
                text=True,
                timeout=1800,
            )
            if process.returncode:
                raise RuntimeError(process.stderr[-8000:])

            import pandas as pd
            prediction = pd.read_csv(root / "output" / "submission.csv")
            expected = pd.read_csv(test)
            if list(prediction.columns) != ["sample_id", "target_vessel_id"]:
                raise RuntimeError("Unexpected submission columns")
            if prediction.sample_id.tolist() != expected.sample_id.tolist():
                raise RuntimeError("sample_id order mismatch")
            if prediction.target_vessel_id.isna().any():
                raise RuntimeError("Missing target_vessel_id")
            print(f"runtime_s={time.monotonic() - started:.3f}")
            print(f"rows={len(prediction)}")
            print(process.stdout.strip())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("--test", type=Path)
    parser.add_argument("--catalog", type=Path)
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_args()
    verify(
        arguments.archive.resolve(),
        arguments.test.resolve() if arguments.test else None,
        arguments.catalog.resolve() if arguments.catalog else None,
    )

