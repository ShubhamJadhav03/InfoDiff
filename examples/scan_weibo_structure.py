"""Scan a raw DeepHawkes-style Weibo file without retaining parsed cascades.

Usage: python -m examples.scan_weibo_structure data/raw/weibo/dataset.txt
"""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from src.data.loaders.deephawkes_weibo import parse_weibo_line


def scan(path: Path) -> dict[str, object]:
    """Count structural problems and retain a bounded sample of malformed lines.

    Records whose root is the undocumented ``"-1"`` sentinel are parsed and counted
    separately under ``unknown_root_records``; they are not malformed by that alone.
    """
    rows = 0
    bad_columns = 0
    invalid_count_values = 0
    malformed_records = 0
    malformed_samples: list[str] = []
    unknown_root_records = 0
    unknown_root_samples: list[str] = []
    path_count_differences: Counter[int] = Counter()

    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            rows += 1
            columns = line.rstrip("\r\n").split("\t")
            if len(columns) != 5:
                bad_columns += 1
                malformed_records += 1
                if len(malformed_samples) < 10:
                    malformed_samples.append(
                        f"Line {line_number}: expected 5 columns, found {len(columns)}"
                    )
                continue

            try:
                declared = int(columns[3].strip())
            except ValueError:
                invalid_count_values += 1
                malformed_records += 1
                if len(malformed_samples) < 10:
                    malformed_samples.append(
                        f"Line {line_number}: invalid integer count {columns[3]!r}"
                    )
                continue

            if declared < 0:
                invalid_count_values += 1

            path_entries = len(columns[4].split())
            path_count_differences[path_entries - declared] += 1

            try:
                cascade = parse_weibo_line(line, line_number=line_number)
            except ValueError as exc:
                malformed_records += 1
                if len(malformed_samples) < 10:
                    malformed_samples.append(str(exc))
                continue

            if cascade.root_is_unknown:
                unknown_root_records += 1
                if len(unknown_root_samples) < 10:
                    unknown_root_samples.append(
                        f"Line {line_number}: cascade {cascade.cascade_id!r} has "
                        f"root_user_id {cascade.root_user_id!r}"
                    )

    return {
        "rows": rows,
        "bad_column_count": bad_columns,
        "invalid_declared_count": invalid_count_values,
        "malformed_record_count": malformed_records,
        "malformed_record_samples": malformed_samples,
        "unknown_root_records": unknown_root_records,
        "unknown_root_samples": unknown_root_samples,
        "path_entries_minus_declared_count": dict(path_count_differences),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", type=Path)
    args = parser.parse_args()
    if not args.dataset.is_file():
        parser.error(f"Dataset file not found: {args.dataset}")
    for key, value in scan(args.dataset).items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
