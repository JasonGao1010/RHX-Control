# RHX Closed-Loop Stimulation Controller

Software for an Intan RHX/RHS closed-loop stimulation workflow. The Python path handles RHX TCP communication, online signal processing, baseline tracking, threshold detection, and stimulation scheduling. The C++ path keeps a dry-run core for protocol validation and command generation.

This repository is suitable for simulation, software testing, and bench preparation. It is not a cleared live-stimulation system. Real output should stay disabled until the electrode map, stimulation limits, load or tissue model, and stop behavior have been reviewed in the lab.

## Features

- RHX Command TCP client for run control, stimulation upload, and manual trigger commands.
- RHX Data TCP parser for streamed waveform blocks.
- 128-channel Python signal path with band power, baseline ratio, and threshold logic.
- Offline C++ protocol model and RHX command generator.
- Simulation mode for development without Intan hardware.
- Automated checks through pytest, CTest, and a browser-demo smoke test.

## Layout

```text
src/rhx_closed_loop/    Python closed-loop package
include/brainstim/      C++ dry-run core headers
src/*.cpp               C++ dry-run core and CLI demo
python/                 Software acceptance helpers
config/                 Example runtime configs
tests/                  Python and Node smoke tests
docs/                   Public design notes
demo/                   Static browser demo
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

Live mode requires RHX to be running with Command TCP and Data TCP enabled:

```bash
python main.py --live --config config/default_config.yaml
```

For WSL-to-Windows runs, provide the Windows interpreter and project directory explicitly:

```bash
WIN_PYTHON='C:\Path\To\Python312\python.exe' \
WIN_WORKDIR='C:\Path\To\rhx_project' \
./scripts/win_python.sh main.py --live
```

## Verification

```bash
python -m pytest
cmake -S . -B build -DBUILD_TESTING=ON
cmake --build build
ctest --test-dir build --output-on-failure
python python/run_software_acceptance.py --config config/software_demo_config.json --report build/software_acceptance_report.json
node tests/full_demo_smoke.js
```

The acceptance report is written under `build/` and is not tracked by git.

## Demo

Open `demo/full_demo.html` in a browser to inspect the static software-flow demo. It uses simulated data and dry-run RHX commands only.

## Safety Boundary

Before live stimulation, confirm at minimum:

- the physical electrode-to-RHX channel mapping;
- approved amplitude, pulse width, frequency, charge recovery, and refractory limits;
- behavior on a safe load or tissue model;
- disconnect, stop, and emergency-stop behavior;
- whether the active protocol permits closed-loop stimulation.

## License

No open-source license has been selected. Until a license file is added, all rights are reserved by the repository owner.
