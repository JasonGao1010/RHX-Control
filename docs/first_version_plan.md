# First Version Plan

## User Clarifications

- Hardware target: RHS stimulation/recording controller with both acquisition and stimulation.
- First control concept: stimulate when a selected signal crosses a threshold, stop stimulation when the signal returns below threshold.
- Requirement document V1 refines the control target into a PSD-based workflow: 20-40 Hz band power, 2x2 Core detection, surrounding Sub-core selection, 10 min quiet-stability gate, and 15 min ON / 10 min OFF stimulation cycling.
- Timing requirement: strict 32-channel synchronization is not required for the first version; 1 to 3 seconds of control latency is acceptable.
- Safety limits: not yet defined by the student or lab supervisor.
- Delivery preference: include as many useful artifacts as practical.
- Acceptance path: simulation or demo mode first, hardware validation later.

## Recommended First Version

Build a simulation-first C++ core with a command-line demo. The core should be independent from RHX and Intan hardware at first, then connect through one of two backends:

- Remote TCP backend: drive a running RHX instance through its command interface.
- Native RHX backend: link or fork RHX source and call `AbstractRHXController`/`ControllerInterface` APIs.

The Remote TCP route is attractive for the first hardware-facing iteration because official RHX material describes a TCP command interface, and the source tree includes `CommandParser` plus `TCPCommunicator`.

## Why Remote TCP Is Worth Keeping

Official RHX material says RHX can be controlled remotely with TCP commands, and the source implements:

- `TCPCommandSocket` default host `127.0.0.1`, port `5000`
- `CommandParser::setCommandSlot()` for state and channel parameter updates
- `CommandParser::executeCommandSlot()` for actions such as `UploadStimParameters`
- `CommandParser::executeCommandWithParameterSlot()` for actions such as `ManualStimTriggerPulse`
- stimulation settings load/save commands

This suggests a first integration can generate RHX-compatible settings and TCP commands while leaving RHX itself running as the hardware owner.

## Current Remote TCP Scaffold

The C++ core now includes `RhxTcpCommandBuilder`, which converts a compiled stimulation plan into RHX command strings such as:

- `set A-016.Shape Biphasic;`
- `set A-016.Source KeyPressF1;`
- `execute uploadstimparameters A-016;`
- `execute manualstimtriggeron F1;`

The default TCP channel naming follows the RHS2116 paired-MISO pattern found in the RHX source: stream 0 maps to `A-000..A-015`, stream 1 maps to `A-016..A-031`, stream 2 maps to `B-000..B-015`, and so on. A separate `onePortPerStream()` mapping is available for setups where each stream appears as its own RHX port.

Current limitation: the first command builder uses one configured manual trigger key by default. Full independent software threshold control of 32 electrodes may require trigger grouping over `F1..F8`, a settings-file route, or native RHX integration.

## Current Requirement V1 Scaffold

The offline C++ core now covers the first testable slice of `docs/项目需求说明 V1.docx`:

- `bandPowerDft` computes band power for a configured frequency range, currently used to validate the 20-40 Hz PSD path without external DSP dependencies.
- `RequirementV1StreamProcessor` connects simulated 32-channel LFP blocks to the PSD path: 30000 Hz input, 2000 Hz downsampling, lightweight 0.1-200 Hz band-pass, 50/150/200 Hz notch filters, sliding-window 20-40 Hz band power, and per-channel baseline calibration.
- `SpatialHotspotAnalyzer` selects the strongest 2x2 region when at least 3 of its 4 electrodes exceed `baseline x3`, and marks the nearest valid surrounding electrodes as Sub-core targets.
- `ClosedLoopController` tracks the selected region, waits for Core and Sub-core to remain below `baseline x2` for 10 minutes, emits protocol `A` targets for Core and protocol `B` targets for Sub-core, cycles 15 minutes ON / 10 minutes OFF, and emits a stop-all decision if any Core electrode exceeds `baseline x3`.
- `python/brainstim_api.py` provides a no-hardware Python controller facade with `connect`, `configure_stim`, `start`, `read_data`, `calculate`, `detect_region`, `update`, `send_trigger`, `start_stim`, `stop_stim`, and `status`.
- `config/software_demo_config.json` externalizes dry-run protocol A/B placeholders, closed-loop timing, threshold ratios, and scenario steps for the Python facade.
- `python/run_software_acceptance.py` exports a dry-run JSON acceptance report with config validation, scenario decisions, Core/Sub-core results, start/stop decisions, and event logs.
- `bindings/intan_api_pybind.cpp` prepares an optional pybind11 module source for the same dry-run control shape. It is not built unless `BRAINSTIM_BUILD_PYTHON_BINDINGS=ON` and pybind11 is installed; when enabled, `tests/test_pybind_facade.py` verifies the flowchart calls.

This is still an offline algorithm scaffold. It does not yet read live Intan LFP data, validate the DSP chain against bench recordings, map protocol labels `A` and `B` to lab-approved stimulation parameters, or execute real stimulation through RHX.

## First Version Deliverables

- C++ source code with CMake.
- Offline unit tests.
- Command-line simulation demo.
- 4x8 electrode mapping table.
- Stimulation protocol schema.
- Validation report for each config.
- Mock experiment log from threshold-triggered stimulation.
- Offline Core/Sub-core detection and PSD closed-loop state-machine tests.
- Offline 32-channel preprocessing tests for V1 downsampling, filtering, sliding-window PSD, and baseline calibration.
- Python software facade and demo script for the no-hardware closed-loop workflow.
- File-based dry-run configuration for protocol placeholders and scenario selection.
- Software-only acceptance report export with closed-loop event log.
- Optional pybind11 binding source, disabled by default.
- Integration notes for RHX Remote TCP.
- Offline RHX Remote TCP command generation tests.
- Later: Qt UI, live RHX backend, and hardware test report.

## Minimum Safety Gate

Live hardware mode must remain blocked until these values are supplied and documented:

- maximum current
- maximum phase duration
- maximum frequency
- maximum charge per phase
- allowed electrode/load condition
- emergency stop behavior
- supervisor approval

Simulation mode may use RHX API bounds for software testing, but that does not establish biological or hardware safety.
