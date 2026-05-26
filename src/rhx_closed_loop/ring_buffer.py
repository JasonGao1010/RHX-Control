"""Multi-channel ring buffer for real-time data buffering.

Input shape: samples × channels
Supports pushing raw data blocks and retrieving sliding windows.

Based on taskflow.md section 6.
"""

import numpy as np


class RingBuffer:
    """Circular buffer for N channels of streaming data.

    Stores the most recent `capacity` samples per channel.
    """

    def __init__(self, n_channels: int, capacity: int):
        self.n_channels = n_channels
        self.capacity = capacity
        self._buffer = np.zeros((capacity, n_channels), dtype=np.float64)
        self._write_ptr = 0
        self._filled = 0

    def push(self, data: np.ndarray):
        """Push a data block of shape (n_samples, n_channels)."""
        n = data.shape[0]
        if n >= self.capacity:
            # Entire buffer overwritten — keep only the last `capacity` samples
            self._buffer = data[-self.capacity:].copy()
            self._write_ptr = 0
            self._filled = self.capacity
            return

        end = self._write_ptr + n
        if end <= self.capacity:
            self._buffer[self._write_ptr:end] = data
        else:
            first_part = self.capacity - self._write_ptr
            second_part = n - first_part
            self._buffer[self._write_ptr:] = data[:first_part]
            self._buffer[:second_part] = data[first_part:]

        self._write_ptr = (self._write_ptr + n) % self.capacity
        self._filled = min(self._filled + n, self.capacity)

    def get_recent(self, n_samples: int = None) -> np.ndarray:
        """Return the most recent n_samples (or all buffered data).

        Returns:
            ndarray of shape (min(n_samples, filled), n_channels),
            ordered from oldest to newest.
        """
        n = n_samples if n_samples else self._filled
        n = min(n, self._filled)

        if n == 0:
            return np.empty((0, self.n_channels))

        if self._filled < self.capacity:
            # Buffer hasn't wrapped — simple slice
            start = max(0, self._write_ptr - n)
            return self._buffer[start:self._write_ptr].copy()

        # Buffer wrapped — assemble two segments
        if self._write_ptr >= n:
            return self._buffer[self._write_ptr - n:self._write_ptr].copy()
        else:
            first = self._buffer[-(n - self._write_ptr):]
            second = self._buffer[:self._write_ptr]
            return np.vstack([first, second])

    @property
    def filled(self):
        return self._filled

    @property
    def is_full(self):
        return self._filled >= self.capacity

    def clear(self):
        self._buffer.fill(0.0)
        self._write_ptr = 0
        self._filled = 0
