"""Inspect a sample or full dataset using the Phase 2 parser and EDA helpers.

Usage: python -m examples.inspect_weibo data/raw/weibo/dataset.txt --limit 100
"""

from __future__ import annotations

import argparse
from pathlib import Path

from src.data.eda import cascades_to_dataframe, events_to_dataframe, numeric_overview
from src.data.loaders.deephawkes_weibo import iter_weibo_cascades
from src.data.validation import validate_cascades


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", type=Path, help="Path to the raw dataset.txt")
    parser.add_argument(
        "--limit", type=int, default=None, help="Optional number of physical lines to inspect"
    )
    args = parser.parse_args()
    if args.limit is not None and args.limit < 0:
        parser.error("--limit must be non-negative")

    cascades = list(iter_weibo_cascades(args.dataset, max_lines=args.limit))
    cascade_df = cascades_to_dataframe(cascades)
    event_df = events_to_dataframe(cascades)
    issues = validate_cascades(cascades)

    print("=== Dataset overview ===")
    print(f"Cascades loaded: {len(cascade_df):,}")
    print(f"Retweet path endpoints parsed: {len(event_df):,}")
    print(f"Validation issues reported: {len(issues):,}")
    unknown_roots = [cascade for cascade in cascades if cascade.root_is_unknown]
    print(f"Unknown-root (root_user_id == '-1') cascades: {len(unknown_roots):,}")
    print("\n=== Cascade summary (first 5 rows) ===")
    print(cascade_df.head().to_string(index=False))
    print("\n=== Numeric overview ===")
    print(numeric_overview(cascade_df).to_string())

    if issues:
        print("\n=== First 10 validation issues ===")
        for issue in issues[:10]:
            print(f"[{issue.code}] cascade={issue.cascade_id}: {issue.message}")


if __name__ == "__main__":
    main()
