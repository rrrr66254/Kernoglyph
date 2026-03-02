import subprocess
from pathlib import Path


def test_cli_dry_run_creates_workspace_project():
    root = Path(__file__).resolve().parents[1]
    cmd = ["python", "-m", "kernoglyph", "Build a Next.js dashboard. No deploy.", "--mode", "fast", "--dry-run"]
    out = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert out.returncode == 0
    workspace = root / "workspace"
    assert any(p.is_dir() for p in workspace.iterdir())
