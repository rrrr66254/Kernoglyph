from __future__ import annotations

from pathlib import Path

try:
    import typer
except Exception:  # pragma: no cover
    from types import SimpleNamespace

    class _Typer:
        def __init__(self, **_):
            self._func = None

        def command(self):
            def deco(fn):
                self._func = fn
                return fn

            return deco

        def __call__(self):
            import sys

            args = sys.argv[1:]
            request = args[0] if args else ""
            mode, deploy, dry_run = "auto", "auto", False
            user_api_key, llm_model = None, "llama3.2:3b"
            i = 1
            while i < len(args):
                if args[i] == "--mode":
                    mode = args[i + 1]
                    i += 2
                elif args[i] == "--deploy":
                    deploy = args[i + 1]
                    i += 2
                elif args[i] == "--dry-run":
                    dry_run = True
                    i += 1
                elif args[i] == "--user-api-key":
                    user_api_key = args[i + 1]
                    i += 2
                elif args[i] == "--llm-model":
                    llm_model = args[i + 1]
                    i += 2
                else:
                    i += 1
            self._func(request=request, mode=mode, deploy=deploy, dry_run=dry_run, user_api_key=user_api_key, llm_model=llm_model)

    typer = SimpleNamespace(Typer=_Typer, Argument=lambda *a, **k: ..., Option=lambda default, *a, **k: default)

try:
    from rich.console import Console
    from rich.panel import Panel
except Exception:  # pragma: no cover
    class Console:
        def print(self, *args, **kwargs):
            print(*args)

    class Panel:
        @staticmethod
        def fit(text: str) -> str:
            return text

from .config import KernoglyphConfig
from .graph import build_graph
from .routers import infer_deploy_target, infer_mode, infer_stack, slugify_project_name
from .state import KernoglyphState

app = typer.Typer(help="Kernoglyph company simulator")
console = Console()


@app.command()
def main(
    request: str = typer.Argument(...),
    mode: str = typer.Option("auto", "--mode"),
    deploy: str = typer.Option("auto", "--deploy"),
    dry_run: bool = typer.Option(False, "--dry-run"),
    user_api_key: str | None = typer.Option(None, "--user-api-key"),
    llm_model: str = typer.Option("llama3.2:3b", "--llm-model"),
) -> None:
    cfg = KernoglyphConfig()
    selected_mode = infer_mode(request, mode)
    stack = infer_stack(request)
    deploy_target = infer_deploy_target(request, deploy)
    project_name = slugify_project_name(request)
    state = KernoglyphState(
        request=request,
        mode=selected_mode,
        stack=stack,
        deploy_target=deploy_target,
        dry_run=dry_run,
        project_name=project_name,
        output_path=Path(cfg.workspace_root) / project_name,
        user_api_key=user_api_key,
        llm_model=llm_model,
    )
    console.print(f"Kernoglyph | mode={selected_mode} stack={stack} deploy={deploy_target}")
    out = build_graph().invoke(state)
    out = KernoglyphState.model_validate(out)
    console.print(Panel.fit(f"Kernoglyph handoff summary\n{out.handoff_summary}"))


if __name__ == "__main__":
    app()
