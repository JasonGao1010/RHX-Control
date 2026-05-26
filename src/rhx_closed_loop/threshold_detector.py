"""Threshold detection for closed-loop stimulation control.

Start: any (or all) channels PSD_ratio < start_ratio for >= start_duration seconds
Stop:  any (or all) channels PSD_ratio > stop_ratio → immediate stop

Based on taskflow.md section 7.
"""

import time
import numpy as np


class ThresholdDetector:
    """Monitors PSD ratios and decides start/stop stimulation."""

    def __init__(self, start_ratio, stop_ratio, start_duration, start_rule="any", stop_rule="any"):
        """
        Args:
            start_ratio: PSD ratio below which stimulation should start
            stop_ratio: PSD ratio above which stimulation should stop (highest priority)
            start_duration: seconds ratio must stay below threshold to trigger start
            start_rule: "any" or "all" channels must satisfy condition
            stop_rule: "any" or "all" channels must satisfy condition
        """
        self.start_ratio = start_ratio
        self.stop_ratio = stop_ratio
        self.start_duration = start_duration
        self.start_rule = start_rule
        self.stop_rule = stop_rule

        self._below_since = None  # timestamp when first went below start_ratio
        self._active_channel_indices = None

    def update(self, psd_ratios, active_indices=None):
        """Check ratios against thresholds.

        Args:
            psd_ratios: (n_channels,) array of PSD ratios
            active_indices: optional list of channel indices to consider

        Returns:
            dict with keys:
                "action": "start" | "stop" | "none"
                "trigger_channels": list of channel indices that triggered the action
        """
        ratios = psd_ratios
        if active_indices is not None:
            ratios = ratios[active_indices]

        # ---- Stop check (highest priority) ----
        if self.stop_rule == "any":
            stop_triggered = np.any(ratios > self.stop_ratio)
        else:
            stop_triggered = np.all(ratios > self.stop_ratio)

        if stop_triggered:
            trigger_idx = np.where(ratios > self.stop_ratio)[0]
            self._below_since = None
            return {"action": "stop", "trigger_channels": trigger_idx.tolist()}

        # ---- Start check ----
        if self.start_rule == "any":
            below = np.any(ratios < self.start_ratio)
        else:
            below = np.all(ratios < self.start_ratio)

        now = time.time()
        if below:
            if self._below_since is None:
                self._below_since = now
            elif now - self._below_since >= self.start_duration:
                trigger_idx = np.where(ratios < self.start_ratio)[0]
                self._below_since = None  # reset
                return {"action": "start", "trigger_channels": trigger_idx.tolist()}
        else:
            self._below_since = None

        return {"action": "none", "trigger_channels": []}

    def reset(self):
        self._below_since = None
