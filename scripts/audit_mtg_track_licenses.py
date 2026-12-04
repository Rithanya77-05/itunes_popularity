"""Create a conservative MTG-Jamendo track-rights register and audit reports."""

from __future__ import annotations

import argparse
from pathlib import Path

from artistpulse.data.jamendo_license_audit import run_stage12


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--test-result",
        required=True,
        help="Exact focused pytest result to record in the Stage 1.2 reports.",
    )
    args = parser.parse_args()
    project_root = Path(__file__).resolve().parents[1]
    summary = run_stage12(project_root, args.test_result)
    print(
        "Stage 1.2 metadata rights audit complete: "
        f"{summary['candidate_tracks']:,} candidates; "
        f"{summary['verified_eligible_tracks']:,} individually verified eligible tracks."
    )
    print(f"Register: {summary['register_path']}")
    for path in summary["report_paths"]:
        print(f"Report: {path}")


if __name__ == "__main__":
    main()
