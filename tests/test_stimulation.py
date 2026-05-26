"""Tests for stimulation_protocols.py"""
import pytest

import sys
sys.path.insert(0, "src")
from rhx_closed_loop.stimulation_protocols import (
    StimulationProtocol, ProtocolA, ProtocolB,
    build_rhx_stim_commands, load_protocol_A, load_protocol_B,
    load_stimulation_protocol, ProtocolRunner,
)


class TestStimulationProtocol:
    def test_default_values(self):
        sp = StimulationProtocol(label="test")
        assert sp.shape == "Biphasic"
        assert sp.polarity == "NegativeFirst"
        assert sp.pulse_or_train == "SinglePulse"
        assert sp.trigger_source == "KeyPressF1"

    def test_custom_values(self):
        sp = StimulationProtocol(
            label="custom", shape="Monophasic", polarity="PositiveFirst",
            first_phase_amplitude_uA=100.0, first_phase_duration_us=500
        )
        assert sp.shape == "Monophasic"
        assert sp.first_phase_amplitude_uA == 100.0


class TestBuildCommands:
    def test_builds_for_single_channel(self):
        sp = StimulationProtocol(label="test")
        cmds = build_rhx_stim_commands(["A-000"], sp)
        assert any("set A-000.StimEnabled true" in c for c in cmds)
        assert any("set A-000.Source KeyPressF1" in c for c in cmds)
        assert any("set A-000.Shape Biphasic" in c for c in cmds)
        assert any("set A-000.Polarity NegativeFirst" in c for c in cmds)
        assert any("execute uploadstimparameters A-000" in c for c in cmds)

    def test_builds_for_multiple_channels(self):
        sp = StimulationProtocol(label="test")
        cmds = build_rhx_stim_commands(["A-000", "A-001"], sp)
        # Should have upload for both channels
        uploads = [c for c in cmds if "uploadstimparameters" in c]
        assert len(uploads) == 2


class TestProtocolConfig:
    def test_load_protocol_A_defaults(self):
        config = {"stimulation": {"protocol_A": {"cycles": 3, "cycle_duration_s": 300, "bursts_per_cycle": 5, "burst_interval_ms": 200}}}
        pa = load_protocol_A(config)
        assert pa.cycle_count == 3
        assert pa.burst_count == 5

    def test_load_protocol_B_defaults(self):
        config = {"stimulation": {"protocol_B": {"duration_s": 900, "frequency_hz": 1.0}}}
        pb = load_protocol_B(config)
        assert pb.duration_s == 900
        assert pb.frequency_hz == 1.0


class TestProtocolRunner:
    def test_protocol_A_triggers_bursts(self):
        triggers = []
        def trigger_fn():
            triggers.append(1)

        pa = ProtocolA(cycle_count=1, cycle_duration_s=1.0, burst_count=3, burst_interval_ms=10)
        runner = ProtocolRunner(trigger_fn)
        runner.run_protocol_A(pa)
        assert len(triggers) == 3

    def test_protocol_B_triggers_correct_count(self):
        triggers = []
        def trigger_fn():
            triggers.append(1)

        pb = ProtocolB(duration_s=0.1, frequency_hz=10)  # 10 Hz for 0.1s = 1 pulse
        runner = ProtocolRunner(trigger_fn)
        runner.run_protocol_B(pb)
        assert len(triggers) == 1

    def test_protocol_A_respects_stop(self):
        triggers = []
        def trigger_fn():
            triggers.append(1)

        stop_flag = [False]
        def check_stop():
            return stop_flag[0]

        pa = ProtocolA(cycle_count=10, cycle_duration_s=1.0, burst_count=100, burst_interval_ms=10)
        runner = ProtocolRunner(trigger_fn, check_stop)
        # Stop after first burst
        def stop_early():
            import time
            time.sleep(0.05)
            stop_flag[0] = True

        import threading
        t = threading.Thread(target=stop_early, daemon=True)
        t.start()
        runner.run_protocol_A(pa)
        t.join(timeout=1.0)
        assert len(triggers) < 100  # should have stopped early
