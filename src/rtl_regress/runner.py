from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import shutil
import subprocess
import time

from .config import RegressionConfig
from .discovery import Testbench, discover_rtl_sources, discover_testbenches
from .result import RegressionResult

FAIL_TOKENS = ("FAIL", "FATAL", "ERROR")


def run_regression(
    config: RegressionConfig,
    jobs: int = 1,
    pattern_override: str | None = None,
    keep_going: bool = True,
) -> list[RegressionResult]:
    testbenches = discover_testbenches(config, pattern_override=pattern_override)
    rtl_sources = discover_rtl_sources(config)
    output_dir = config.resolve(config.paths.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    if not testbenches:
        return []

    jobs = max(1, jobs)
    results: list[RegressionResult] = []
    with ThreadPoolExecutor(max_workers=jobs) as executor:
        futures = [
            executor.submit(_run_one, config, testbench, rtl_sources, output_dir)
            for testbench in testbenches
        ]
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            if not keep_going and not result.passed:
                break

    return sorted(results, key=lambda item: item.name)


def _run_one(
    config: RegressionConfig,
    testbench: Testbench,
    rtl_sources: list[Path],
    output_dir: Path,
) -> RegressionResult:
    start = time.monotonic()
    artifact_dir = output_dir / testbench.name
    artifact_dir.mkdir(parents=True, exist_ok=True)

    compile_log = artifact_dir / "compile.log"
    simulation_log = artifact_dir / "simulation.log"
    executable = artifact_dir / f"{testbench.name}.vvp"

    if shutil.which("iverilog") is None or shutil.which("vvp") is None:
        reason = "Icarus Verilog tools not found. Install `iverilog` and `vvp`."
        compile_log.write_text(reason + "\n", encoding="utf-8")
        simulation_log.write_text("", encoding="utf-8")
        return RegressionResult(
            name=testbench.name,
            status="FAIL",
            compile_returncode=None,
            sim_returncode=None,
            elapsed_seconds=time.monotonic() - start,
            artifact_dir=artifact_dir,
            compile_log=compile_log,
            simulation_log=simulation_log,
            reason=reason,
        )

    include_args = [f"-I{config.resolve(path)}" for path in config.paths.include]
    compile_command = [
        "iverilog",
        "-g2012",
        "-Wall",
        "-o",
        str(executable),
        *include_args,
        *config.simulation.extra_iverilog_args,
        *[str(path) for path in rtl_sources],
        str(testbench.path),
    ]

    compile_result = _run_command(
        compile_command,
        cwd=config.root,
        timeout=config.simulation.timeout_seconds,
    )
    compile_log.write_text(_format_command_log(compile_command, compile_result), encoding="utf-8")

    if compile_result.returncode != 0:
        simulation_log.write_text("", encoding="utf-8")
        return RegressionResult(
            name=testbench.name,
            status="FAIL",
            compile_returncode=compile_result.returncode,
            sim_returncode=None,
            elapsed_seconds=time.monotonic() - start,
            artifact_dir=artifact_dir,
            compile_log=compile_log,
            simulation_log=simulation_log,
            command=compile_command,
            reason="Compilation failed",
        )

    sim_command = ["vvp", str(executable), *config.simulation.extra_vvp_args]
    sim_result = _run_command(
        sim_command,
        cwd=artifact_dir,
        timeout=config.simulation.timeout_seconds,
    )
    simulation_log.write_text(_format_command_log(sim_command, sim_result), encoding="utf-8")

    sim_text = f"{sim_result.stdout}\n{sim_result.stderr}".upper()
    failed_by_token = any(token in sim_text for token in FAIL_TOKENS)
    passed = sim_result.returncode == 0 and not failed_by_token
    reason = "" if passed else _failure_reason(sim_result.returncode, failed_by_token)

    return RegressionResult(
        name=testbench.name,
        status="PASS" if passed else "FAIL",
        compile_returncode=compile_result.returncode,
        sim_returncode=sim_result.returncode,
        elapsed_seconds=time.monotonic() - start,
        artifact_dir=artifact_dir,
        compile_log=compile_log,
        simulation_log=simulation_log,
        command=sim_command,
        reason=reason,
        vcd_files=sorted(artifact_dir.glob("*.vcd")),
    )


def _run_command(command: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            command,
            cwd=cwd,
            text=True,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        return subprocess.CompletedProcess(
            command,
            returncode=124,
            stdout=error.stdout or "",
            stderr=(error.stderr or "") + f"\nTimed out after {timeout} seconds.",
        )


def _format_command_log(command: list[str], result: subprocess.CompletedProcess[str]) -> str:
    return "\n".join(
        [
            "$ " + " ".join(command),
            f"returncode: {result.returncode}",
            "",
            "[stdout]",
            result.stdout.strip(),
            "",
            "[stderr]",
            result.stderr.strip(),
            "",
        ]
    )


def _failure_reason(returncode: int, failed_by_token: bool) -> str:
    if returncode != 0:
        return f"Simulation exited with code {returncode}"
    if failed_by_token:
        return "Simulation log contains a failure token"
    return "Simulation failed"

