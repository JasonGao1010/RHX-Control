"""Tests for config_loader.py"""
import pytest
import tempfile
import os
import yaml

import sys
sys.path.insert(0, "src")
from rhx_closed_loop import config_loader
from rhx_closed_loop.config_loader import load_config, get_config, _REQUIRED_SECTIONS


def _write_config(path, overrides=None):
    base = {
        "device": {"name": "RHS128", "channels_per_port": 32, "ports": ["A", "B", "C", "D"], "adc_range": 65536, "voltage_scaling": 0.195},
        "tcp": {"host": "127.0.0.1", "command_port": 5000, "waveform_data_port": 5001, "spike_data_port": 5002, "timeout": 5.0},
        "acquisition": {"sample_rate": 30000, "frames_per_block": 128, "downsampled_rate": 2000},
        "preprocessing": {"bandpass_low": 0.1, "bandpass_high": 200, "notch_freqs": [50, 150, 200]},
        "psd": {"freq_range": [20, 40], "window_size": 2000, "overlap": 0.5, "nperseg": None},
        "baseline": {"mode": "median", "collection_period": 30, "update_enabled": False},
        "thresholds": {"start_ratio": 1.5, "stop_ratio": 3.0, "start_duration": 5.0, "start_rule": "any", "stop_rule": "any"},
        "stimulation": {"trigger_source": "KeyPressF1", "shape": "Biphasic", "polarity": "NegativeFirst", "first_phase_amplitude_uA": 0.0, "second_phase_amplitude_uA": 0.0, "first_phase_duration_us": 200, "second_phase_duration_us": 200, "interphase_delay_us": 100, "pulse_or_train": "SinglePulse", "number_of_pulses": 1, "protocol_A": {"cycles": 3, "cycle_duration_s": 300, "bursts_per_cycle": 5, "burst_interval_ms": 200}, "protocol_B": {"duration_s": 900, "frequency_hz": 1.0}},
        "logging": {"level": "INFO", "log_dirs": {"runtime": "/tmp/logs/runtime", "events": "/tmp/logs/events", "psd": "/tmp/logs/psd", "errors": "/tmp/logs/errors"}},
    }
    if overrides:
        _deep_update(base, overrides)
    with open(path, "w") as f:
        yaml.dump(base, f)


def _deep_update(d, u):
    for k, v in u.items():
        if isinstance(v, dict) and isinstance(d.get(k), dict):
            _deep_update(d[k], v)
        else:
            d[k] = v


class TestConfigLoader:
    def test_loads_valid_config(self):
        with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False, mode="w") as f:
            _write_config(f.name)
            fname = f.name
        try:
            cfg = load_config(fname)
            assert cfg["tcp"]["host"] == "127.0.0.1"
            assert cfg["device"]["ports"] == ["A", "B", "C", "D"]
            assert cfg["thresholds"]["start_ratio"] == 1.5
        finally:
            os.unlink(fname)

    def test_missing_section_raises(self):
        for section in _REQUIRED_SECTIONS[:3]:
            with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False, mode="w") as f:
                cfg = {}
                _write_config(f.name)
                # Remove a section by writing incomplete config
                incomplete = {k: v for k, v in yaml.safe_load(open(f.name).read()).items() if k != section}
                with open(f.name, "w") as fw:
                    yaml.dump(incomplete, fw)
                fname = f.name
            try:
                with pytest.raises(ValueError, match="Missing config sections"):
                    load_config(fname)
            finally:
                os.unlink(fname)

    def test_get_config_before_load_raises(self):
        # Reset module-level global state
        config_loader._config = None
        with pytest.raises(RuntimeError, match="Config not loaded"):
            get_config()

    def test_invalid_ports_count_raises(self):
        with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False, mode="w") as f:
            _write_config(f.name, {"device": {"ports": ["A", "B"]}})
            fname = f.name
        try:
            with pytest.raises(ValueError, match="4 ports"):
                load_config(fname)
        finally:
            os.unlink(fname)

    def test_missing_tcp_fields_raises(self):
        with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False, mode="w") as f:
            _write_config(f.name)
            # Load the config, remove command_port, write back
            cfg = yaml.safe_load(open(f.name).read())
            del cfg["tcp"]["command_port"]  # _deep_update merges, so we modify directly
            with open(f.name, "w") as fw:
                yaml.dump(cfg, fw)
            fname = f.name
        try:
            with pytest.raises(ValueError, match="Missing tcp fields"):
                load_config(fname)
        finally:
            os.unlink(fname)
