"""PSD computation using Welch's method, 20-40 Hz band power extraction.

Input: (samples, channels) preprocessed data
Output: per-channel band power values

Based on taskflow.md section 6.
"""

import numpy as np
from scipy.signal import welch
from scipy.integrate import trapezoid


def compute_band_power(data, fs, freq_range, window_size=None, nperseg=None, overlap=0.5):
    """Compute band power in freq_range for each channel using Welch.

    Args:
        data: (samples, channels) signal
        fs: sample rate (Hz)
        freq_range: (low, high) frequency band in Hz
        window_size: number of samples for welch window (or None to use nperseg)
        nperseg: samples per segment (defaults to window_size if None)
        overlap: overlap fraction for welch

    Returns:
        ndarray of shape (channels,) with band power values
    """
    if nperseg is None and window_size is not None:
        nperseg = window_size
    elif nperseg is None:
        nperseg = min(256, len(data))

    noverlap = int(nperseg * overlap)
    f_low, f_high = freq_range
    n_channels = data.shape[1]
    band_power = np.zeros(n_channels)

    for ch in range(n_channels):
        freqs, psd = welch(data[:, ch], fs, nperseg=nperseg, noverlap=noverlap)
        mask = (freqs >= f_low) & (freqs <= f_high)
        band_power[ch] = trapezoid(psd[mask], freqs[mask])

    return band_power


class PSDAnalyzer:
    """Online PSD analyzer that maintains window state."""

    def __init__(self, fs, freq_range, window_size=None, nperseg=None, overlap=0.5):
        self.fs = fs
        self.freq_range = tuple(freq_range)
        self.window_size = window_size
        self.nperseg = nperseg
        self.overlap = overlap

    def analyze(self, data):
        """Compute band power for current data window."""
        return compute_band_power(
            data, self.fs, self.freq_range,
            window_size=self.window_size,
            nperseg=self.nperseg,
            overlap=self.overlap
        )
