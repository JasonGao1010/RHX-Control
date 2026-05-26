"""Protocol A (LTP-like theta burst) and Protocol B (LTD-like 1 Hz).

Python outer loop controls timing; RHX only receives basic trigger pulses.
All target channels pre-bound to KeyPressF1 — Python sends global trigger only.

Based on taskflow.md section 15.
"""

import time
import threading
from dataclasses import dataclass, field
from typing import Optional, Callable


@dataclass
class StimulationProtocol:
    label: str
    # Pulse waveform
    shape: str = "Biphasic"
    polarity: str = "NegativeFirst"
    first_phase_amplitude_uA: float = 0.0
    second_phase_amplitude_uA: float = 0.0
    first_phase_duration_us: float = 200.0
    second_phase_duration_us: float = 200.0
    interphase_delay_us: float = 100.0
    pulse_or_train: str = "SinglePulse"
    number_of_pulses: int = 1
    trigger_source: str = "KeyPressF1"


@dataclass
class ProtocolA:
    """LTP-like theta burst.

    Schedule:
        cycle_count × cycle_duration_s cycles
        Each cycle: burst_count bursts, burst_interval_ms apart
        Each burst: 1 global F1 trigger pulse
        Wait remaining cycle time after all bursts.
    """
    cycle_count: int = 3
    cycle_duration_s: float = 300.0
    burst_count: int = 5
    burst_interval_ms: float = 200.0


@dataclass
class ProtocolB:
    """LTD-like 1 Hz stimulation.

    Schedule:
        duration_s at frequency_hz.
        Example: 900s at 1Hz = 900 individual F1 trigger pulses.
    """
    duration_s: float = 900.0
    frequency_hz: float = 1.0


def build_rhx_stim_commands(channel_rhx_names, protocol: StimulationProtocol):
    """Build list of RHX TCP commands to configure one channel.

    Returns a list of command strings.
    """
    cmds = []
    for name in channel_rhx_names:
        cmds.extend([
            f"set {name}.StimEnabled true",
            f"set {name}.Source {protocol.trigger_source}",
            f"set {name}.Shape {protocol.shape}",
            f"set {name}.Polarity {protocol.polarity}",
            f"set {name}.FirstPhaseAmplitudeMicroAmps {protocol.first_phase_amplitude_uA}",
            f"set {name}.SecondPhaseAmplitudeMicroAmps {protocol.second_phase_amplitude_uA}",
            f"set {name}.FirstPhaseDurationMicroseconds {protocol.first_phase_duration_us}",
            f"set {name}.SecondPhaseDurationMicroseconds {protocol.second_phase_duration_us}",
            f"set {name}.InterphaseDelayMicroseconds {protocol.interphase_delay_us}",
            f"set {name}.PulseOrTrain {protocol.pulse_or_train}",
            f"set {name}.NumberOfStimPulses {protocol.number_of_pulses}",
            f"execute uploadstimparameters {name}",
        ])
    return cmds


def load_protocol_A(config):
    """Build ProtocolA from config dict."""
    cfg = config["stimulation"]["protocol_A"]
    return ProtocolA(
        cycle_count=cfg.get("cycles", 3),
        cycle_duration_s=cfg.get("cycle_duration_s", 300),
        burst_count=cfg.get("bursts_per_cycle", 5),
        burst_interval_ms=cfg.get("burst_interval_ms", 200),
    )


def load_protocol_B(config):
    """Build ProtocolB from config dict."""
    cfg = config["stimulation"]["protocol_B"]
    return ProtocolB(
        duration_s=cfg.get("duration_s", 900),
        frequency_hz=cfg.get("frequency_hz", 1.0),
    )


def load_stimulation_protocol(config):
    """Build a StimulationProtocol (waveform settings) from config."""
    stim = config["stimulation"]
    return StimulationProtocol(
        label="default",
        shape=stim.get("shape", "Biphasic"),
        polarity=stim.get("polarity", "NegativeFirst"),
        first_phase_amplitude_uA=stim.get("first_phase_amplitude_uA", 0.0),
        second_phase_amplitude_uA=stim.get("second_phase_amplitude_uA", 0.0),
        first_phase_duration_us=stim.get("first_phase_duration_us", 200.0),
        second_phase_duration_us=stim.get("second_phase_duration_us", 200.0),
        interphase_delay_us=stim.get("interphase_delay_us", 100.0),
        pulse_or_train=stim.get("pulse_or_train", "SinglePulse"),
        number_of_pulses=stim.get("number_of_pulses", 1),
        trigger_source=stim.get("trigger_source", "KeyPressF1"),
    )


class ProtocolRunner:
    """Runs stimulation protocols in a background thread.

    Calls `trigger_fn()` for each F1 pulse.
    Calls `state_check_fn()` periodically; if it returns True (stop signal),
    the protocol aborts immediately.
    """

    def __init__(self, trigger_fn: Callable, state_check_fn: Callable = None):
        self._trigger = trigger_fn
        self._check_state = state_check_fn or (lambda: False)
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=2.0)

    def is_running(self):
        return self._thread is not None and self._thread.is_alive()

    def run_protocol_A(self, protocol: ProtocolA):
        """Execute Protocol A (LTP-like theta burst)."""
        self._stop_event.clear()

        for cycle in range(protocol.cycle_count):
            if self._stop_event.is_set() or self._check_state():
                break

            # Burst phase
            for _ in range(protocol.burst_count):
                if self._stop_event.is_set() or self._check_state():
                    break
                self._trigger()
                time.sleep(protocol.burst_interval_ms / 1000.0)

            # Wait remaining cycle time
            elapsed = protocol.burst_count * (protocol.burst_interval_ms / 1000.0)
            remaining = protocol.cycle_duration_s - elapsed
            if remaining > 0:
                self._sleep_interruptible(remaining)

    def run_protocol_B(self, protocol: ProtocolB):
        """Execute Protocol B (LTD-like 1 Hz)."""
        self._stop_event.clear()
        interval = 1.0 / protocol.frequency_hz
        n_pulses = int(protocol.duration_s * protocol.frequency_hz)

        for _ in range(n_pulses):
            if self._stop_event.is_set() or self._check_state():
                break
            self._trigger()
            time.sleep(interval)

    def run_async(self, protocol_type, protocol_config):
        """Start protocol A or B in a background thread."""
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run_safe,
            args=(protocol_type, protocol_config),
            daemon=True
        )
        self._thread.start()

    def _run_safe(self, protocol_type, protocol_config):
        try:
            if protocol_type.upper() == "A":
                self.run_protocol_A(protocol_config)
            elif protocol_type.upper() == "B":
                self.run_protocol_B(protocol_config)
        except Exception:
            pass  # errors logged by caller

    def _sleep_interruptible(self, seconds):
        """Sleep in small increments so stop_event is responsive."""
        end = time.time() + seconds
        while time.time() < end:
            if self._stop_event.is_set():
                break
            time.sleep(0.1)
