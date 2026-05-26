# Intan RHX API Notes

Source inspected: https://github.com/Intan-Technologies/Intan-RHX

Read-only clone used for source analysis: `/tmp/Intan-RHX`

## Verified Source Facts

- The official RHX README describes RHX as data acquisition software for Intan RHD and RHS systems, including the RHS stim/recording controller.
- The official README states current binaries were built with Qt 6.10.1.
- Runtime files must sit beside the executable, including `kernel.cl` and FPGA bitfiles such as `ConfigRHSController.bit`.
- Windows runtime needs Opal Kelly USB drivers, Microsoft Visual C++ redistributables, and `okFrontPanel.dll`.
- Linux runtime needs the Opal Kelly udev rule and `libokFrontPanel.so` beside the executable.
- The source headers identify RHX version 3.5.0.

## Relevant Source Files

- `Engine/API/Hardware/rhxglobals.h`
- `Engine/API/Hardware/rhxdatablock.cpp`
- `Engine/API/Abstract/abstractrhxcontroller.h`
- `Engine/API/Abstract/abstractrhxcontroller.cpp`
- `Engine/API/Hardware/rhxcontroller.h`
- `Engine/API/Hardware/rhxcontroller.cpp`
- `Engine/Processing/stimparameters.h`
- `Engine/Processing/stimparameters.cpp`
- `Engine/Processing/controllerinterface.cpp`

## Controller and Channel Model

- `ControllerStimRecord` is the RHX controller type for RHS stimulation/recording.
- `AbstractRHXController::maxNumDataStreams(ControllerStimRecord)` returns 8.
- `RHXDataBlock::channelsPerStream(ControllerStimRecord)` returns 16.
- The practical upper bound represented by this API path is 8 streams x 16 channels = 128 RHS stimulation channels.
- A 32-channel 4x8 array can be represented as two enabled RHS streams with 16 channels per stream, pending physical wiring confirmation.
- `streamChannelFromWaveName()` maps RHS native names such as `A-000` through `A-031` to stream/channel pairs.

## Stimulation API Surface

`AbstractRHXController` exposes the key stimulation operations:

- `configureStimTrigger(stream, channel, triggerSource, triggerEnabled, edgeTriggered, triggerOnLow)`
- `configureStimPulses(stream, channel, numPulses, shape, negStimFirst)`
- `programStimReg(stream, channel, reg, value)`
- `setStimCmdMode(enabled)`
- `setManualStimTrigger(trigger, triggerOn)`
- `resetSequencers()`
- `setAnalogInTriggerThreshold(voltageThreshold)`
- `setGlobalSettlePolicy(...)`
- `setAmpSettleMode(useFastSettle)`
- `setChargeRecoveryMode(useSwitch)`
- `uploadCommandList(commandList, auxCommandSlot, bank)`

## Remote TCP Control Surface

The RHX website and user guide describe a complete TCP command interface for remote control. The source tree supports this through:

- `StateTCPCommunicatorItem("TCPCommandSocket", ..., "127.0.0.1", 5000, Disconnected)`
- `TCPCommunicator`, backed by `QTcpServer` and `QTcpSocket`
- `CommandParser::setCommandSlot()` for global and channel state parameters
- `CommandParser::executeCommandSlot()` for actions including `UploadStimParameters`
- `CommandParser::executeCommandWithParameterSlot()` for actions including `ManualStimTriggerOn`, `ManualStimTriggerOff`, `ManualStimTriggerPulse`, and per-channel `UploadStimParameters`
- stimulation settings load/save through `LoadStimulationSettingsFile` and `SaveStimulationSettingsFile`

This makes Remote TCP a plausible first hardware-facing integration path because RHX can continue to own USB/FPGA control while this project owns protocol generation and threshold logic.

The project now has an offline command generator for this surface. It emits semicolon-terminated RHX commands with the parser syntax implemented in `TCPDisplay::parseCommands()`:

- `set <channel>.<parameter> <value>;`
- `execute uploadstimparameters <channel>;`
- `execute manualstimtriggeron F1;`
- `execute manualstimtriggeroff F1;`

The generator uses RHX `StimParameters` item names such as `StimEnabled`, `Shape`, `Polarity`, `Source`, `TriggerEdgeOrLevel`, `PulseOrTrain`, `FirstPhaseAmplitudeMicroAmps`, and `PostStimChargeRecovOffMicroseconds`.

Channel naming remains hardware-dependent. For a single RHS2116 pair on one SPI port, RHX creates names like `A-000..A-031`; for separate physical ports, the second stream may appear as `B-000..B-015`. The software exposes both assumptions as command-builder configs until bench detection supplies the actual mapping.

Important sequencer registers:

- `TriggerParams`
- `StimParams`
- `EventAmpSettleOn`
- `EventAmpSettleOff`
- `EventStartStim`
- `EventStimPhase2`
- `EventStimPhase3`
- `EventEndStim`
- `EventRepeatStim`
- `EventChargeRecovOn`
- `EventChargeRecovOff`
- `EventEnd`

## Protocol Parameters in RHX

Amplifier-channel stimulation supports:

- shape: `Biphasic`, `BiphasicWithInterphaseDelay`, `Triphasic`
- polarity: `NegativeFirst`, `PositiveFirst`
- trigger source: 16 digital inputs, 8 analog inputs, or 8 function-key triggers
- trigger mode: edge or level, high or low
- pulse mode: single pulse or pulse train
- phase durations: 0 to 5000 us
- phase amplitudes: 0 to 2550 uA
- post-trigger delay: 0 to 500000 us
- pulse train period and refractory period: 0 to 1000000 us
- optional amplifier settle and charge recovery timing
- number of pulses: 0 to 256 in the RHX state item, while the controller-level pulse setup requires at least 1

The `startup.ini` template documents RHS sample rates of 20000, 25000, and 30000 Hz and stimulation step sizes from 0.01 uA to 10 uA.

## RHX Upload Flow for an Amplifier Channel

`ControllerInterface::setStimSequenceParameters(Channel*)` provides the clearest implementation path:

1. Validate the channel stimulation parameters.
2. Resolve the channel to `commandStream` and `chipChannel`.
3. Convert microsecond timings to sample ticks using `1e6 / sample_rate`.
4. Configure trigger and pulse shape through `configureStimTrigger()` and `configureStimPulses()`.
5. Compute sequencer event times for the selected shape.
6. Program all event registers with `programStimReg()`.
7. Convert uA amplitudes into RHS DAC magnitude steps using `RHXRegisters::stimStepSizeToDouble()`.
8. Build a per-channel magnitude command list through `createCommandListSetStimMagnitudes()`.
9. Upload command lists, run the controller briefly to write/read registers, then restore RHS register configuration.
10. Re-enable auxiliary commands on all streams.

## Design Implications

- Keep a project-level `StimProtocol` model independent from RHX state classes.
- Compile each logical electrode protocol into RHX sequencer events and magnitude commands.
- Keep physical mapping explicit: `(row, col) -> stream, channel`.
- Add mock backend tests before using live hardware.
- Require an emergency stop path that calls `resetSequencers()` and disables active stimulation triggers.
- Keep Remote TCP and native RHX backends behind the same project interface until the first live integration path is chosen.

## Open Questions

- Is the 32-channel array connected as one physical headstage on one port using two RHS2116 streams, or split across ports?
- What current, pulse-width, frequency, and charge limits are allowed for the intended preparation?
- Should the deliverable be a standalone application, a Qt GUI, a command-line tool, or a fork/extension of RHX?
