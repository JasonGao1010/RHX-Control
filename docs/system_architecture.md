# C++ prototype architecture

This design note covers the 32-channel C++ prototype. See the [Python signal path](../theory.md) for the 128-channel implementation.

## Objective

Build a C++ stimulation control system for a 32-channel 4x8 Intan RHS/RHX compatible electrode array. Each electrode can hold its own threshold-gated stimulation protocol, trigger rule, and safety state.

## Core Components

### Electrode Grid

Responsibilities:

- represent 32 logical electrodes as rows 0..3 and columns 0..7
- hold a stable electrode id such as `E00` through `E31`
- map each electrode to an Intan RHS `(stream, channel)` pair
- support later replacement with measured or lab-specific wiring maps

Default draft mapping:

| Electrode range | Intan stream | Intan channel |
|-----------------|--------------|---------------|
| E00..E15 | 0 | 0..15 |
| E16..E31 | 1 | 0..15 |

### Stim Protocol

A protocol should describe the intended waveform without depending on Qt or Intan state classes.

Suggested fields:

- `enabled`
- `shape`
- `polarity`
- `first_phase_duration_us`
- `second_phase_duration_us`
- `interphase_delay_us`
- `first_phase_amplitude_ua`
- `second_phase_amplitude_ua`
- `pulse_or_train`
- `number_of_pulses`
- `pulse_train_period_us`
- `refractory_period_us`
- `trigger_source`
- `trigger_mode`
- `amp_settle`
- `charge_recovery`
- `threshold_source`
- `threshold_value`
- `threshold_hysteresis`

### Protocol Validator

Responsibilities:

- reject impossible RHX configurations before hardware upload
- enforce lab-supplied current, charge, and frequency limits
- ensure pulse train period is long enough for all phases
- ensure charge recovery and amplifier settle timing does not overlap invalidly
- ensure every enabled electrode has a physical mapping

Initial validator should mirror RHX constraints from `StimParameters::validate()` and then add project-specific limits.

### Protocol Compiler

Responsibilities:

- convert durations in microseconds to sample ticks
- convert current amplitudes to RHS step magnitudes
- generate sequencer event registers
- produce a backend-neutral compiled plan for each electrode

This layer should be unit-tested without Intan hardware.

### Signal Processing

Responsibilities from requirement V1:

- downsample live 32-channel LFP data to 2000 Hz
- apply 0.1-200 Hz band-pass filtering
- apply 50, 150, and 200 Hz notch filtering
- compute sliding-window PSD and extract the 20-40 Hz band power per channel

Current implementation status:

- `bandPowerDft` provides dependency-free offline band-power calculation for test windows.
- `RequirementV1StreamProcessor` now provides an offline path for simulated 32-channel blocks: integer-ratio downsampling from 30000 Hz to 2000 Hz, lightweight 0.1-200 Hz filtering, 50/150/200 Hz notch filters, sliding-window 20-40 Hz band power, and per-channel baseline calibration.
- Live Intan buffering and bench-validated DSP parameters are still pending.

### Spatial Hotspot Analysis

Responsibilities:

- compare each channel's 20-40 Hz PSD against its baseline
- detect a 2x2 Core candidate when at least 3 of the 4 neighboring electrodes exceed `baseline x3`
- expose Core electrodes and nearest valid Sub-core electrodes for the controller
- provide quiet and stop checks against `baseline x2` and `baseline x3`

Current implementation status:

- `SpatialHotspotAnalyzer` detects the strongest qualifying 2x2 Core region on the 4x8 grid.
- Sub-core currently means the nearest valid edge-neighbor electrodes around the 2x2 Core block; edge Core regions can have fewer than 8 valid Sub-core electrodes.

### Closed-loop Controller

Responsibilities from requirement V1:

- monitor by default with no stimulation
- start stimulation only after Core and Sub-core remain below `baseline x2` for 10 minutes
- map protocol `A` to Core and protocol `B` to Sub-core
- cycle stimulation as 15 minutes ON and 10 minutes OFF
- immediately stop all active targets when any Core electrode exceeds `baseline x3`

Current implementation status:

- `ClosedLoopController` implements this state machine offline and returns start/stop target decisions.
- Mapping protocol labels `A` and `B` into concrete RHX stimulation parameters remains pending.

### Intan RHS Backend

Responsibilities:

- wrap `AbstractRHXController` or a compatible adapter
- program trigger parameters, pulse parameters, event registers, and amplitude command lists
- provide mock and live implementations
- provide stop/reset behavior through sequencer reset and trigger disable

Two backend routes remain viable:

- Remote TCP backend controls a running RHX instance through the official command interface.
- Native RHX backend links or forks RHX source and calls controller APIs directly.

The current C++ scaffold has an offline Remote TCP command builder. It maps compiled plans to RHX `set` and `execute` command strings, including channel stimulation parameters, per-channel upload, and manual function-key triggers. The default TCP channel naming assumes paired RHS2116 streams on each SPI port, so streams 0 and 1 appear as `A-000..A-031`. This must be replaced if bench detection shows a different RHX native channel layout.

### User Interface

Acceptable first implementation:

- command-line tool that loads a protocol config file and prints/validates the compiled plan
- threshold simulation demo using a mock backend
- browser-based static visual demo for the 4x8 grid, threshold traces, trigger events, and RHX TCP dry-run preview
- Python software facade that mirrors the pybind11 flowchart and runs the closed-loop workflow without hardware output

### Python / pybind11 Facade

Responsibilities:

- expose the high-level closed-loop calls expected by the Python layer: connect, configure stimulation, start acquisition, read data, calculate features, evaluate/update, send trigger, start stimulation, and stop stimulation
- run safely without hardware by default
- preserve the same API shape for a later pybind11 module

Current implementation status:

- `python/brainstim_api.py` implements the no-hardware facade and uses the same Core/Sub-core and timing rules as the C++ offline controller. The software flow matches the reference diagram: `connect -> configure_stim -> start -> read_data -> calculate -> update -> start/stop`.
- `python/run_closed_loop_demo.py` demonstrates the flow from simulated data to stimulation decisions.
- `config/software_demo_config.json` controls dry-run protocol A/B placeholders, closed-loop timing, threshold ratios, and scenario steps without code edits.
- `python/run_software_acceptance.py` writes a JSON report for software-only acceptance: config validation, 32-channel sample summaries, region decisions, start/stop decisions, coverage flags, and event logs.
- `bindings/intan_api_pybind.cpp` prepares an optional C++ pybind11 module source, disabled unless explicitly enabled in CMake.

Later implementation:

- Qt grid view with 4x8 electrode cells
- per-electrode protocol editor
- batch protocol assignment
- upload, arm, trigger, stop, and status controls

## Example Protocol Config

```json
{
  "sample_rate_hz": 30000,
  "stim_step_size_ua": 0.1,
  "electrodes": [
    {
      "id": "E00",
      "row": 0,
      "col": 0,
      "stream": 0,
      "channel": 0,
      "protocol": {
        "enabled": true,
        "shape": "Biphasic",
        "polarity": "NegativeFirst",
        "first_phase_duration_us": 200,
        "second_phase_duration_us": 200,
        "first_phase_amplitude_ua": 20,
        "second_phase_amplitude_ua": 20,
        "pulse_or_train": "SinglePulse",
        "trigger_source": "KeyPressF1"
      }
    }
  ]
}
```

## Roadmap

1. Create C++ scaffold with CMake and a small test runner.
2. Implement `ElectrodeGrid`, `StimProtocol`, and `ProtocolValidator`.
3. Implement `ProtocolCompiler` that reproduces RHX event-time calculations.
4. Add `MockIntanBackend` and offline tests for 32 different electrode protocols.
5. Add threshold-gated simulation for acquisition-driven control. Status: implemented for the earlier first pass.
6. Add RHX Remote TCP command generation. Status: first offline command builder implemented.
7. Add requirement V1 PSD/Core/Sub-core closed-loop logic. Status: offline analyzer and state machine implemented.
8. Add live acquisition preprocessing: 2000 Hz downsampling, 0.1-200 Hz band-pass, 50/150/200 Hz notch, sliding-window baseline/PSD. Status: offline simulated-input path implemented; live Intan input pending.
9. Add Python/pybind11 facade. Status: no-hardware Python facade and optional pybind11 source implemented.
10. Add a Remote TCP backend or `IntanRhsBackend` using RHX controller APIs.
11. Add CLI upload/validate commands. Status: software-only acceptance report export implemented; live upload remains hardware-gated.
12. Add Qt UI only after the core logic is stable.
13. Run bench validation with dummy load before any biological preparation.

## Test Plan

- unit tests for 4x8 grid mapping
- unit tests for validation failures and boundary values
- golden tests for compiled sequencer event registers
- golden tests for RHX TCP command strings
- mock upload test for 32 electrodes with mixed protocols
- live hardware smoke test: connect, detect RHS streams, upload disabled protocols, reset sequencers
- bench stimulation test: one low-current channel into safe load, then expand to multiple channels

## Immediate Engineering Choice

Start with a standalone CMake C++ core and a mock backend. Add Qt after the protocol compiler and mapping tests are stable.
