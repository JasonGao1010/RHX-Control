"""RHX Waveform Data TCP parser.

Verified format (from taskflow.md section 11 + live capture 2026-05-26):

  Block:
    uint32 magic = 0x2ef07a08
    128 frames

  Frame:
    uint32 timestamp
    N_channels × uint16 sample (little-endian)

  Frame size:   4 + N_channels * 2 bytes
  Block size:   4 + 128 × frame_size bytes

Voltage conversion: samples_uv = (samples_raw - 32768) * 0.195

Based on taskflow.md sections 9, 10, 11.
"""

import struct
import time
import socket as _socket_mod
import numpy as np
from dataclasses import dataclass
from collections import deque


MAGIC = 0x2ef07a08
FRAMES_PER_BLOCK = 128
ADC_OFFSET = 32768
VOLTAGE_SCALING = 0.195  # uV per LSB

# Supported channel counts (1, 2, 4, 8, 16, 32, 64, 128)
# Block sizes must divide evenly.


@dataclass
class ParsedFrame:
    timestamp: int
    samples: np.ndarray  # (n_channels,) uint16 raw values


@dataclass
class ParsedBlock:
    magic: int
    frames: list  # list of ParsedFrame


class RHXDataParser:
    """Parses RHX TCP waveform data stream into structured blocks."""

    def __init__(self, n_channels, voltage_scaling=VOLTAGE_SCALING):
        self.n_channels = n_channels
        self.voltage_scaling = voltage_scaling
        self.frame_size = 4 + n_channels * 2
        self.block_size = 4 + FRAMES_PER_BLOCK * self.frame_size
        self._buffer = bytearray()

    def feed(self, data):
        """Feed raw bytes into the parser buffer."""
        self._buffer.extend(data)

    def next_block(self):
        """Try to parse the next complete block from buffer.

        Returns:
            ParsedBlock or None if not enough data.
        """
        if len(self._buffer) < self.block_size:
            return None

        # Find magic
        offset = 0
        while offset + 4 <= len(self._buffer):
            candidate = struct.unpack_from("<I", self._buffer, offset)[0]
            if candidate == MAGIC:
                if offset + self.block_size <= len(self._buffer):
                    block = self._parse_block_at(offset)
                    del self._buffer[:offset + self.block_size]
                    return block
            offset += 1

        # No magic found in available data — discard up to last possible position
        discard = max(0, len(self._buffer) - self.block_size + 1)
        if discard > 0:
            del self._buffer[:discard]
        return None

    def _parse_block_at(self, offset):
        """Parse a single block at the given buffer offset."""
        magic = struct.unpack_from("<I", self._buffer, offset)[0]
        frames = []
        data_start = offset + 4

        for i in range(FRAMES_PER_BLOCK):
            foff = data_start + i * self.frame_size
            ts = struct.unpack_from("<I", self._buffer, foff)[0]
            raw = np.zeros(self.n_channels, dtype=np.uint16)
            for ch in range(self.n_channels):
                raw[ch] = struct.unpack_from("<H", self._buffer, foff + 4 + ch * 2)[0]
            frames.append(ParsedFrame(timestamp=ts, samples=raw))

        return ParsedBlock(magic=magic, frames=frames)

    def samples_to_uv(self, raw_samples):
        """Convert raw uint16 ADC readings to microvolts."""
        return (raw_samples.astype(np.float64) - ADC_OFFSET) * self.voltage_scaling

    def clear(self):
        self._buffer.clear()


class DataStreamReader:
    """High-level reader that connects to Data TCP and yields numpy arrays.

    Usage:
        reader = DataStreamReader(n_channels=128)
        reader.connect()
        for block in reader.stream():
            data_uv = reader.block_to_array(block)  # shape (128, n_channels)
    """

    def __init__(self, host="127.0.0.1", port=5001, n_channels=128,
                 voltage_scaling=VOLTAGE_SCALING):
        self.host = host
        self.port = port
        self.parser = RHXDataParser(n_channels, voltage_scaling)
        self._sock = None

    def connect(self):
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.settimeout(3.0)
        self._sock.connect((self.host, self.port))

    def disconnect(self):
        if self._sock:
            try:
                self._sock.close()
            except Exception:
                pass
            self._sock = None

    def read_block(self, timeout=2.0):
        """Read and parse the next block from the data stream.

        Returns:
            ParsedBlock or None on timeout.
        """
        self._sock.settimeout(timeout)
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                data = self._sock.recv(65536)
                if data:
                    self.parser.feed(data)
                    block = self.parser.next_block()
                    if block:
                        return block
            except socket.timeout:
                return None
        return None

    def block_to_array(self, block):
        """Convert a ParsedBlock to a (n_frames, n_channels) float64 uV array."""
        n_frames = len(block.frames)
        data = np.zeros((n_frames, self.parser.n_channels), dtype=np.float64)
        for i, frame in enumerate(block.frames):
            data[i] = self.parser.samples_to_uv(frame.samples)
        return data

    def stream_blocks(self):
        """Generator yielding (n_frames, n_channels) uV arrays."""
        while True:
            block = self.read_block()
            if block is not None:
                yield self.block_to_array(block)
