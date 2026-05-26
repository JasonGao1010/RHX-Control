"""Signal preprocessing: band-pass filter, notch filter, downsampling.

Input shape: (samples, channels)
Operations are applied per-channel.

Based on taskflow.md section 6.
"""

import numpy as np
from scipy.signal import butter, filtfilt, iirnotch, decimate


def butter_bandpass(lowcut, highcut, fs, order=4):
    nyq = 0.5 * fs
    low = lowcut / nyq
    high = highcut / nyq
    b, a = butter(order, [low, high], btype="band")
    return b, a


def bandpass_filter(data, lowcut, highcut, fs, order=4):
    """Apply zero-phase Butterworth bandpass filter per channel."""
    b, a = butter_bandpass(lowcut, highcut, fs, order)
    filtered = np.zeros_like(data)
    for ch in range(data.shape[1]):
        filtered[:, ch] = filtfilt(b, a, data[:, ch])
    return filtered


def notch_filter(data, freq, fs, q=30):
    """Apply notch filter per channel."""
    nyq = 0.5 * fs
    w0 = freq / nyq
    b, a = iirnotch(w0, q)
    filtered = np.zeros_like(data)
    for ch in range(data.shape[1]):
        filtered[:, ch] = filtfilt(b, a, data[:, ch])
    return filtered


def downsample(data, fs_original, fs_target):
    """Downsample data from fs_original to fs_target.

    Uses scipy.signal.decimate which includes anti-aliasing filtering.
    Requires integer decimation factor.
    """
    factor = int(fs_original / fs_target)
    result = np.zeros((len(data) // factor, data.shape[1]))
    for ch in range(data.shape[1]):
        result[:, ch] = decimate(data[:, ch], factor)
    return result


def preprocess(data, fs, cfg):
    """Full preprocessing pipeline.

    Args:
        data: (samples, channels) raw data
        fs: sample rate (Hz)
        cfg: preprocessing config dict

    Returns:
        (samples_out, channels) filtered and downsampled data
    """
    pp = cfg
    # 1. Bandpass filter
    filtered = bandpass_filter(data, pp["bandpass_low"], pp["bandpass_high"], fs)

    # 2. Notch filters
    for notch_freq in pp.get("notch_freqs", []):
        filtered = notch_filter(filtered, notch_freq, fs)

    # 3. Downsample to target rate
    target_rate = pp.get("downsampled_rate", 2000)
    if target_rate < fs:
        filtered = downsample(filtered, fs, target_rate)

    return filtered
