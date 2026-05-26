"""Tests for channel_map.py"""
import pytest

import sys
sys.path.insert(0, "src")
from rhx_closed_loop.channel_map import ChannelMap, Channel


class TestChannel:
    def test_channel_naming(self):
        ch = Channel(port="A", index=1, rhx_name="A-000")
        assert ch.name == "A1"
        assert ch.rhx_name == "A-000"
        assert ch.rhx_index == 0

    def test_channel_b32(self):
        ch = Channel(port="B", index=32, rhx_name="B-031")
        assert ch.name == "B32"
        assert ch.rhx_name == "B-031"
        assert ch.rhx_index == 31


class TestChannelMap:
    def test_empty_by_default(self):
        cm = ChannelMap()
        assert cm.total_active == 0

    def test_select_single_port_all_channels(self):
        cm = ChannelMap()
        cm.select_ports(["A"])
        cm.select_all_channels("A")
        assert cm.total_active == 32
        assert cm.get_rhx_names("A")[0] == "A-000"
        assert cm.get_rhx_names("A")[31] == "A-031"
        assert cm.get_names("A")[0] == "A1"
        assert cm.get_names("A")[31] == "A32"

    def test_select_specific_channels(self):
        cm = ChannelMap()
        cm.select_ports(["A", "B"])
        cm.select_channels("A", [1, 5, 10])
        cm.select_channels("B", [32])
        assert cm.total_active == 4

    def test_name_conversion(self):
        cm = ChannelMap()
        assert cm.rhx_to_name("A-000") == "A1"
        assert cm.rhx_to_name("D-031") == "D32"
        assert cm.name_to_rhx("C16") == "C-015"
        assert cm.name_to_rhx("A1") == "A-000"

    def test_unknown_conversion_returns_none(self):
        cm = ChannelMap()
        assert cm.rhx_to_name("Z-000") is None
        assert cm.name_to_rhx("Z99") is None

    def test_invalid_port_raises(self):
        cm = ChannelMap()
        with pytest.raises(ValueError, match="Invalid port"):
            cm.select_ports(["X"])

    def test_invalid_channel_index_raises(self):
        cm = ChannelMap()
        with pytest.raises(ValueError, match="out of range"):
            cm.select_channels("A", [0])
        with pytest.raises(ValueError, match="out of range"):
            cm.select_channels("A", [33])

    def test_all_128_channels(self):
        cm = ChannelMap()
        cm.select_ports(["A", "B", "C", "D"])
        for p in ["A", "B", "C", "D"]:
            cm.select_all_channels(p)
        assert cm.total_active == 128
