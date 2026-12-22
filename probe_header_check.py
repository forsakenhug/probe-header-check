"""Verify CSV axis and probe labels before launching a golden-data comparison."""
import argparse
import csv
import json
import sys
from pathlib import Path

MAX = 65_536


def read_header(path):
    with path.open("rb") as file:
        raw = file.readline(MAX + 1)
    if not raw or len(raw) > MAX:
        raise ValueError("expected a nonempty CSV header line of at most 64 KiB")
    header, = csv.reader([raw.decode("utf-8-sig")], strict=True)
    if not header or any(not name.strip() for name in header):
        raise ValueError("empty column name")
    if len(header) != len(set(header)):
        raise ValueError("duplicate column name")
    return header


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("golden_csv", type=Path)
    p.add_argument("--axis", default="time_s")
    p.add_argument("--probe", action="append", required=True, help="Repeat for each probe; order matters.")
    args = p.parse_args()
    expected = [args.axis, *args.probe]
    if any(not s.strip() for s in expected) or len(set(expected)) != len(expected):
        p.error("expected labels must be nonblank and unique")
    try:
        actual = read_header(args.golden_csv)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    report = {
        "matches": actual == expected,
        "expected": expected,
        "actual": actual,
        "missing": [name for name in expected if name not in actual],
        "unexpected": [name for name in actual if name not in expected],
    }
    print(json.dumps(report, ensure_ascii=True, indent=2))
    return int(actual != expected)


if __name__ == "__main__":
    sys.exit(main())
