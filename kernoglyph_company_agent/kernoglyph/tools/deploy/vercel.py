from pathlib import Path

from ..shell_tools import has_command, run_cmd


def deploy_vercel(project_path: Path) -> str:
    if has_command("vercel"):
        code, logs = run_cmd(["vercel", "--prod", "--yes"], cwd=project_path)
        return f"Vercel deploy exit={code}\n{logs}"
    return "Vercel CLI not installed. Run: npm i -g vercel && vercel --prod --yes"
