# Artifact Index

## rhx_closed_loop

- Status: Current Tier 0 artifact — Python closed-loop control system.
- Canonical files: `src/rhx_closed_loop/*.py`, `main.py`, `config/default_config.yaml`.
- Related files: `tests/test_*.py`, `requirements.txt`, `pyproject.toml`.
- Inputs: docs/taskflow.md, Intan RHX 3.5 source code (command parser, stim parameters).
- Verification:
  - `python3 -m pytest tests/ -v` (59 passed)
  - `python main.py --simulate` (full closed-loop pipeline)
  - Live RHX TCP test: `cmd.exe ... test_live_loop.py` (Command + Data + Trigger)
  - Multi-channel Data TCP: 4ch frame=12B, block=1540B verified
  - Protocol A/B timing: burst 200ms, 2Hz 500ms, ±1ms precision
- Notes: 128-channel ready; 1/4ch verified in live mode; 32/128ch needs hardware. pyproject.toml enables `pip install -e .`.

## wsl_rhx_bridge

- Status: Bridge between WSL2 (Claude Code) and Windows (Intan RHX).
- Canonical files: `scripts/win_python.sh`.
- Related files: `C:\Users\JasonGao\brain_scripts\test_*.py`.
- Verification: Command TCP, Data TCP capture, channel config, F1 trigger — all passed via Windows Python.
- Notes: Python 3.12.10 at `C:\Users\JasonGao\AppData\Local\Programs\Python\Python312\`.

## config_system

- Status: Complete YAML config + loader with field validation.
- Canonical files: `config/default_config.yaml`, `src/rhx_closed_loop/config_loader.py`.
- Verification: 5 tests in `tests/test_config_loader.py`.

## signal_processing

- Status: Full DSP pipeline: ring buffer → preprocessing → PSD → baseline → threshold → state machine.
- Canonical files: `src/rhx_closed_loop/{ring_buffer,preprocessing,psd_analyzer,baseline_manager,threshold_detector,state_machine}.py`.
- Verification: 25 tests in `tests/test_ring_buffer.py`, `tests/test_signal_control.py`.

## communication_layer

- Status: Complete TCP client + data stream parser.
- Canonical files: `src/rhx_closed_loop/rhx_tcp_client.py`, `src/rhx_closed_loop/rhx_data_stream.py`.
- Parameter names verified from RHX 3.5 source: `Engine/Processing/stimparameters.cpp`.
- Data format verified via live capture.

## stimulation_layer

- Status: Protocol A (LTP theta burst) + Protocol B (LTD 1Hz) + controller.
- Canonical files: `src/rhx_closed_loop/stimulation_protocols.py`, `src/rhx_closed_loop/stimulation_controller.py`.
- Verification: 9 tests in `tests/test_stimulation.py`.

## source_core (legacy)

- Status: Retained for reference. C++ BrainStim core.
- Canonical files: `include/brainstim/`, `src/`, `CMakeLists.txt`.
- Notes: Superseded by Python `rhx_closed_loop` for current development.

## full_demo (legacy)

- Status: Retained for reference. HTML/JS demo.
- Canonical files: `demo/Full Demo.*`, `demo/Full Demo 使用说明.pdf`.

## project_memory

- Canonical files: `README.md`, `task_plan.md`, `worklog.md`, `artifact_index.md`.
- Legacy: `progress.md`, `findings.md`, `MANIFEST.md`.
