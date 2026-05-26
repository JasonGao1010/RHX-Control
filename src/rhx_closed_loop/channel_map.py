"""Channel naming and selection logic for Port A/B/C/D × 32 channels.

Internal names: A1-A32, B1-B32, C1-C32, D1-D32
RHX native names: A-000, A-001, ..., B-000, B-001, ...

Based on taskflow.md section 5.
"""

from dataclasses import dataclass
from typing import List, Optional, Set


@dataclass(frozen=True)
class Channel:
    port: str        # A, B, C, D
    index: int       # 1-32 (internal, 1-based)
    rhx_name: str    # A-000, A-001, ... (RHX native)

    def __repr__(self):
        return f"Channel({self.name})"

    @property
    def name(self):
        return f"{self.port}{self.index}"

    @property
    def rhx_index(self):
        """0-based index used in RHX commands."""
        return self.index - 1


class ChannelMap:
    """Maps between internal channel names and RHX native names.

    Usage:
        cm = ChannelMap()
        cm.select_ports(["A", "B"])
        cm.select_channels("A", [1, 2, 3, 4])
        rhx_names = cm.get_rhx_names("A")
        # rhx_names = ["A-000", "A-001", "A-002", "A-003"]
    """

    CHANNELS_PER_PORT = 32
    VALID_PORTS = ("A", "B", "C", "D")

    def __init__(self):
        self._selected_ports: Set[str] = set()
        self._selected_channels: dict[str, Set[int]] = {p: set() for p in self.VALID_PORTS}
        self._all = self._build_all()

    @staticmethod
    def _build_all():
        all_ch = {}
        for port in ChannelMap.VALID_PORTS:
            for i in range(1, ChannelMap.CHANNELS_PER_PORT + 1):
                rhx_index = i - 1
                rhx_name = f"{port}-{rhx_index:03d}"
                ch = Channel(port=port, index=i, rhx_name=rhx_name)
                all_ch[ch.name] = ch
        return all_ch

    def select_ports(self, ports: List[str]):
        """Enable specific ports for closed-loop participation."""
        for p in ports:
            if p not in self.VALID_PORTS:
                raise ValueError(f"Invalid port: {p}. Must be one of {self.VALID_PORTS}")
            self._selected_ports.add(p)

    def select_channels(self, port: str, indices: List[int]):
        """Select specific channel indices (1-32) on a port."""
        if port not in self.VALID_PORTS:
            raise ValueError(f"Invalid port: {port}")
        for idx in indices:
            if not (1 <= idx <= self.CHANNELS_PER_PORT):
                raise ValueError(f"Channel index out of range [1, 32]: {idx}")
            self._selected_channels[port].add(idx)

    def select_all_channels(self, port: str):
        """Enable all 32 channels on a port."""
        self.select_channels(port, list(range(1, 33)))

    def get_active_channels(self) -> List[Channel]:
        """Return all currently selected Channel objects."""
        result = []
        for port in self._selected_ports:
            indices = self._selected_channels[port]
            if not indices:  # if port selected but no specific channels, use all
                indices = range(1, 33)
            for idx in sorted(indices):
                result.append(self._all[f"{port}{idx}"])
        return result

    def get_rhx_names(self, port: str = None) -> List[str]:
        """Return list of RHX native channel names.

        If port is None, returns for all active ports.
        """
        if port:
            return [ch.rhx_name for ch in self.get_active_channels() if ch.port == port]
        return [ch.rhx_name for ch in self.get_active_channels()]

    def get_names(self, port: str = None) -> List[str]:
        """Return list of internal channel names (e.g., A1, A2)."""
        if port:
            return [ch.name for ch in self.get_active_channels() if ch.port == port]
        return [ch.name for ch in self.get_active_channels()]

    def rhx_to_name(self, rhx_name: str) -> Optional[str]:
        """Convert RHX native name (A-000) to internal name (A1)."""
        for ch in self._all.values():
            if ch.rhx_name == rhx_name:
                return ch.name
        return None

    def name_to_rhx(self, name: str) -> Optional[str]:
        """Convert internal name (A1) to RHX native name (A-000)."""
        ch = self._all.get(name)
        return ch.rhx_name if ch else None

    @property
    def total_active(self):
        return len(self.get_active_channels())
