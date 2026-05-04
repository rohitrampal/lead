#!/usr/bin/env python3
"""
Convert a JSON file to a single-line JSON file.

The input file is never modified. Output is written next to the input as:
  <name>.oneline.json

Example:
  python scripts/json_to_oneline.py path/to/service-account.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def build_output_path(input_path: Path, suffix: str) -> Path:
    stem = input_path.stem
    return input_path.with_name(f"{stem}.{suffix}.json")


def main() -> int:
    parser = argparse.ArgumentParser(description="Write minified one-line JSON next to the original file.")
    parser.add_argument("input", type=Path, help="Path to the source JSON file")
    parser.add_argument(
        "--suffix",
        default="oneline",
        help="Suffix inserted before .json (default: oneline -> name.oneline.json)",
    )
    args = parser.parse_args()

    input_path: Path = args.input
    if not input_path.is_file():
        print(f"error: not a file: {input_path}", file=sys.stderr)
        return 2

    try:
        text = input_path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read {input_path}: {exc}", file=sys.stderr)
        return 2

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        print(f"error: invalid JSON in {input_path}: {exc}", file=sys.stderr)
        return 3

    output_path = build_output_path(input_path, args.suffix)
    if output_path == input_path:
        print("error: output path equals input path; refusing to overwrite", file=sys.stderr)
        return 4

    one_line = json.dumps(data, ensure_ascii=False, separators=(",", ":"))

    try:
        output_path.write_text(one_line + "\n", encoding="utf-8", newline="\n")
    except OSError as exc:
        print(f"error: cannot write {output_path}: {exc}", file=sys.stderr)
        return 2

    print(str(output_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
