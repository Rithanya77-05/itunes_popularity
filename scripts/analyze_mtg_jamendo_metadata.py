"""Generate Stage 1.1 MTG-Jamendo metadata EDA, reports, and visualizations."""

from __future__ import annotations

import argparse
from pathlib import Path

from artistpulse.data.jamendo_eda import run_stage11


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--test-result",
        default="not yet run",
        help="Exact focused pytest result to record in the protocol report.",
    )
    args = parser.parse_args()
    project_root = Path(__file__).resolve().parents[1]
    summary = run_stage11(project_root, test_result=args.test_result)
    print(
        "Stage 1.1 metadata EDA complete: "
        f"{summary['source_tracks']:,} source tracks, "
        f"{summary['source_artists']:,} artists, "
        f"{summary['designs']['A_all_selected']['tracks']:,} Design A candidates."
    )


if __name__ == "__main__":
    main()
