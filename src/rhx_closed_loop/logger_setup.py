"""Four-channel logging system: runtime, event, PSD (CSV), error.

Based on taskflow.md section 4.

PSD log CSV format: timestamp, channel, psd_value, baseline_value, psd_ratio
"""

import logging
import csv
import os
from datetime import datetime
from pathlib import Path
from logging.handlers import RotatingFileHandler


class PSDBuffer:
    """In-memory buffer for PSD values, flushed to CSV periodically."""

    def __init__(self, filepath, flush_interval=50):
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self.buffer = []
        self.flush_interval = flush_interval
        self._count = 0

    def append(self, timestamp, channel, psd_value, baseline_value, psd_ratio):
        self.buffer.append((timestamp, channel, psd_value, baseline_value, psd_ratio))
        self._count += 1
        if self._count >= self.flush_interval:
            self.flush()

    def flush(self):
        if not self.buffer:
            return
        write_header = not self.filepath.exists()
        with open(self.filepath, "a", newline="") as f:
            writer = csv.writer(f)
            if write_header:
                writer.writerow(["timestamp", "channel", "psd_value", "baseline_value", "psd_ratio"])
            writer.writerows(self.buffer)
        self.buffer.clear()
        self._count = 0


class EventLogger:
    """Logs state-machine transitions and stimulation events."""

    def __init__(self, log_dir):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self._logger = logging.getLogger("rhx_events")
        self._logger.setLevel(logging.INFO)
        self._logger.propagate = False
        fh = RotatingFileHandler(
            self.log_dir / "events.log", maxBytes=10 * 1024 * 1024, backupCount=5
        )
        fh.setFormatter(logging.Formatter("%(asctime)s | %(message)s"))
        self._logger.addHandler(fh)

    def log(self, message):
        self._logger.info(message)


class LoggerSetup:
    """Creates and manages all four log channels.

    Usage:
        loggers = LoggerSetup(config["logging"])
        loggers.runtime.info("Starting...")
        loggers.events.log("MONITORING -> STIM_ON")
        loggers.psd.append("2026-05-26T14:00:00", "A1", 1.2, 1.0, 0.833)
        loggers.error.error("Something went wrong")
    """

    def __init__(self, logging_config):
        dirs = logging_config["log_dirs"]
        level = getattr(logging, logging_config.get("level", "INFO"))

        # Runtime log
        self.runtime = logging.getLogger("rhx_runtime")
        self.runtime.setLevel(level)
        Path(dirs["runtime"]).mkdir(parents=True, exist_ok=True)
        fh = RotatingFileHandler(
            os.path.join(dirs["runtime"], "runtime.log"),
            maxBytes=10 * 1024 * 1024, backupCount=5
        )
        fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
        self.runtime.addHandler(fh)

        # Error log
        self.error = logging.getLogger("rhx_errors")
        self.error.setLevel(logging.WARNING)
        Path(dirs["errors"]).mkdir(parents=True, exist_ok=True)
        efh = RotatingFileHandler(
            os.path.join(dirs["errors"], "errors.log"),
            maxBytes=10 * 1024 * 1024, backupCount=5
        )
        efh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
        self.error.addHandler(efh)

        # Event log
        self.events = EventLogger(dirs["events"])

        # PSD buffer (CSV)
        self.psd = PSDBuffer(os.path.join(dirs["psd"], "psd.csv"))
