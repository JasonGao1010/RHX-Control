#!/usr/bin/env python3

import argparse
from pathlib import Path

from brainstim_acceptance import run_software_acceptance, write_acceptance_report
from brainstim_api import load_demo_config


ROOT = Path(__file__).resolve().parents[1]


def parse_args():
    parser = argparse.ArgumentParser(description="Generate a software-only BrainStim acceptance report.")
    parser.add_argument(
        "--config",
        type=Path,
        default=ROOT / "config" / "software_demo_config.json",
        help="JSON config for protocol placeholders, timing, and scenario steps.",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=ROOT / "build" / "software_acceptance_report.json",
        help="Output JSON report path.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Write the report without printing the summary.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    config = load_demo_config(args.config)
    report = run_software_acceptance(config)
    output_path = write_acceptance_report(report, args.report)

    if not args.quiet:
        summary = report["summary"]
        status = "PASS" if report["software_acceptance_passed"] else "FAIL"
        print(f"software_acceptance={status}")
        print(f"report={output_path}")
        print("hardware_output=disabled")
        print(
            "steps={step_count} detected_regions={detected_region_steps} "
            "starts={start_event_count} stops={stop_event_count} "
            "safety_stops={safety_stop_steps}".format(**summary)
        )

    return 0 if report["software_acceptance_passed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
