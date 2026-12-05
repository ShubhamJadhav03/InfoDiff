"""Basic EDA tables for parsed Weibo cascades."""

from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

from .loaders.deephawkes_weibo import WeiboCascade


def cascades_to_dataframe(cascades: Iterable[WeiboCascade]) -> pd.DataFrame:
    """Create one summary row per cascade, retaining raw publication time."""
    rows: list[dict[str, object]] = []
    for cascade in cascades:
        rows.append(
            {
                "cascade_id": cascade.cascade_id,
                "root_user_id": cascade.root_user_id,
                "root_is_unknown": cascade.root_is_unknown,
                "publish_time_raw": cascade.publish_time_raw,
                "declared_retweet_count": cascade.declared_retweet_count,
                "path_entry_count": cascade.path_entry_count,
                "root_marker_count": cascade.root_marker_count,
                "parsed_retweet_events": len(cascade.events),
                "unique_retweeting_users": len({event.user_id for event in cascade.events}),
                "max_path_depth": max(
                    (event.path_depth for event in cascade.events), default=0
                ),
            }
        )
    return pd.DataFrame(rows)


def events_to_dataframe(cascades: Iterable[WeiboCascade]) -> pd.DataFrame:
    """Create one row per retweet endpoint and preserve its raw path/time."""
    rows: list[dict[str, object]] = []
    for cascade in cascades:
        for event in cascade.events:
            rows.append(
                {
                    "cascade_id": event.cascade_id,
                    "root_user_id": event.root_user_id,
                    "user_id": event.user_id,
                    "parent_user_id": event.parent_user_id,
                    "retweet_time_raw": event.retweet_time_raw,
                    "path_depth": event.path_depth,
                    "path_raw": event.path_raw,
                }
            )
    return pd.DataFrame(rows)


def numeric_overview(cascade_df: pd.DataFrame) -> pd.DataFrame:
    """Return descriptive statistics for available numeric cascade columns."""
    columns = [
        column
        for column in (
            "declared_retweet_count",
            "path_entry_count",
            "root_marker_count",
            "parsed_retweet_events",
            "unique_retweeting_users",
            "max_path_depth",
        )
        if column in cascade_df.columns
    ]
    if not columns:
        return pd.DataFrame()
    return cascade_df[columns].describe().transpose()
