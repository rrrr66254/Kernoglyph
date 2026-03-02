from dataclasses import dataclass
from pathlib import Path


@dataclass
class KernoglyphConfig:
    company_name: str = "Kernoglyph"
    workspace_root: Path = Path(__file__).resolve().parents[1] / "workspace"
    max_fix_iterations: int = 2
