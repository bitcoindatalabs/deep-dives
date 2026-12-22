#!/usr/bin/env python3
"""Rebuild data/processed/*.json from a local checkout of the companion paper repository.

Usage:
    python3 run.py --paper-repo /path/to/paper-repo

The full econometric pipeline, raw snapshot parser, and hidden-name replay code will be
published alongside the forthcoming comparative paper (shrincs.review + ecdsa.fail).
"""
import argparse
import subprocess
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--paper-repo",
        type=Path,
        required=True,
        help="Path to a local checkout of the companion paper repository.",
    )
    args = parser.parse_args()
    exporter = args.paper_repo / "src" / "export_deep_dive.py"
    if not exporter.exists():
        sys.exit(
            f"Exporter not found at {exporter}. "
            "The full replication repository will be published alongside the forthcoming paper."
        )
    subprocess.run([sys.executable, str(exporter)], check=True)


if __name__ == "__main__":
    main()
