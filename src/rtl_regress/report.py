from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
import json

from .result import RegressionResult


def write_reports(results: list[RegressionResult], output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "report.json"
    md_path = output_dir / "report.md"

    payload = [_serialize_result(result) for result in results]
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    md_path.write_text(_markdown_report(results), encoding="utf-8")
    return json_path, md_path


def print_summary(results: list[RegressionResult]) -> None:
    if not results:
        print("No testbenches found.")
        return

    for result in results:
        line = f"{result.status:4} {result.name} ({result.elapsed_seconds:.2f}s)"
        if result.reason:
            line += f" - {result.reason}"
        print(line)

    passed = sum(1 for result in results if result.passed)
    failed = len(results) - passed
    print()
    print(f"{passed} passed, {failed} failed")


def _serialize_result(result: RegressionResult) -> dict:
    data = asdict(result)
    for key, value in list(data.items()):
        if isinstance(value, Path):
            data[key] = str(value)
        elif isinstance(value, list):
            data[key] = [str(item) if isinstance(item, Path) else item for item in value]
    return data


def _markdown_report(results: list[RegressionResult]) -> str:
    passed = sum(1 for result in results if result.passed)
    failed = len(results) - passed
    lines = [
        "# RTL Regression Report",
        "",
        f"- Total: {len(results)}",
        f"- Passed: {passed}",
        f"- Failed: {failed}",
        "",
        "| Test | Status | Time | Reason | VCD |",
        "| --- | --- | ---: | --- | --- |",
    ]
    for result in results:
        vcd = ", ".join(path.name for path in result.vcd_files) or "-"
        reason = result.reason or "-"
        lines.append(
            f"| {result.name} | {result.status} | {result.elapsed_seconds:.2f}s | {reason} | {vcd} |"
        )
    lines.append("")
    return "\n".join(lines)

