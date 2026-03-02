from pathlib import Path

from ..fs_tools import write_text


def deploy_render(project_path: Path) -> str:
    render_yaml = """services:
  - type: web
    name: kernoglyph-service
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn main:app --host 0.0.0.0 --port 8000
"""
    write_text(project_path / "render.yaml", render_yaml)
    return "Generated render.yaml. Deploy via Render dashboard or render CLI."
