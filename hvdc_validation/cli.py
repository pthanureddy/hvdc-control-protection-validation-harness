from __future__ import annotations

import argparse
from pathlib import Path

from .governance import build_verification_matrix, load_requirement_register
from .validation import run_validation_suite, write_reports


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run HVDC control/protection validation scenarios.")
    parser.add_argument("--out-dir", default="reports", help="Directory for JSON and Markdown reports.")
    parser.add_argument(
        "--requirements",
        type=Path,
        help="Optional CSV requirement register; defaults to the packaged portfolio register.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    register = load_requirement_register(args.requirements)
    summary = run_validation_suite()
    write_reports(summary, Path(args.out_dir), register)
    matrix = build_verification_matrix(register, summary)
    passed = sum(row.verification_status == "PASS" for row in matrix)
    failed = sum(row.verification_status == "FAIL" for row in matrix)
    not_run = sum(row.verification_status == "NOT_RUN" for row in matrix)
    print(f"Total requirements: {len(matrix)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Not run: {not_run}")
    print(f"Traceability records: {len(register)}")
    print(f"Reports written to {args.out_dir}")
    if failed or not_run:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
