from pathlib import Path

import pandas as pd
import pytest

from examples.scan_weibo_structure import scan
from src.data.eda import cascades_to_dataframe, events_to_dataframe, numeric_overview
from src.data.loaders.deephawkes_weibo import (
    iter_weibo_cascades,
    parse_weibo_line,
)
from src.data.validation import validate_cascade


def test_parses_root_marker_and_two_observed_path_events():
    cascade = parse_weibo_line("42\t10\t1464710400\t3\t10:0 10/21:22032 10/21/33:22500")

    assert cascade.cascade_id == "42"
    assert cascade.root_user_id == "10"
    assert cascade.publish_time_raw == "1464710400"
    assert cascade.declared_retweet_count == 3
    assert cascade.declared_retweet_count_raw == "3"
    assert cascade.path_entry_count == 3
    assert cascade.root_marker_count == 1
    assert len(cascade.events) == 2
    first, second = cascade.events
    assert (first.user_id, first.parent_user_id, first.path_depth) == ("21", "10", 1)
    assert first.retweet_time_raw == "22032"
    assert (second.user_id, second.parent_user_id, second.path_depth) == ("33", "21", 2)
    assert second.retweet_time_raw == "22500"


def test_timestamp_fields_are_preserved_without_interpreting_conventions():
    cascade = parse_weibo_line("42\t10\tunverified-time\t1\t10/21:relative-or-absolute")

    assert cascade.publish_time_raw == "unverified-time"
    assert cascade.events[0].retweet_time_raw == "relative-or-absolute"


@pytest.mark.parametrize(
    ("line", "message"),
    [
        ("42\t10\t1464710400\t2", "expected 5"),
        ("42\t10\t1464710400\t1\t99/21:22032", "starts with"),
        ("42\t10\t1464710400\t1\t10//21:22032", "empty user ID"),
        ("42\t10\t1464710400\t1\t10/21:", "malformed retweet path"),
        ("", "blank records"),
        ("42\t10\t1464710400\tnot-a-count\t", "must be an integer"),
        ("42\t10\t1464710400\t-1\t", "must be non-negative"),
    ],
)
def test_reports_malformed_records(line, message):
    with pytest.raises(ValueError, match=message):
        parse_weibo_line(line, line_number=12)


def test_blank_line_in_file_is_reported_with_its_line_number(tmp_path):
    dataset = tmp_path / "dataset.txt"
    dataset.write_text("42\t10\t1464710400\t0\t\n\n", encoding="utf-8")

    cascades = iter_weibo_cascades(dataset)
    next(cascades)
    with pytest.raises(ValueError, match="Line 2: blank records"):
        next(cascades)


def test_empty_retweets_and_root_only_marker_are_not_events():
    empty = parse_weibo_line("42\t10\t1464710400\t0\t")
    root_only = parse_weibo_line("42\t10\t1464710400\t1\t10:0")

    assert empty.events == ()
    assert empty.path_entry_count == 0
    assert root_only.root_marker_count == 1
    assert root_only.path_entry_count == 1
    assert root_only.events == ()
    assert validate_cascade(root_only) == []


def test_duplicate_endpoints_and_order_are_preserved():
    cascade = parse_weibo_line(
        "42\t10\t1464710400\t3\t10:0 10/21:22032 10/21:22500"
    )

    assert [event.user_id for event in cascade.events] == ["21", "21"]
    assert [event.retweet_time_raw for event in cascade.events] == ["22032", "22500"]
    assert validate_cascade(cascade) == []


def test_declared_count_compares_with_all_path_entries_including_root_marker():
    cascade = parse_weibo_line("42\t10\t1464710400\t9\t10:0 10/21:22032")
    issues = validate_cascade(cascade)

    assert [issue.code for issue in issues] == ["path_entry_count_mismatch"]
    assert "2 whitespace-separated path entries" in issues[0].message


def test_eda_summaries_work_on_constructed_sample():
    cascades = [
        parse_weibo_line("42\t10\t1464710400\t2\t10:0 10/21:22032"),
        parse_weibo_line("43\t11\tunknown\t0\t"),
    ]

    cascade_df = cascades_to_dataframe(cascades)
    event_df = events_to_dataframe(cascades)
    overview = numeric_overview(cascade_df)

    assert isinstance(cascade_df, pd.DataFrame)
    assert cascade_df["publish_time_raw"].tolist() == ["1464710400", "unknown"]
    assert cascade_df["path_entry_count"].tolist() == [2, 0]
    assert len(event_df) == 1
    assert event_df.loc[0, "parent_user_id"] == "10"
    assert "max_path_depth" in overview.index


def test_raw_scanner_reports_structure_and_path_problems(tmp_path: Path):
    dataset = tmp_path / "dataset.txt"
    dataset.write_text(
        "42\t10\t1464710400\t2\t10:0 10/21:22032\n"
        "broken\trow\n"
        "43\t11\t1464710400\t0\t99/21:22032\n",
        encoding="utf-8",
    )

    result = scan(dataset)

    assert result["rows"] == 3
    assert result["bad_column_count"] == 1
    assert result["malformed_record_count"] == 2
    assert result["path_entries_minus_declared_count"] == {0: 1, 1: 1}
    assert any("Line 3" in sample for sample in result["malformed_record_samples"])


def test_raw_scanner_counts_negative_declared_count_once(tmp_path: Path):
    dataset = tmp_path / "dataset.txt"
    dataset.write_text("42\t10\t1464710400\t-1\t\n", encoding="utf-8")

    result = scan(dataset)

    assert result["invalid_declared_count"] == 1
    assert result["malformed_record_count"] == 1


# --- Unknown-root ("-1") records -------------------------------------------------
# Modelled on the seven real records whose root_user_id is "-1" while their
# multi-user paths start with another user ID and include the "-1:0" root marker.

UNKNOWN_ROOT_LINE = "87919\t-1\t1464778803\t3\t-1:0 1393978/5360271:17899 1393978/5360271/77:17950"


def test_unknown_root_record_is_preserved_with_raw_root_value():
    cascade = parse_weibo_line(UNKNOWN_ROOT_LINE)

    assert cascade.root_is_unknown is True
    assert cascade.root_user_id == "-1"
    assert cascade.cascade_id == "87919"
    assert cascade.declared_retweet_count == 3
    assert cascade.path_entry_count == 3
    assert cascade.root_marker_count == 1
    assert all(event.root_user_id == "-1" for event in cascade.events)
    assert validate_cascade(cascade) == []


def test_unknown_root_does_not_fabricate_edge_to_first_observed_user():
    cascade = parse_weibo_line(UNKNOWN_ROOT_LINE)

    edges = [(event.parent_user_id, event.user_id) for event in cascade.events]
    assert edges == [("1393978", "5360271"), ("5360271", "77")]
    assert all(event.parent_user_id != "-1" for event in cascade.events)
    assert all(event.user_id != "1393978" for event in cascade.events)
    assert [event.path_depth for event in cascade.events] == [1, 2]


def test_known_root_records_are_not_flagged_unknown():
    cascade = parse_weibo_line("42\t10\t1464710400\t2\t10:0 10/21:22032")

    assert cascade.root_is_unknown is False


@pytest.mark.parametrize(
    ("line", "message"),
    [
        ("1\t-1\t1464778803\t2\t-1:0 5/6:", "malformed retweet path"),
        ("1\t-1\t1464778803\t2\t-1:0 5//6:10", "empty user ID"),
        ("1\t-1\t1464778803\t2\t-1:0 5/6", "malformed retweet path"),
        ("1\t-1\t1464778803\t2\t-1:0 99:0", "starts with"),
        ("1\t-1\t1464778803\tx\t-1:0 5/6:10", "must be an integer"),
    ],
)
def test_unknown_root_records_still_validate_path_syntax(line, message):
    with pytest.raises(ValueError, match=message):
        parse_weibo_line(line, line_number=7)


def test_unknown_root_declared_count_mismatch_is_still_reported():
    cascade = parse_weibo_line("1\t-1\t1464778803\t5\t-1:0 5/6:10")
    issues = validate_cascade(cascade)

    assert [issue.code for issue in issues] == ["path_entry_count_mismatch"]


@pytest.mark.parametrize("root", ["1", "-2", " -1", "-1 "])
def test_root_prefix_remains_strict_for_non_sentinel_roots(root):
    with pytest.raises(ValueError, match="starts with"):
        parse_weibo_line(f"1\t{root}\t1464778803\t1\t5/6:10")


def test_eda_exposes_unknown_root_flag():
    cascades = [
        parse_weibo_line(UNKNOWN_ROOT_LINE),
        parse_weibo_line("42\t10\t1464710400\t2\t10:0 10/21:22032"),
    ]

    cascade_df = cascades_to_dataframe(cascades)

    assert cascade_df["root_is_unknown"].tolist() == [True, False]
    assert cascade_df["root_user_id"].tolist() == ["-1", "10"]


def test_raw_scanner_counts_unknown_roots_separately_from_malformed(tmp_path: Path):
    dataset = tmp_path / "dataset.txt"
    dataset.write_text(
        "42\t10\t1464710400\t2\t10:0 10/21:22032\n"
        f"{UNKNOWN_ROOT_LINE}\n"
        "43\t11\t1464710400\t1\t99/21:22032\n",
        encoding="utf-8",
    )

    result = scan(dataset)

    assert result["rows"] == 3
    assert result["malformed_record_count"] == 1
    assert result["unknown_root_records"] == 1
    assert result["unknown_root_samples"] == ["Line 2: cascade '87919' has root_user_id '-1'"]
    assert any("Line 3" in sample for sample in result["malformed_record_samples"])
    assert not any("Line 2" in sample for sample in result["malformed_record_samples"])
