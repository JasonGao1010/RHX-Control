"""Software-only acceptance report generation for BrainStim.

The report is a dry-run artifact. It records config validation, closed-loop
decisions, and event logs without enabling hardware output.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable, List

from brainstim_api import (
    BandPowerSample,
    ClosedLoopDecision,
    HotspotRegion,
    StimTarget,
    controller_from_config,
    default_rhs32_grid,
    protocols_from_config,
    scenario_from_config,
    validate_demo_config,
)


def run_software_acceptance(config: Dict[str, Any]) -> Dict[str, Any]:
    validate_demo_config(config)

    controller = controller_from_config(config)
    status = controller.connect()
    protocol_a, protocol_b = protocols_from_config(config)
    configured = controller.configure_stim(protocol_a, protocol_b)
    started = controller.start()

    steps: List[Dict[str, Any]] = []
    for step in scenario_from_config(config):
        samples = controller.read_data(step.pattern, step.ratios)
        feature = controller.calculate(samples)
        region = feature["region"]
        decision = controller.update(step.time_seconds, samples, region)
        controller.apply_decision(decision)

        steps.append(
            {
                "time_seconds": step.time_seconds,
                "pattern": step.pattern,
                "sample_summary": _sample_summary(samples, controller.core_ratio_threshold),
                "samples": _sample_dicts(samples),
                "feature": _feature_dict(feature),
                "region": _region_dict(region),
                "decision": _decision_dict(decision),
                "active_targets_after_step": _targets(controller.active_targets),
            }
        )

    summary = _summary(steps, controller.events, controller.state)
    coverage = _coverage(status, configured, started, config, steps, controller.events)
    return {
        "report_type": "brainstim_software_acceptance",
        "config_valid": True,
        "hardware_output": False,
        "software_acceptance_passed": all(item["ok"] for item in coverage),
        "closed_loop": dict(config["closed_loop"]),
        "protocols": {
            "A": dict(protocol_a),
            "B": dict(protocol_b),
        },
        "grid": [_electrode_dict(electrode) for electrode in default_rhs32_grid()],
        "steps": steps,
        "events": list(controller.events),
        "summary": summary,
        "coverage": coverage,
    }


def write_acceptance_report(report: Dict[str, Any], path: str | Path) -> Path:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return output_path


def _electrode_dict(electrode: Any) -> Dict[str, Any]:
    return {
        "id": electrode.id,
        "row": electrode.row,
        "col": electrode.col,
        "stream": electrode.stream,
        "channel": electrode.channel,
    }


def _target(target: StimTarget) -> Dict[str, str]:
    return {
        "electrode_id": target.electrode_id,
        "protocol_label": target.protocol_label,
    }


def _targets(targets: Iterable[StimTarget]) -> List[Dict[str, str]]:
    return [_target(target) for target in targets]


def _region_dict(region: HotspotRegion) -> Dict[str, Any]:
    return {
        "detected": region.detected,
        "row": region.row,
        "col": region.col,
        "core_ids": list(region.core_ids),
        "hot_core_ids": list(region.hot_core_ids),
        "subcore_ids": list(region.subcore_ids),
        "score": region.score,
    }


def _decision_dict(decision: ClosedLoopDecision) -> Dict[str, Any]:
    return {
        "state": decision.state,
        "region_changed": decision.region_changed,
        "quiet": decision.quiet,
        "safety_stop": decision.safety_stop,
        "start_targets": _targets(decision.start_targets),
        "stop_targets": list(decision.stop_targets),
    }


def _feature_dict(feature: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "channel_count": feature["channel_count"],
        "max_ratio_electrode": feature["max_ratio_electrode"],
        "max_ratio": feature["max_ratio"],
        "hot_ids": list(feature["hot_ids"]),
        "triggered": feature["triggered"],
    }


def _sample_summary(samples: Iterable[BandPowerSample], hot_threshold: float) -> Dict[str, Any]:
    ratios = {sample.electrode_id: sample.ratio for sample in samples}
    max_id = max(ratios, key=ratios.get)
    return {
        "channel_count": len(ratios),
        "max_ratio_electrode": max_id,
        "max_ratio": ratios[max_id],
        "hot_ids": [electrode_id for electrode_id, ratio in sorted(ratios.items()) if ratio > hot_threshold],
    }


def _sample_dicts(samples: Iterable[BandPowerSample]) -> List[Dict[str, Any]]:
    return [
        {
            "electrode_id": sample.electrode_id,
            "band_power": sample.band_power,
            "baseline_band_power": sample.baseline_band_power,
            "ratio": sample.ratio,
        }
        for sample in samples
    ]


def _summary(steps: List[Dict[str, Any]], events: List[str], final_state: str) -> Dict[str, Any]:
    states_seen = sorted({step["decision"]["state"] for step in steps})
    return {
        "step_count": len(steps),
        "states_seen": states_seen,
        "final_state": final_state,
        "detected_region_steps": sum(1 for step in steps if step["region"]["detected"]),
        "safety_stop_steps": sum(1 for step in steps if step["decision"]["safety_stop"]),
        "start_event_count": sum(1 for event in events if event.startswith("start:E")),
        "stop_event_count": sum(1 for event in events if event.startswith("stop:")),
        "stop_all_event_count": sum(1 for event in events if event == "stop_all"),
    }


def _coverage(
    status: Dict[str, Any],
    configured: Dict[str, Any],
    started: Dict[str, Any],
    config: Dict[str, Any],
    steps: List[Dict[str, Any]],
    events: List[str],
) -> List[Dict[str, Any]]:
    return [
        {
            "item": "config_loaded_and_validated",
            "ok": True,
            "evidence": "config passed schema and scenario checks",
        },
        {
            "item": "hardware_output_disabled",
            "ok": (
                status.get("hardware_output") is False
                and configured.get("hardware_output") is False
                and started.get("hardware_output") is False
            ),
            "evidence": "connect/configure/start all reported hardware_output=false",
        },
        {
            "item": "acquisition_started",
            "ok": started.get("started") is True and "start:acquisition" in events,
            "evidence": "software flow executed intan.start() before read_data",
        },
        {
            "item": "protocol_a_b_present",
            "ok": "A" in config["protocols"] and "B" in config["protocols"],
            "evidence": "protocol A targets Core and protocol B targets Sub-core in dry-run config",
        },
        {
            "item": "full_32_channel_samples",
            "ok": all(step["sample_summary"]["channel_count"] == 32 for step in steps),
            "evidence": "every scenario step produced 32 band-power samples",
        },
        {
            "item": "core_subcore_detection",
            "ok": any(
                step["region"]["detected"]
                and len(step["region"]["core_ids"]) == 4
                and len(step["region"]["subcore_ids"]) > 0
                for step in steps
            ),
            "evidence": "at least one step detected a Core region and Sub-core targets",
        },
        {
            "item": "feature_calculation",
            "ok": all(step["feature"]["channel_count"] == 32 for step in steps)
            and any(step["feature"]["triggered"] for step in steps),
            "evidence": "calculate(data) produced 32-channel features and trigger candidates",
        },
        {
            "item": "quiet_gate_starts_stimulation",
            "ok": any(len(step["decision"]["start_targets"]) > 0 for step in steps),
            "evidence": "scenario produced stimulation start decisions after quiet gate",
        },
        {
            "item": "stim_on_off_cycle",
            "ok": any(step["decision"]["state"] == "StimOff" and step["decision"]["stop_targets"] for step in steps),
            "evidence": "scenario reached StimOff and stopped active targets",
        },
        {
            "item": "core_threshold_safety_stop",
            "ok": any(step["decision"]["safety_stop"] for step in steps),
            "evidence": "scenario produced an immediate safety stop when Core ratio exceeded threshold",
        },
        {
            "item": "event_log_saved",
            "ok": len(events) > 0,
            "evidence": "connect, configure, start, and stop events were recorded",
        },
    ]
