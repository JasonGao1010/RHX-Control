"""Tests for baseline_manager.py, psd_analyzer.py, threshold_detector.py, state_machine.py"""
import pytest
import numpy as np
import time

import sys
sys.path.insert(0, "src")
from rhx_closed_loop.baseline_manager import BaselineManager
from rhx_closed_loop.psd_analyzer import PSDAnalyzer, compute_band_power
from rhx_closed_loop.threshold_detector import ThresholdDetector
from rhx_closed_loop.state_machine import StateMachine, State


class TestBaselineManager:
    def test_collect_and_compute_median(self):
        bl = BaselineManager(4, "median")
        for _ in range(10):
            bl.collect(np.array([10, 20, 30, 40], dtype=float))
        baseline = bl.compute_baseline()
        assert bl.is_ready
        np.testing.assert_array_almost_equal(baseline, [10, 20, 30, 40])

    def test_collect_and_compute_mean(self):
        bl = BaselineManager(4, "mean")
        bl.collect(np.array([1, 2, 3, 4], dtype=float))
        bl.collect(np.array([3, 4, 5, 6], dtype=float))
        baseline = bl.compute_baseline()
        np.testing.assert_array_almost_equal(baseline, [2, 3, 4, 5])

    def test_ratio_calculation(self):
        bl = BaselineManager(3, "median")
        for _ in range(5):
            bl.collect(np.array([100, 100, 100], dtype=float))
        bl.compute_baseline()
        ratios = bl.get_ratio(np.array([150, 50, 100]))
        np.testing.assert_array_almost_equal(ratios, [1.5, 0.5, 1.0])

    def test_not_ready_initially(self):
        bl = BaselineManager(4)
        assert not bl.is_ready

    def test_clear_resets(self):
        bl = BaselineManager(3)
        bl.collect(np.array([1, 2, 3], dtype=float))
        bl.compute_baseline()
        bl.clear()
        assert not bl.is_ready


class TestPSDAnalyzer:
    def test_compute_band_power_shape(self):
        fs = 2000
        t = np.linspace(0, 1, fs)
        # Generate a pure 30Hz sine on channel 0
        data = np.zeros((len(t), 2))
        data[:, 0] = np.sin(2 * np.pi * 30 * t)
        data[:, 1] = np.sin(2 * np.pi * 100 * t)  # out of band
        bp = compute_band_power(data, fs, (20, 40))
        assert len(bp) == 2
        # Channel 0 (30Hz) should have much higher 20-40Hz power
        assert bp[0] > bp[1] * 2

    def test_analyzer_api(self):
        fs = 2000
        t = np.linspace(0, 1, fs)
        data = np.column_stack([np.sin(2 * np.pi * 30 * t), np.random.randn(len(t))])
        ana = PSDAnalyzer(fs, (20, 40), window_size=256)
        bp = ana.analyze(data)
        assert len(bp) == 2


class TestThresholdDetector:
    def test_start_after_duration_any(self):
        td = ThresholdDetector(1.5, 3.0, 0.3, start_rule="any")
        # First call should not trigger (duration not met)
        r = td.update(np.array([1.0, 3.0]))
        assert r["action"] == "none"
        time.sleep(0.4)
        r = td.update(np.array([1.0, 2.0]))
        assert r["action"] == "start"

    def test_start_all_rule(self):
        td = ThresholdDetector(1.5, 3.0, 0.01, start_rule="all")
        # Not all below threshold
        r = td.update(np.array([1.0, 2.0]))
        assert r["action"] == "none"

    def test_stop_immediate_priority(self):
        td = ThresholdDetector(1.5, 3.0, 5.0, start_rule="any", stop_rule="any")
        r = td.update(np.array([5.0, 1.0]))
        assert r["action"] == "stop"

    def test_reset(self):
        td = ThresholdDetector(1.5, 3.0, 0.1)
        # First call: timer starts
        r = td.update(np.array([1.0]))
        assert r["action"] == "none"
        td.reset()
        # After reset: timer starts fresh, need two calls
        r = td.update(np.array([1.0]))
        assert r["action"] == "none"  # timer just started
        time.sleep(0.15)
        r = td.update(np.array([1.0]))
        assert r["action"] == "start"  # duration elapsed after sleep


class TestStateMachine:
    def test_initial_state(self):
        sm = StateMachine()
        assert sm.state == State.INIT

    def test_valid_transitions(self):
        sm = StateMachine()
        sm.to_baseline()
        assert sm.state == State.BASELINE
        sm.to_monitoring()
        assert sm.state == State.MONITORING
        sm.to_stim_on()
        assert sm.state == State.STIM_ON
        sm.to_stopping()
        assert sm.state == State.STOPPING
        sm.to_monitoring()
        assert sm.state == State.MONITORING

    def test_invalid_transition_raises(self):
        sm = StateMachine()
        with pytest.raises(ValueError, match="Invalid transition"):
            sm.to_monitoring()  # Can't go INIT -> MONITORING directly

    def test_error_state(self):
        sm = StateMachine()
        sm.to_baseline()
        sm.to_error()
        assert sm.state == State.ERROR
        sm.reset()
        assert sm.state == State.INIT

    def test_callback_fires(self):
        transitions = []
        sm = StateMachine()
        sm.set_callback(lambda new, old: transitions.append((old.value, new.value)))
        sm.to_baseline()
        sm.to_monitoring()
        assert len(transitions) == 2
        assert transitions[0] == ("INIT", "BASELINE")
        assert transitions[1] == ("BASELINE", "MONITORING")

    def test_history_tracking(self):
        sm = StateMachine()
        sm.to_baseline()
        sm.to_monitoring()
        assert len(sm.history) == 3  # INIT + 2 transitions
