from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import tomllib


@dataclass(frozen=True)
class ProjectConfig:
    name: str = "rtl-regression"


@dataclass(frozen=True)
class PathsConfig:
    rtl: list[Path] = field(default_factory=lambda: [Path("rtl")])
    testbenches: list[Path] = field(default_factory=lambda: [Path("tb")])
    include: list[Path] = field(default_factory=list)
    output: Path = Path("build/regression")


@dataclass(frozen=True)
class DiscoveryConfig:
    patterns: list[str] = field(default_factory=lambda: ["*_tb.v", "tb_*.v"])
    exclude: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class SimulationConfig:
    timescale: str = "1ns/1ps"
    timeout_seconds: int = 20
    extra_iverilog_args: list[str] = field(default_factory=list)
    extra_vvp_args: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class RegressionConfig:
    root: Path
    project: ProjectConfig = field(default_factory=ProjectConfig)
    paths: PathsConfig = field(default_factory=PathsConfig)
    discovery: DiscoveryConfig = field(default_factory=DiscoveryConfig)
    simulation: SimulationConfig = field(default_factory=SimulationConfig)

    def resolve(self, path: Path) -> Path:
        return path if path.is_absolute() else self.root / path


def load_config(config_path: Path) -> RegressionConfig:
    config_path = config_path.resolve()
    root = config_path.parent
    if not config_path.exists():
        return RegressionConfig(root=root)

    with config_path.open("rb") as handle:
        data = tomllib.load(handle)

    return RegressionConfig(
        root=root,
        project=ProjectConfig(
            name=data.get("project", {}).get("name", "rtl-regression"),
        ),
        paths=PathsConfig(
            rtl=_path_list(data, "paths", "rtl", ["rtl"]),
            testbenches=_path_list(data, "paths", "testbenches", ["tb"]),
            include=_path_list(data, "paths", "include", []),
            output=Path(data.get("paths", {}).get("output", "build/regression")),
        ),
        discovery=DiscoveryConfig(
            patterns=list(data.get("discovery", {}).get("patterns", ["*_tb.v", "tb_*.v"])),
            exclude=list(data.get("discovery", {}).get("exclude", [])),
        ),
        simulation=SimulationConfig(
            timescale=data.get("simulation", {}).get("timescale", "1ns/1ps"),
            timeout_seconds=int(data.get("simulation", {}).get("timeout_seconds", 20)),
            extra_iverilog_args=list(data.get("simulation", {}).get("extra_iverilog_args", [])),
            extra_vvp_args=list(data.get("simulation", {}).get("extra_vvp_args", [])),
        ),
    )


def _path_list(data: dict, section: str, key: str, default: list[str]) -> list[Path]:
    values = data.get(section, {}).get(key, default)
    return [Path(value) for value in values]

