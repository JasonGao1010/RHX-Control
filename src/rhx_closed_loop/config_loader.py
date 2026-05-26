"""YAML configuration loader with required-field validation.

Based on taskflow.md section 3.
"""

import os
import yaml
from pathlib import Path

_REQUIRED_SECTIONS = [
    "device", "tcp", "acquisition", "preprocessing",
    "psd", "baseline", "thresholds", "stimulation", "logging"
]

_REQUIRED_TCP_FIELDS = ["host", "command_port", "waveform_data_port"]
_REQUIRED_PSD_FIELDS = ["freq_range", "window_size"]
_REQUIRED_THRESHOLD_FIELDS = ["start_ratio", "stop_ratio", "start_duration"]

_config = None


def load_config(config_path=None):
    """Load YAML config, validate required fields, return dict.

    Args:
        config_path: path to YAML file. If None, uses CONFIG_PATH env var
                     or defaults to config/default_config.yaml.

    Returns:
        dict: configuration dictionary.
    """
    global _config

    if config_path is None:
        config_path = os.environ.get("RHX_CONFIG", "config/default_config.yaml")

    config_path = Path(config_path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path, "r") as f:
        _config = yaml.safe_load(f)

    _validate(_config, config_path)
    return _config


def get_config():
    """Return the currently loaded config dict. Raises if not loaded."""
    if _config is None:
        raise RuntimeError("Config not loaded. Call load_config() first.")
    return _config


def _validate(cfg, path):
    missing_sections = [s for s in _REQUIRED_SECTIONS if s not in cfg]
    if missing_sections:
        raise ValueError(f"Missing config sections: {missing_sections}")

    tcp = cfg["tcp"]
    missing_tcp = [f for f in _REQUIRED_TCP_FIELDS if f not in tcp]
    if missing_tcp:
        raise ValueError(f"Missing tcp fields: {missing_tcp}")

    psd = cfg["psd"]
    missing_psd = [f for f in _REQUIRED_PSD_FIELDS if f not in psd]
    if missing_psd:
        raise ValueError(f"Missing psd fields: {missing_psd}")

    thr = cfg["thresholds"]
    missing_thr = [f for f in _REQUIRED_THRESHOLD_FIELDS if f not in thr]
    if missing_thr:
        raise ValueError(f"Missing thresholds fields: {missing_thr}")

    ports = cfg["device"].get("ports", [])
    if len(ports) != 4:
        raise ValueError("device.ports must contain exactly 4 ports (A, B, C, D)")
