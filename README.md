# RHX Closed-Loop Stimulation Controller

Python and C++ software for an Intan RHX/RHS closed-loop stimulation workflow. The main Python path connects to RHX Command TCP and Data TCP, computes online PSD features, tracks per-channel baselines, and schedules stimulation protocols from threshold decisions. The C++ path preserves an earlier dry-run core for protocol generation, requirement checks, and browser-demo evidence.

The current repository is software-ready for simulation and bench preparation. Real stimulation remains hardware-gated: electrode mapping, stimulation limits, load/tissue validation, and emergency-stop behavior must be approved before live output is enabled.

## What It Does

- Reads RHX Data TCP waveform blocks and converts samples to voltage.
- Computes 20-40 Hz band power and baseline ratios per channel.
- Runs threshold logic and a closed-loop state machine.
- Configures RHX stimulation settings through Command TCP.
- Supports a no-hardware simulation mode for development and testing.
- Includes a browser demo and software-only acceptance report for project review.

## Repository Layout

```text
src/rhx_closed_loop/    Python closed-loop package
include/brainstim/      C++ dry-run core headers
src/*.cpp               C++ dry-run core and demo sources
python/                 Software acceptance and demo helpers
config/                 Example runtime and acceptance configs
tests/                  pytest and Node smoke tests
docs/                   Design notes, audits, and project records
demo/                   Browser demo and PDF handout
scripts/                Local helper scripts
```

## Quick Start

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"

python main.py --simulate
```

Live mode requires Intan RHX running with Command TCP and Data TCP enabled:

```bash
python main.py --live --config config/default_config.yaml
```

When running RHX on Windows from WSL, set the Windows Python executable and working directory explicitly:

```bash
WIN_PYTHON='C:\Path\To\Python312\python.exe' \
WIN_WORKDIR='C:\Path\To\brain_scripts' \
./scripts/win_python.sh main.py --live
```

## Verification

Run the current software checks from the repository root:

```bash
python -m pytest
cmake -S . -B build -DBUILD_TESTING=ON
cmake --build build
ctest --test-dir build --output-on-failure
python python/run_software_acceptance.py --config config/software_demo_config.json --report build/software_acceptance_report.json
node tests/full_demo_smoke.js
```

The software-only acceptance report writes to `build/software_acceptance_report.json`, which is intentionally ignored by git.

## Hardware Boundary

This code must not be treated as a cleared medical or experimental stimulation system. Before any live stimulation, confirm:

- electrode-to-RHX channel mapping;
- lab-approved protocol amplitudes, pulse widths, frequencies, charge recovery, and refractory limits;
- bench behavior with the intended load or tissue model;
- stop, disconnect, and emergency-stop behavior;
- whether the active experiment protocol permits closed-loop stimulation.

## License

No open-source license has been selected yet. Until a license file is added, all rights are reserved by the repository owner.
