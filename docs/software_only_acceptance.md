# Software-only Acceptance Checklist

This checklist records what can be completed and verified before hardware is available.

See `docs/software_completion_audit.md` for the requirement-by-requirement completion audit.

## Coverage

| Requirement area | Software status | Verification |
|------------------|-----------------|--------------|
| 32-channel 4x8 model | Implemented as logical grid `E00..E31` with draft RHS stream/channel mapping | `ctest --test-dir build --output-on-failure` |
| Stimulation protocol schema | Implemented with validation and compiler layers | `brainstim_core_tests` |
| RHX command generation | Implemented as dry-run TCP command strings | `brainstim_core_tests`, `./build/brainstim_demo` |
| Simulated acquisition/preprocessing | Implemented for 32 simulated channels: downsample, filter, notch, PSD, baseline | `brainstim_core_tests` |
| Core/Sub-core detection | Implemented for 2x2 Core and nearest surrounding Sub-core | `brainstim_core_tests` |
| Closed-loop timing | Implemented for 10 min quiet, 15 min ON, 10 min OFF, safety stop | `brainstim_core_tests`, `python3 tests/test_python_facade.py` |
| Python control layer | Implemented as no-hardware facade matching the reference flow: connect, configure, start, read, calculate, update, trigger/start/stop | `python3 python/run_closed_loop_demo.py` |
| File-based dry-run config | Implemented for zero-amplitude protocol A/B dry-run settings, timing, thresholds, and scenario steps | `python3 python/run_closed_loop_demo.py --config config/software_demo_config.json` |
| Software acceptance report | Implemented as JSON report export with config validation, feature calculation, scenario decisions, event log, and coverage flags | `python3 python/run_software_acceptance.py --config config/software_demo_config.json --report build/software_acceptance_report.json` |
| pybind11 integration | Optional dry-run binding source exists; rebuild requires pybind11 | `PYTHONPATH=build_pybind python3 tests/test_pybind_facade.py` for the existing built module |
| Browser visualization | Implemented as Full Demo page with smoke test | `node tests/full_demo_smoke.js` |

## Hardware-gated Items

These cannot be honestly completed without device access or lab-approved parameters:

- confirmed 4x8 array to RHS physical channel wiring
- safe protocol A/B amplitudes, pulse widths, frequencies, charge recovery, and refractory limits
- live Intan acquisition buffer and real RHX stream naming
- bench validation of DSP settings against recorded signals
- real upload/trigger/stop through RHS/RHX hardware

## Current Software Verification Command

Run from the repository root:

```bash
cmake --build build
ctest --test-dir build --output-on-failure
python3 python/run_closed_loop_demo.py --config config/software_demo_config.json
python3 python/run_software_acceptance.py --config config/software_demo_config.json --report build/software_acceptance_report.json
node tests/full_demo_smoke.js
```

Last reviewed: 2026-05-16. Browser screenshot verification is still manual because this environment does not have Chrome, Chromium, or Playwright.
