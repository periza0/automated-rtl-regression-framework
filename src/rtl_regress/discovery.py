from __future__ import annotations

from dataclasses import dataclass
from fnmatch import fnmatch
from pathlib import Path

from .config import RegressionConfig


@dataclass(frozen=True)
class Testbench:
    name: str
    path: Path


def discover_rtl_sources(config: RegressionConfig) -> list[Path]:
    sources: list[Path] = []
    for rtl_dir in config.paths.rtl:
        root = config.resolve(rtl_dir)
        if root.exists():
            sources.extend(sorted(root.rglob("*.v")))
            sources.extend(sorted(root.rglob("*.sv")))
    return _unique_paths(sources)


def discover_testbenches(config: RegressionConfig, pattern_override: str | None = None) -> list[Testbench]:
    patterns = [pattern_override] if pattern_override else config.discovery.patterns
    testbenches: list[Testbench] = []

    for tb_dir in config.paths.testbenches:
        root = config.resolve(tb_dir)
        if not root.exists():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file() or path.suffix not in {".v", ".sv"}:
                continue
            rel = path.relative_to(config.root).as_posix()
            if _matches_any(path.name, patterns) and not _matches_any(rel, config.discovery.exclude):
                testbenches.append(Testbench(name=path.stem, path=path))

    return testbenches


def _matches_any(value: str, patterns: list[str]) -> bool:
    return any(fnmatch(value, pattern) for pattern in patterns)


def _unique_paths(paths: list[Path]) -> list[Path]:
    seen: set[Path] = set()
    unique: list[Path] = []
    for path in paths:
        resolved = path.resolve()
        if resolved not in seen:
            seen.add(resolved)
            unique.append(path)
    return unique

