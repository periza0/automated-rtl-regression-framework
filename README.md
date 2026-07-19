# Automated RTL Regression Framework

A simple, polished Python framework for running Verilog regression tests with
Icarus Verilog. It discovers testbenches, compiles each test, runs simulations,
captures logs, preserves VCD waveforms for GTKWave, and writes a clear PASS/FAIL
report.

## Features

- One-command regression testing for Verilog projects.
- Automatic testbench discovery using filename patterns.
- Per-test compile logs, simulation logs, executable artifacts, and VCD files.
- Terminal summary plus machine-readable JSON and human-readable Markdown reports.
- Minimal configuration with sensible defaults.
- Example RTL design and testbench included.
- CI-ready Python tests.

## Requirements

- Python 3.9+
- Icarus Verilog (`iverilog` and `vvp`)
- GTKWave is optional for viewing generated `.vcd` waveform files.

Install Icarus Verilog:

```bash
# macOS
brew install icarus-verilog gtkwave

# Ubuntu/Debian
sudo apt-get install iverilog gtkwave
```

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .

rtl-regress run
```

Or use the Makefile:

```bash
make install
make regress
```

Reports and artifacts are written to `build/regression/` by default.

## Project Layout

```text
.
├── rtl_regress.toml          # Regression configuration
├── src/rtl_regress/          # Python CLI and framework code
├── rtl/                      # Example RTL source files
├── tb/                       # Example Verilog testbenches
├── tests/                    # Python unit tests
└── build/regression/         # Generated run artifacts
```

## CLI Usage

```bash
rtl-regress run --config rtl_regress.toml
rtl-regress list
rtl-regress clean
```

Useful options:

```bash
rtl-regress run --jobs 4
rtl-regress run --out-dir build/my-run
rtl-regress run --pattern "*_tb.v"
rtl-regress run --keep-going
```

## Configuration

The default `rtl_regress.toml`:

```toml
[project]
name = "automated-rtl-regression-framework"

[paths]
rtl = ["rtl"]
testbenches = ["tb"]
include = []
output = "build/regression"

[discovery]
patterns = ["*_tb.v", "tb_*.v"]
exclude = []

[simulation]
timescale = "1ns/1ps"
timeout_seconds = 20
extra_iverilog_args = []
extra_vvp_args = []
```

## Writing Testbenches

Each discovered testbench is compiled together with the RTL sources. A test
passes when compilation succeeds, simulation exits with code `0`, and the log
does not contain obvious failure tokens such as `FAIL`, `FATAL`, or `ERROR`.

Recommended testbench ending:

```verilog
if (some_condition) begin
  $display("PASS: test_name");
  $finish;
end else begin
  $display("FAIL: test_name");
  $fatal;
end
```

Generate a waveform like this:

```verilog
initial begin
  $dumpfile("counter_tb.vcd");
  $dumpvars(0, counter_tb);
end
```

The framework runs each simulation inside its own artifact directory, so VCD
files are grouped by test.

## Example

```bash
rtl-regress run
```

Expected summary:

```text
PASS counter_tb

1 passed, 0 failed
```

Open the generated waveform:

```bash
gtkwave build/regression/counter_tb/counter_tb.vcd
```

## Development

```bash
make test
make lint
make clean
```

The Python tests do not require Icarus Verilog; they verify discovery,
configuration, and report generation with temporary files.

