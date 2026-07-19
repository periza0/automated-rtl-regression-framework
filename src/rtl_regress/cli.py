from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path
import shutil
import sys

from .config import load_config
from .discovery import discover_rtl_sources, discover_testbenches
from .report import print_summary, write_reports
from .runner import run_regression


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    config = load_config(args.config)

    if args.command == "list":
        return _list_tests(config, args.pattern)
    if args.command == "clean":
        output_dir = config.resolve(config.paths.output)
        shutil.rmtree(output_dir, ignore_errors=True)
        print(f"Removed {output_dir}")
        return 0
    if args.command == "run":
        return _run(args, config)

    parser.print_help()
    return 2


def _build_parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="rtl-regress",
        description="Discover, compile, and run Verilog testbenches with Icarus Verilog.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("rtl_regress.toml"),
        help="Path to regression TOML config.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run the regression suite.")
    run_parser.add_argument("--jobs", type=int, default=1, help="Number of tests to run in parallel.")
    run_parser.add_argument("--pattern", help="Override testbench discovery pattern.")
    run_parser.add_argument("--out-dir", type=Path, help="Override report/artifact output directory.")
    run_parser.add_argument(
        "--keep-going",
        action="store_true",
        default=True,
        help="Continue running after failures.",
    )

    list_parser = subparsers.add_parser("list", help="List discovered sources and testbenches.")
    list_parser.add_argument("--pattern", help="Override testbench discovery pattern.")

    subparsers.add_parser("clean", help="Remove generated regression artifacts.")
    return parser


def _list_tests(config, pattern: str | None) -> int:
    rtl_sources = discover_rtl_sources(config)
    testbenches = discover_testbenches(config, pattern_override=pattern)

    print("RTL sources:")
    for source in rtl_sources:
        print(f"  {source.relative_to(config.root)}")
    if not rtl_sources:
        print("  none")

    print("\nTestbenches:")
    for testbench in testbenches:
        print(f"  {testbench.name}: {testbench.path.relative_to(config.root)}")
    if not testbenches:
        print("  none")
    return 0


def _run(args, config) -> int:
    if args.out_dir:
        object.__setattr__(config.paths, "output", args.out_dir)

    results = run_regression(
        config,
        jobs=args.jobs,
        pattern_override=args.pattern,
        keep_going=args.keep_going,
    )
    output_dir = config.resolve(config.paths.output)
    write_reports(results, output_dir)
    print_summary(results)
    return 0 if results and all(result.passed for result in results) else 1


if __name__ == "__main__":
    sys.exit(main())

