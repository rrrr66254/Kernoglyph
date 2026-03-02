from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def has_command(command: str) -> bool:
    return shutil.which(command) is not None


def run_cmd(cmd: list[str], cwd: Path) -> tuple[int, str]:
    proc = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)
    return proc.returncode, proc.stdout + proc.stderr
