# Software Completion Audit

Objective: complete every non-hardware part of `docs/项目需求说明 V1.docx` and the reference pybind11 flowchart, while keeping live stimulation blocked until hardware wiring and lab-approved safety values are supplied.

## Completion Checklist

| Requirement | Status | Evidence |
|-------------|--------|----------|
| Windows/Linux C++ scaffold | Complete | `CMakeLists.txt`, `include/brainstim/`, `src/`, `cmake -S . -B build`, `cmake --build build` |
| 32-channel 4x8 logical electrode model | Complete | `ElectrodeGrid::defaultRhs32`, `tests/test_core.cpp`, `build/software_acceptance_report.json` grid export |
| Intan RHS/RHX compatibility path | Software-only complete | `docs/intan_rhx_api_notes.md`, `include/brainstim/rhx_tcp_commands.h`, `src/rhx_tcp_commands.cpp`, `bindings/intan_api_pybind.cpp` |
| Real-time 32-channel acquisition | Hardware-gated | Live Intan USB/RHX stream is not available; simulated 32-channel input path exists in `RequirementV1StreamProcessor` |
| Downsample to 2000 Hz | Complete for offline/simulated input | `include/brainstim/stream_processor.h`, `src/stream_processor.cpp`, `brainstim_core_tests` |
| 0.1-200 Hz band-pass | Complete for offline/simulated input | `RequirementV1StreamProcessor`, `brainstim_core_tests` |
| 50/150/200 Hz notch | Complete for offline/simulated input | `RequirementV1StreamProcessor`, `brainstim_core_tests` |
| Sliding-window PSD / 20-40 Hz band power | Complete | `bandPowerDft`, `RequirementV1StreamProcessor::computeWindows`, `brainstim_core_tests` |
| Baseline ratio thresholding | Complete | `SpatialHotspotAnalyzer`, `IntanSoftwareController`, `tests/test_core.cpp`, `tests/test_python_facade.py` |
| 2x2 Core detection with 3-4 hot adjacent channels | Complete | `SpatialHotspotAnalyzer`, `brainstim_core_tests`, `python/run_closed_loop_demo.py` |
| Sub-core target selection | Complete for valid neighboring electrodes | `SpatialHotspotAnalyzer`, demo/report shows 8 Sub-core targets for the central scenario |
| Default monitoring state | Complete | `ClosedLoopController`, `IntanSoftwareController`, Python/C++ demo outputs |
| 10 min quiet gate below baseline x2 | Complete | `ClosedLoopController`, `tests/test_core.cpp`, `tests/test_python_facade.py` |
| Protocol A for Core and B for Sub-core | Complete as zero-amplitude dry-run settings | `config/software_demo_config.json`, `python/run_closed_loop_demo.py`, `build/software_acceptance_report.json` |
| 15 min Stim ON / 10 min Stim OFF cycle | Complete | `ClosedLoopController`, C++ and Python tests |
| Immediate stop when Core exceeds baseline x3 | Complete | `ClosedLoopController`, `IntanSoftwareController`, C++ and Python tests |
| Python control layer matching reference flowchart | Complete in no-hardware mode | `connect -> configure_stim -> start -> read_data -> calculate -> update -> start/stop` in `python/brainstim_api.py` and `python/run_closed_loop_demo.py` |
| pybind11 bridge source | Complete for dry-run binding source; rebuild is dependency-gated | Optional `BRAINSTIM_BUILD_PYTHON_BINDINGS=ON`; existing `build_pybind/` module passed direct smoke test on 2026-05-16; rebuilding requires pybind11 |
| GUI / visualization | Complete as Full Demo browser page | `demo/Full Demo.html`, `node tests/full_demo_smoke.js` |
| Parameter/config adjustment | Complete for dry-run software config | `config/software_demo_config.json`, `load_demo_config`, validation in `python/brainstim_api.py` |
| Data/log/report saving | Complete for software-only acceptance | `python/run_software_acceptance.py`, `build/software_acceptance_report.json` includes per-step 32-channel samples, decisions, and events |
| Hardware stimulation execution | Hardware-gated | Blocked until physical wiring, protocol A/B safety values, load/tissue model, and emergency stop behavior are approved |

## Verified Commands

Run from repository root:

```bash
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
python3 python/run_closed_loop_demo.py --config config/software_demo_config.json
python3 python/run_software_acceptance.py --config config/software_demo_config.json --report build/software_acceptance_report.json
node tests/full_demo_smoke.js
PYTHONPATH=build_pybind python3 tests/test_pybind_facade.py
```

Current verification result: all commands above passed on 2026-05-16.

Additional review checks also passed on 2026-05-16:

```bash
cmake -S . -B build_review -DCMAKE_CXX_FLAGS='-Wall -Wextra -Wpedantic -Werror'
cmake --build build_review
ctest --test-dir build_review --output-on-failure
python3 -m compileall -q python tests
node --check "demo/Full Demo.js"
```

Optional pybind11 rebuild command, only when pybind11 is installed:

```bash
cmake -S . -B build_pybind -DBRAINSTIM_BUILD_PYTHON_BINDINGS=ON -Dpybind11_DIR=/path/to/pybind11/share/cmake/pybind11
cmake --build build_pybind
ctest --test-dir build_pybind --output-on-failure
```

## Remaining Hardware Gates

- Exact 4x8 electrode-to-RHS stream/channel wiring.
- Lab-approved protocol A/B amplitude, pulse width, frequency, charge recovery, refractory, and charge-per-phase limits.
- Live Intan acquisition buffering and real RHX stream/channel names.
- Bench validation of DSP settings against recorded signals.
- Real upload, trigger, stop, and emergency-stop behavior through RHS/RHX hardware.
