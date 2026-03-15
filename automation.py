from __future__ import annotations

import argparse
import os
from screening_engine import process_applications_csv


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Process application CSV and generate screening output CSV."
    )
    parser.add_argument(
        "--input",
        default="sample_applications.csv",
        help="Path to input CSV with raw applications",
    )
    parser.add_argument(
        "--output",
        default="screening_output.csv",
        help="Path to output CSV with AI screening results",
    )
    args = parser.parse_args()

    if not os.path.exists(args.input):
        raise FileNotFoundError(
            f"Input file not found: {args.input}. Create it or use --input with a valid path."
        )

    processed = process_applications_csv(args.input, args.output)
    print(f"Processed {processed} application(s).")
    print(f"Output written to: {args.output}")


if __name__ == "__main__":
    main()
