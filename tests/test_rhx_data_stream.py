"""Tests for rhx_data_stream.py — RHXDataParser"""

import struct
import pytest
import numpy as np

import sys
sys.path.insert(0, "src")
from rhx_closed_loop.rhx_data_stream import (
    RHXDataParser, ParsedBlock, ParsedFrame, MAGIC, FRAMES_PER_BLOCK
)


def _make_block(n_channels):
    """Build a valid block with sequential timestamps."""
    frame_size = 4 + n_channels * 2
    block_size = 4 + FRAMES_PER_BLOCK * frame_size
    buf = bytearray(block_size)

    # Magic
    struct.pack_into("<I", buf, 0, MAGIC)

    # Frames
    base_ts = 10000
    for f in range(FRAMES_PER_BLOCK):
        off = 4 + f * frame_size
        struct.pack_into("<I", buf, off, base_ts + f)
        for ch in range(n_channels):
            struct.pack_into("<H", buf, off + 4 + ch * 2, 32768 + ch * 10)

    return bytes(buf)


class TestRHXDataParser:
    def test_parse_single_block_1ch(self):
        parser = RHXDataParser(1)
        block_data = _make_block(1)
        parser.feed(block_data)
        block = parser.next_block()
        assert block is not None
        assert block.magic == MAGIC
        assert len(block.frames) == FRAMES_PER_BLOCK
        assert block.frames[0].timestamp == 10000
        assert block.frames[127].timestamp == 10127

    def test_parse_single_block_4ch(self):
        parser = RHXDataParser(4)
        block_data = _make_block(4)
        parser.feed(block_data)
        block = parser.next_block()
        assert block is not None
        assert len(block.frames) == FRAMES_PER_BLOCK
        assert len(block.frames[0].samples) == 4

    def test_parse_single_block_32ch(self):
        parser = RHXDataParser(32)
        block_data = _make_block(32)
        parser.feed(block_data)
        block = parser.next_block()
        assert block is not None
        assert len(block.frames) == FRAMES_PER_BLOCK

    def test_parse_single_block_128ch(self):
        parser = RHXDataParser(128)
        block_data = _make_block(128)
        parser.feed(block_data)
        block = parser.next_block()
        assert block is not None

    def test_not_enough_data_returns_none(self):
        parser = RHXDataParser(1)
        parser.feed(b"\x00" * 10)
        block = parser.next_block()
        assert block is None

    def test_partial_block_buffered(self):
        parser = RHXDataParser(1)
        block_data = _make_block(1)
        half = len(block_data) // 2
        parser.feed(block_data[:half])
        block = parser.next_block()
        assert block is None  # not enough data
        parser.feed(block_data[half:])
        block = parser.next_block()
        assert block is not None

    def test_multiple_blocks(self):
        parser = RHXDataParser(1)
        block_data = _make_block(1)
        parser.feed(block_data + block_data)
        b1 = parser.next_block()
        b2 = parser.next_block()
        assert b1 is not None
        assert b2 is not None

    def test_magic_misalignment_recovery(self):
        parser = RHXDataParser(1)
        block_data = _make_block(1)
        # Prepend garbage
        garbage = b"\x00\x00\x00\x00\x00"
        parser.feed(garbage + block_data)
        # First next_block should discard garbage and find the block
        block = parser.next_block()
        assert block is not None
        assert block.magic == MAGIC

    def test_samples_to_uv(self):
        parser = RHXDataParser(1)
        raw = np.array([32768, 32768 + 512, 32768 - 512], dtype=np.uint16)
        uv = parser.samples_to_uv(raw)
        expected = np.array([0.0, 512 * 0.195, -512 * 0.195])
        np.testing.assert_array_almost_equal(uv, expected)

    def test_clear(self):
        parser = RHXDataParser(1)
        parser.feed(_make_block(1))
        parser.clear()
        block = parser.next_block()
        assert block is None

    def test_zero_channels(self):
        # frame_size = 4 + 0 = 4, block_size = 4 + 128*4 = 516
        parser = RHXDataParser(0)
        block_data = _make_block(0)
        parser.feed(block_data)
        block = parser.next_block()
        assert block is not None
        assert len(block.frames[0].samples) == 0
