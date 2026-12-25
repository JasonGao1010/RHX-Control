"""Per-channel baseline computation and PSD ratio calculation.

Based on taskflow.md section 6.
"""

import numpy as np


class BaselineManager:
    """Tracks per-channel baseline PSD values and computes ratios."""

    def __init__(self, n_channels, mode="median"):
        self.n_channels = n_channels
        self.mode = mode  # "median" or "mean"
        self._baseline = np.full(n_channels, np.nan)
        self._collection_buffer = []  # list of (n_channels,) arrays

    def collect(self, psd_values):
        """Accumulate PSD samples for baseline calculation.

        Args:
            psd_values: (n_channels,) array of current PSD values
        """
        self._collection_buffer.append(np.array(psd_values))

    def compute_baseline(self):
        """Compute baseline from collected PSD samples.

        Returns:
            (n_channels,) baseline array
        """
        if not self._collection_buffer:
            return self._baseline

        stacked = np.array(self._collection_buffer)  # (n_collections, n_channels)
        if self.mode == "median":
            self._baseline = np.median(stacked, axis=0)
        else:
            self._baseline = np.mean(stacked, axis=0)

        return self._baseline

    def get_ratio(self, psd_values):
        """Compute PSD ratio relative to baseline.

        Args:
            psd_values: (n_channels,) current PSD values

        Returns:
            (n_channels,) ratio array (current/baseline).
            Returns the input power where the baseline is zero or NaN.
        """
        baseline = self._baseline.copy()
        # Replace NaN or zero baseline with 1 to avoid division issues
        mask = np.isnan(baseline) | (baseline == 0)
        baseline[mask] = 1.0
        return psd_values / baseline

    @property
    def baseline(self):
        return self._baseline

    @property
    def is_ready(self):
        """Baseline is ready when computed and has no NaN values."""
        return not np.any(np.isnan(self._baseline))

    def clear(self):
        self._collection_buffer.clear()
        self._baseline = np.full(self.n_channels, np.nan)
