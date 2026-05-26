"""Software-only BrainStim API facade.

This module mirrors the Python control shape expected by the pybind11 flow:
connect -> configure_stim -> start -> read_data -> calculate/update -> start/stop.
It never talks to hardware.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


ROWS = 4
COLS = 8
COUNT = ROWS * COLS


@dataclass(frozen=True)
class ElectrodeAddress:
    id: str
    row: int
    col: int
    stream: int
    channel: int


@dataclass(frozen=True)
class BandPowerSample:
    electrode_id: str
    band_power: float
    baseline_band_power: float = 1.0

    @property
    def ratio(self) -> float:
        if self.baseline_band_power <= 0.0:
            return float("inf") if self.band_power > 0.0 else 0.0
        return self.band_power / self.baseline_band_power


@dataclass
class HotspotRegion:
    detected: bool = False
    row: int = -1
    col: int = -1
    core_ids: List[str] = field(default_factory=list)
    hot_core_ids: List[str] = field(default_factory=list)
    subcore_ids: List[str] = field(default_factory=list)
    score: float = 0.0


@dataclass(frozen=True)
class StimTarget:
    electrode_id: str
    protocol_label: str


@dataclass
class ClosedLoopDecision:
    state: str = "Monitoring"
    region_changed: bool = False
    quiet: bool = False
    safety_stop: bool = False
    start_targets: List[StimTarget] = field(default_factory=list)
    stop_targets: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class ScenarioStep:
    time_seconds: float
    pattern: str = "quiet"
    ratios: Optional[Dict[str, float]] = None


def default_rhs32_grid() -> List[ElectrodeAddress]:
    grid: List[ElectrodeAddress] = []
    for index in range(COUNT):
        row = index // COLS
        col = index % COLS
        stream = 0 if index < 16 else 1
        channel = index if index < 16 else index - 16
        grid.append(ElectrodeAddress(f"E{index:02d}", row, col, stream, channel))
    return grid


class IntanSoftwareController:
    """Dry-run controller with the same high-level calls as the hardware API."""

    def __init__(
        self,
        quiet_stable_seconds: float = 600.0,
        stim_on_seconds: float = 900.0,
        stim_off_seconds: float = 600.0,
        core_ratio_threshold: float = 3.0,
        quiet_ratio_threshold: float = 2.0,
        min_hot_core_channels: int = 3,
    ) -> None:
        if quiet_stable_seconds < 0.0 or stim_on_seconds <= 0.0 or stim_off_seconds <= 0.0:
            raise ValueError("invalid closed-loop timing")
        if core_ratio_threshold <= 0.0 or quiet_ratio_threshold <= 0.0:
            raise ValueError("invalid PSD ratio thresholds")
        if min_hot_core_channels < 1 or min_hot_core_channels > 4:
            raise ValueError("min_hot_core_channels must be in 1..4")

        self.grid = default_rhs32_grid()
        self._by_id = {electrode.id: electrode for electrode in self.grid}
        self.quiet_stable_seconds = quiet_stable_seconds
        self.stim_on_seconds = stim_on_seconds
        self.stim_off_seconds = stim_off_seconds
        self.core_ratio_threshold = core_ratio_threshold
        self.quiet_ratio_threshold = quiet_ratio_threshold
        self.min_hot_core_channels = min_hot_core_channels

        self.connected = False
        self.acquisition_started = False
        self.state = "Monitoring"
        self.tracked_region = HotspotRegion()
        self.quiet_since_seconds = -1.0
        self.state_since_seconds = 0.0
        self.active_targets: List[StimTarget] = []
        self.protocols: Dict[str, Dict[str, Any]] = {}
        self.events: List[str] = []
        self.sample_cache: List[BandPowerSample] = []
        self.read_count = 0
        self.last_feature: Dict[str, Any] = {}

    def connect(self) -> Dict[str, object]:
        self.connected = True
        self.events.append("connect:simulation")
        return {"connected": True, "mode": "simulation", "hardware_output": False}

    def configure_stim(
        self,
        protocol_a: Optional[Dict[str, Any]] = None,
        protocol_b: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, object]:
        self._require_connected()
        self.protocols = {
            "A": protocol_a or {"label": "A", "enabled": False},
            "B": protocol_b or {"label": "B", "enabled": False},
        }
        self.events.append("configure_stim:dry_run")
        return {"configured": True, "protocols": self.protocols, "hardware_output": False}

    def start(self) -> Dict[str, object]:
        self._require_connected()
        self.acquisition_started = True
        self.events.append("start:acquisition")
        return {
            "started": True,
            "mode": "simulation",
            "channels": COUNT,
            "input_sample_rate_hz": 30000.0,
            "processed_sample_rate_hz": 2000.0,
            "hardware_output": False,
        }

    def read_data(
        self,
        pattern: str = "quiet",
        ratios: Optional[Dict[str, float]] = None,
    ) -> List[BandPowerSample]:
        self._require_connected()
        self.read_count += 1
        if ratios is not None:
            self.sample_cache = self._samples_from_ratios(ratios)
            return list(self.sample_cache)
        if pattern == "quiet":
            self.sample_cache = self._samples_from_ratios({})
            return list(self.sample_cache)
        if pattern == "hotspot":
            self.sample_cache = self._samples_from_ratios({"E10": 3.5, "E11": 3.4, "E18": 3.3})
            return list(self.sample_cache)
        if pattern == "baseline":
            self.sample_cache = self._samples_from_ratios({electrode.id: 1.0 for electrode in self.grid})
            return list(self.sample_cache)
        raise ValueError(f"unknown data pattern: {pattern}")

    def calculate(self, samples: Iterable[BandPowerSample]) -> Dict[str, Any]:
        sample_list = list(samples)
        if not sample_list:
            raise ValueError("samples must not be empty")

        ratio_by_id = self._ratio_map(sample_list)
        max_id = max(ratio_by_id, key=ratio_by_id.get)
        hot_ids = [
            electrode_id
            for electrode_id, ratio in sorted(ratio_by_id.items())
            if ratio > self.core_ratio_threshold
        ]
        region = self.detect_region(sample_list)
        self.last_feature = {
            "channel_count": len(sample_list),
            "max_ratio_electrode": max_id,
            "max_ratio": ratio_by_id[max_id],
            "hot_ids": hot_ids,
            "region": region,
            "triggered": region.detected,
        }
        return dict(self.last_feature)

    def detect_region(self, samples: Iterable[BandPowerSample]) -> HotspotRegion:
        ratio_by_id = {sample.electrode_id: sample.ratio for sample in samples}
        best = HotspotRegion()

        for row in range(ROWS - 1):
            for col in range(COLS - 1):
                core_ids = self._core_ids(row, col)
                hot_ids = [electrode_id for electrode_id in core_ids
                           if ratio_by_id.get(electrode_id, 0.0) > self.core_ratio_threshold]
                score = sum(ratio_by_id.get(electrode_id, 0.0) for electrode_id in core_ids)
                if len(hot_ids) < self.min_hot_core_channels:
                    continue
                if best.detected and score <= best.score:
                    continue
                best = HotspotRegion(
                    detected=True,
                    row=row,
                    col=col,
                    core_ids=core_ids,
                    hot_core_ids=hot_ids,
                    subcore_ids=self._subcore_ids(row, col),
                    score=score,
                )
        return best

    def update(
        self,
        time_seconds: float,
        samples: Iterable[BandPowerSample],
        detected_region: Optional[HotspotRegion] = None,
    ) -> ClosedLoopDecision:
        sample_list = list(samples)
        region = detected_region if detected_region is not None else self.detect_region(sample_list)
        decision = ClosedLoopDecision()

        if region.detected and not self._same_region(region, self.tracked_region):
            self._stop_all(decision)
            self.tracked_region = region
            self.quiet_since_seconds = -1.0
            self.state = "Monitoring"
            self.state_since_seconds = time_seconds
            decision.region_changed = True

        if not self.tracked_region.detected:
            decision.state = self.state
            return decision

        if self._core_above_stop_threshold(self.tracked_region, sample_list):
            self._stop_all(decision)
            self.quiet_since_seconds = -1.0
            self.state = "Monitoring"
            self.state_since_seconds = time_seconds
            decision.safety_stop = True
            decision.state = self.state
            return decision

        decision.quiet = self._quiet(self.tracked_region, sample_list)
        if not decision.quiet:
            self.quiet_since_seconds = -1.0
        elif self.quiet_since_seconds < 0.0:
            self.quiet_since_seconds = time_seconds

        if (
            self.state == "Monitoring"
            and self.quiet_since_seconds >= 0.0
            and time_seconds - self.quiet_since_seconds >= self.quiet_stable_seconds
        ):
            self._enter_stim_on(time_seconds, decision)
        elif self.state == "StimOn" and time_seconds - self.state_since_seconds >= self.stim_on_seconds:
            self._enter_stim_off(time_seconds, decision)
        elif self.state == "StimOff" and time_seconds - self.state_since_seconds >= self.stim_off_seconds:
            self._enter_stim_on(time_seconds, decision)

        decision.state = self.state
        return decision

    def apply_decision(self, decision: ClosedLoopDecision) -> None:
        if decision.start_targets:
            self.start_stim(decision.start_targets)
        if decision.stop_targets:
            self.stop_stim(decision.stop_targets)
        elif decision.safety_stop:
            self.stop_stim()

    def send_trigger(self, name: str = "F1") -> None:
        self._require_connected()
        self.events.append(f"trigger:{name}")

    def start_stim(self, targets: Iterable[StimTarget]) -> None:
        self._require_connected()
        target_list = list(targets)
        self.active_targets = target_list
        for target in target_list:
            self.events.append(f"start:{target.electrode_id}:{target.protocol_label}")

    def stop_stim(self, electrode_ids: Optional[Iterable[str]] = None) -> None:
        self._require_connected()
        ids = list(electrode_ids) if electrode_ids is not None else [target.electrode_id for target in self.active_targets]
        if not ids:
            self.events.append("stop_all")
            return
        stop_set = set(ids)
        self.active_targets = [target for target in self.active_targets if target.electrode_id not in stop_set]
        for electrode_id in ids:
            self.events.append(f"stop:{electrode_id}")

    def status(self) -> Dict[str, object]:
        return {
            "connected": self.connected,
            "acquisition_started": self.acquisition_started,
            "state": self.state,
            "tracked_region": self.tracked_region,
            "active_targets": list(self.active_targets),
            "cached_sample_count": len(self.sample_cache),
            "read_count": self.read_count,
            "last_feature": dict(self.last_feature),
            "hardware_output": False,
        }

    def _require_connected(self) -> None:
        if not self.connected:
            raise RuntimeError("controller is not connected")

    def _samples_from_ratios(self, ratios: Dict[str, float]) -> List[BandPowerSample]:
        return [BandPowerSample(electrode.id, ratios.get(electrode.id, 1.5), 1.0) for electrode in self.grid]

    def _core_ids(self, row: int, col: int) -> List[str]:
        return [
            self._at(row, col).id,
            self._at(row, col + 1).id,
            self._at(row + 1, col).id,
            self._at(row + 1, col + 1).id,
        ]

    def _subcore_ids(self, row: int, col: int) -> List[str]:
        ids: List[str] = []
        if row - 1 >= 0:
            ids.extend([self._at(row - 1, col).id, self._at(row - 1, col + 1).id])
        if row + 2 < ROWS:
            ids.extend([self._at(row + 2, col).id, self._at(row + 2, col + 1).id])
        if col - 1 >= 0:
            ids.extend([self._at(row, col - 1).id, self._at(row + 1, col - 1).id])
        if col + 2 < COLS:
            ids.extend([self._at(row, col + 2).id, self._at(row + 1, col + 2).id])
        return ids

    def _at(self, row: int, col: int) -> ElectrodeAddress:
        return self.grid[row * COLS + col]

    def _same_region(self, left: HotspotRegion, right: HotspotRegion) -> bool:
        return left.detected and right.detected and left.row == right.row and left.col == right.col

    def _ratio_map(self, samples: Iterable[BandPowerSample]) -> Dict[str, float]:
        return {sample.electrode_id: sample.ratio for sample in samples}

    def _quiet(self, region: HotspotRegion, samples: Iterable[BandPowerSample]) -> bool:
        ratio_by_id = self._ratio_map(samples)
        ids = region.core_ids + region.subcore_ids
        return all(electrode_id in ratio_by_id and ratio_by_id[electrode_id] < self.quiet_ratio_threshold
                   for electrode_id in ids)

    def _core_above_stop_threshold(self, region: HotspotRegion, samples: Iterable[BandPowerSample]) -> bool:
        ratio_by_id = self._ratio_map(samples)
        return any(ratio_by_id.get(electrode_id, 0.0) > self.core_ratio_threshold for electrode_id in region.core_ids)

    def _enter_stim_on(self, time_seconds: float, decision: ClosedLoopDecision) -> None:
        self.active_targets = [StimTarget(electrode_id, "A") for electrode_id in self.tracked_region.core_ids]
        self.active_targets += [StimTarget(electrode_id, "B") for electrode_id in self.tracked_region.subcore_ids]
        decision.start_targets = list(self.active_targets)
        self.state = "StimOn"
        self.state_since_seconds = time_seconds

    def _enter_stim_off(self, time_seconds: float, decision: ClosedLoopDecision) -> None:
        self._stop_all(decision)
        self.state = "StimOff"
        self.state_since_seconds = time_seconds

    def _stop_all(self, decision: ClosedLoopDecision) -> None:
        decision.stop_targets.extend(target.electrode_id for target in self.active_targets)
        self.active_targets = []


def default_demo_config() -> Dict[str, Any]:
    return {
        "closed_loop": {
            "quiet_stable_seconds": 600.0,
            "stim_on_seconds": 900.0,
            "stim_off_seconds": 600.0,
            "core_ratio_threshold": 3.0,
            "quiet_ratio_threshold": 2.0,
            "min_hot_core_channels": 3,
        },
        "protocols": {
            "A": {
                "label": "A",
                "enabled": False,
                "target": "Core",
                "note": "Dry-run placeholder. Fill after lab approval.",
            },
            "B": {
                "label": "B",
                "enabled": False,
                "target": "Sub-core",
                "note": "Dry-run placeholder. Fill after lab approval.",
            },
        },
        "scenario": [
            {"time_seconds": 0.0, "pattern": "hotspot"},
            {"time_seconds": 100.0, "pattern": "quiet"},
            {"time_seconds": 700.0, "pattern": "quiet"},
            {"time_seconds": 1600.0, "pattern": "quiet"},
            {"time_seconds": 2200.0, "pattern": "quiet"},
            {"time_seconds": 2300.0, "pattern": "hotspot"},
        ],
    }


def load_demo_config(path: str | Path) -> Dict[str, Any]:
    config_path = Path(path)
    with config_path.open("r", encoding="utf-8") as handle:
        loaded = json.load(handle)
    if not isinstance(loaded, dict):
        raise ValueError("demo config root must be an object")
    return merge_demo_config(default_demo_config(), loaded)


def merge_demo_config(defaults: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    merged = dict(defaults)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            nested = dict(merged[key])
            nested.update(value)
            merged[key] = nested
        else:
            merged[key] = value
    validate_demo_config(merged)
    return merged


def validate_demo_config(config: Dict[str, Any]) -> None:
    closed_loop = config.get("closed_loop")
    if not isinstance(closed_loop, dict):
        raise ValueError("closed_loop must be an object")

    protocols = config.get("protocols")
    if not isinstance(protocols, dict):
        raise ValueError("protocols must be an object")
    for label in ("A", "B"):
        if label not in protocols or not isinstance(protocols[label], dict):
            raise ValueError(f"protocols.{label} must be an object")

    scenario = config.get("scenario")
    if not isinstance(scenario, list) or not scenario:
        raise ValueError("scenario must be a non-empty list")

    valid_patterns = {
        "artifact",
        "baseline",
        "check",
        "custom",
        "decay",
        "hotspot",
        "impedance_drift",
        "line_noise",
        "quiet",
        "resurgence",
        "stim_artifact",
    }
    valid_electrode_ids = {electrode.id for electrode in default_rhs32_grid()}
    for index, step in enumerate(scenario):
        if not isinstance(step, dict):
            raise ValueError(f"scenario[{index}] must be an object")
        if "time_seconds" not in step:
            raise ValueError(f"scenario[{index}].time_seconds is required")
        if float(step["time_seconds"]) < 0.0:
            raise ValueError(f"scenario[{index}].time_seconds must be non-negative")
        pattern = step.get("pattern", "quiet")
        if not isinstance(pattern, str):
            raise ValueError(f"scenario[{index}].pattern must be a string")
        if pattern not in valid_patterns:
            raise ValueError(f"scenario[{index}].pattern must be one of {sorted(valid_patterns)}")
        ratios = step.get("ratios")
        if pattern not in {"baseline", "hotspot", "quiet"} and ratios is None:
            raise ValueError(f"scenario[{index}].ratios is required when pattern is {pattern}")
        if ratios is not None:
            if not isinstance(ratios, dict):
                raise ValueError(f"scenario[{index}].ratios must be an object")
            for electrode_id, ratio in ratios.items():
                if not isinstance(electrode_id, str):
                    raise ValueError(f"scenario[{index}].ratios keys must be strings")
                if electrode_id not in valid_electrode_ids:
                    raise ValueError(f"scenario[{index}].ratios contains unknown electrode id: {electrode_id}")
                if float(ratio) < 0.0:
                    raise ValueError(f"scenario[{index}].ratios values must be non-negative")


def controller_from_config(config: Dict[str, Any]) -> IntanSoftwareController:
    validate_demo_config(config)
    closed_loop = config["closed_loop"]
    return IntanSoftwareController(
        quiet_stable_seconds=float(closed_loop.get("quiet_stable_seconds", 600.0)),
        stim_on_seconds=float(closed_loop.get("stim_on_seconds", 900.0)),
        stim_off_seconds=float(closed_loop.get("stim_off_seconds", 600.0)),
        core_ratio_threshold=float(closed_loop.get("core_ratio_threshold", 3.0)),
        quiet_ratio_threshold=float(closed_loop.get("quiet_ratio_threshold", 2.0)),
        min_hot_core_channels=int(closed_loop.get("min_hot_core_channels", 3)),
    )


def protocols_from_config(config: Dict[str, Any]) -> tuple[Dict[str, Any], Dict[str, Any]]:
    validate_demo_config(config)
    protocols = config["protocols"]
    return dict(protocols["A"]), dict(protocols["B"])


def scenario_from_config(config: Dict[str, Any]) -> List[ScenarioStep]:
    validate_demo_config(config)
    steps: List[ScenarioStep] = []
    for item in config["scenario"]:
        ratios = item.get("ratios")
        steps.append(
            ScenarioStep(
                time_seconds=float(item["time_seconds"]),
                pattern=item.get("pattern", "quiet"),
                ratios={key: float(value) for key, value in ratios.items()} if ratios is not None else None,
            )
        )
    return steps
