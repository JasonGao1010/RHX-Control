#!/usr/bin/env python3

import argparse
from pathlib import Path

from brainstim_api import (
    controller_from_config,
    default_demo_config,
    load_demo_config,
    protocols_from_config,
    scenario_from_config,
)


def ids(values):
    return ",".join(values) if values else "-"


def target_ids(targets):
    return ",".join(f"{target.electrode_id}({target.protocol_label})" for target in targets) if targets else "-"


def parse_args():
    parser = argparse.ArgumentParser(description="Run the software-only BrainStim closed-loop demo.")
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="JSON config for protocol placeholders, timing, and scenario steps.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    config = load_demo_config(args.config) if args.config else default_demo_config()
    controller = controller_from_config(config)
    protocol_a, protocol_b = protocols_from_config(config)

    print(controller.connect())
    print(controller.configure_stim(protocol_a, protocol_b))
    print(controller.start())

    for step in scenario_from_config(config):
        samples = controller.read_data(step.pattern, step.ratios)
        feature = controller.calculate(samples)
        region = feature["region"]
        decision = controller.update(step.time_seconds, samples, region)
        controller.apply_decision(decision)

        if region.detected:
            region_text = f"core={ids(region.core_ids)} subcore={ids(region.subcore_ids)}"
        else:
            region_text = "core=- subcore=-"

        print(
            f"t={step.time_seconds:.0f}s pattern={step.pattern} state={decision.state} "
            f"quiet={'yes' if decision.quiet else 'no'} "
            f"safety_stop={'yes' if decision.safety_stop else 'no'} "
            f"start={target_ids(decision.start_targets)} "
            f"stop={ids(decision.stop_targets)} {region_text}"
        )

    print("events:")
    for event in controller.events:
        print(f"  {event}")


if __name__ == "__main__":
    main()
