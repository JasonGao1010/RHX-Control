"""Tests for ring_buffer.py"""
import pytest
import numpy as np

import sys
sys.path.insert(0, "src")
from rhx_closed_loop.ring_buffer import RingBuffer


class TestRingBuffer:
    def test_initial_state(self):
        rb = RingBuffer(4, 100)
        assert rb.filled == 0
        assert not rb.is_full

    def test_small_push(self):
        rb = RingBuffer(4, 100)
        data = np.arange(20).reshape(5, 4).astype(np.float64)
        rb.push(data)
        assert rb.filled == 5
        recent = rb.get_recent(5)
        assert recent.shape == (5, 4)
        np.testing.assert_array_equal(recent, data)

    def test_fill_to_capacity(self):
        rb = RingBuffer(2, 100)
        data = np.arange(200).reshape(100, 2).astype(np.float64)
        rb.push(data)
        assert rb.filled == 100
        assert rb.is_full
        recent = rb.get_recent()
        assert recent.shape == (100, 2)

    def test_wrap_around(self):
        rb = RingBuffer(2, 100)
        # Push 150 samples — only last 100 should remain
        data = np.arange(300).reshape(150, 2).astype(np.float64)
        rb.push(data)
        assert rb.filled == 100
        recent = rb.get_recent(100)
        # Should be the last 100 rows
        np.testing.assert_array_equal(recent, data[50:])

    def test_get_recent_partial(self):
        rb = RingBuffer(2, 100)
        data = np.arange(120).reshape(60, 2).astype(np.float64)
        rb.push(data)
        recent = rb.get_recent(20)
        assert recent.shape == (20, 2)

    def test_oversize_push(self):
        rb = RingBuffer(2, 100)
        data = np.arange(400).reshape(200, 2).astype(np.float64)
        rb.push(data)
        assert rb.filled == 100
        assert rb.is_full

    def test_clear(self):
        rb = RingBuffer(2, 100)
        rb.push(np.ones((50, 2)))
        rb.clear()
        assert rb.filled == 0
