from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class RegressionResult:
    name: str
    status: str
    compile_returncode: int | None
    sim_returncode: int | None
    elapsed_seconds: float
    artifact_dir: Path
    compile_log: Path
    simulation_log: Path
    command: list[str] = field(default_factory=list)
    reason: str = ""
    vcd_files: list[Path] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return self.status == "PASS"

