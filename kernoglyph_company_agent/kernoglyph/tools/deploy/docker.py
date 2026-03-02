from pathlib import Path

from ..fs_tools import write_text
from ..shell_tools import has_command, run_cmd


def deploy_docker(project_path: Path) -> str:
    dockerfile = """FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD [\"uvicorn\", \"main:app\", \"--host\", \"0.0.0.0\", \"--port\", \"8000\"]
"""
    write_text(project_path / "Dockerfile", dockerfile)
    if has_command("docker"):
        code, logs = run_cmd(["docker", "build", "-t", "kernoglyph-app", "."], cwd=project_path)
        return f"Docker build exit={code}\n{logs}"
    return "Docker not installed. Run docker build -t kernoglyph-app ."
