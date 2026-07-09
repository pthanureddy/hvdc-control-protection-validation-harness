from __future__ import annotations

import argparse
from pathlib import Path

from .validation import run_validation_suite, write_reports


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run HVDC control/protection validation scenarios.")
    parser.add_argument("--out-dir", default="reports", help="Directory for JSON and Markdown reports.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    summary = run_validation_suite()
    write_reports(summary, Path(args.out_dir))
    print(f"Total requirements: {summary.total_requirements}")
    print(f"Passed: {summary.passed_requirements}")
    print(f"Failed: {summary.failed_requirements}")
    print(f"Reports written to {args.out_dir}")
    if summary.failed_requirements:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

