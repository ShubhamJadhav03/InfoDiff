"""Reader for the DeepHawkes-style Sina Weibo cascade format.

Records contain five tab-separated fields:
    message_id, root_user_id, publish_time, retweet_number, retweets

The final field contains whitespace-separated paths such as
``user_a/user_b/user_c:retweet_time``. Publication and retweet times remain raw
strings because their timestamp conventions have not been independently verified.

A small number of real records carry ``root_user_id == "-1"`` while their
multi-user paths begin with another user ID. The DeepHawkes documentation does not
define this value, so it is treated only as a possibly unknown or missing root
sentinel: the raw value is preserved, root-prefix checks are relaxed for those
records' multi-user paths, and no edge is invented between the sentinel and the
first observed user of a path.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, TextIO

#: Raw ``root_user_id`` value whose meaning is undocumented; treated as a possibly
#: unknown or missing root, never as a confirmed semantic fact.
UNKNOWN_ROOT_SENTINEL = "-1"


@dataclass(frozen=True, slots=True)
class RetweetEvent:
    """One path endpoint and its immediately preceding user in the source path."""

    cascade_id: str
    root_user_id: str
    user_id: str
    parent_user_id: str
    retweet_time_raw: str
    path_depth: int
    path_raw: str


@dataclass(frozen=True, slots=True)
class WeiboCascade:
    """One original post and its observed retweet paths."""

    cascade_id: str
    root_user_id: str
    publish_time_raw: str
    declared_retweet_count: int
    declared_retweet_count_raw: str
    path_entry_count: int
    root_marker_count: int
    events: tuple[RetweetEvent, ...]
    root_is_unknown: bool = False


def _parse_non_negative_int(value: str, field_name: str, line_number: int) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"Line {line_number}: {field_name} must be an integer; got {value!r}"
        ) from exc
    if parsed < 0:
        raise ValueError(
            f"Line {line_number}: {field_name} must be non-negative; got {parsed}"
        )
    return parsed


def parse_weibo_line(line: str, line_number: int = 1) -> WeiboCascade:
    """Parse one record without interpreting either timestamp convention.

    Each multi-user path yields one event for its endpoint. The immediately
    preceding user is included as ``parent_user_id`` only because that ordering
    is explicit in the observed path. Root-only markers count as path entries
    but are not retweet events. Repeated endpoint records are retained.

    When ``root_user_id`` equals :data:`UNKNOWN_ROOT_SENTINEL`, multi-user paths
    are not required to start with it, and the cascade is flagged with
    ``root_is_unknown``. Path syntax is still validated, root-only markers must
    still equal the raw root value, and no event links the sentinel to a path's
    first observed user.
    """
    if not isinstance(line, str):
        raise TypeError("line must be a string")
    record = line.rstrip("\r\n")
    if not record.strip():
        raise ValueError(f"Line {line_number}: blank records are not valid")

    columns = record.split("\t")
    if len(columns) != 5:
        raise ValueError(
            f"Line {line_number}: expected 5 tab-separated columns, found {len(columns)}"
        )

    cascade_id, root_user_id, publish_time_raw, count_raw, retweets_raw = columns
    if not cascade_id.strip() or not root_user_id.strip():
        raise ValueError(f"Line {line_number}: cascade_id and root_user_id are required")
    if not publish_time_raw.strip():
        raise ValueError(f"Line {line_number}: publish_time is required")

    root_is_unknown = root_user_id == UNKNOWN_ROOT_SENTINEL
    declared_count = _parse_non_negative_int(
        count_raw.strip(), "retweet_number", line_number
    )

    events: list[RetweetEvent] = []
    path_tokens = retweets_raw.split()
    root_marker_count = 0
    for path_token in path_tokens:
        path_part, separator, retweet_time_raw = path_token.rpartition(":")
        if not separator or not path_part or not retweet_time_raw:
            raise ValueError(
                f"Line {line_number}: malformed retweet path token {path_token!r}; "
                "expected user/user:time"
            )

        path_users = path_part.split("/")
        if any(not user_id for user_id in path_users):
            raise ValueError(
                f"Line {line_number}: empty user ID in path {path_token!r}"
            )
        # Root-only markers must always equal the raw root value. Multi-user paths
        # must start with the root unless the root is the unknown sentinel.
        requires_root_prefix = len(path_users) == 1 or not root_is_unknown
        if requires_root_prefix and path_users[0] != root_user_id:
            raise ValueError(
                f"Line {line_number}: path {path_token!r} starts with "
                f"{path_users[0]!r}, but root_user_id is {root_user_id!r}"
            )

        if len(path_users) == 1:
            root_marker_count += 1
            continue

        events.append(
            RetweetEvent(
                cascade_id=cascade_id,
                root_user_id=root_user_id,
                user_id=path_users[-1],
                parent_user_id=path_users[-2],
                retweet_time_raw=retweet_time_raw,
                path_depth=len(path_users) - 1,
                path_raw=path_token,
            )
        )

    return WeiboCascade(
        cascade_id=cascade_id,
        root_user_id=root_user_id,
        publish_time_raw=publish_time_raw,
        declared_retweet_count=declared_count,
        declared_retweet_count_raw=count_raw,
        path_entry_count=len(path_tokens),
        root_marker_count=root_marker_count,
        events=tuple(events),
        root_is_unknown=root_is_unknown,
    )


def iter_weibo_cascades(
    file_path: str | Path,
    *,
    encoding: str = "utf-8",
    max_lines: int | None = None,
) -> Iterator[WeiboCascade]:
    """Stream records, raising a line-numbered error for every malformed line."""
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Dataset file not found: {path}")
    if max_lines is not None and (
        not isinstance(max_lines, int) or isinstance(max_lines, bool) or max_lines < 0
    ):
        raise ValueError("max_lines must be None or a non-negative integer")

    with path.open("r", encoding=encoding) as handle:
        for line_number, line in enumerate(handle, start=1):
            if max_lines is not None and line_number > max_lines:
                break
            yield parse_weibo_line(line, line_number=line_number)


def open_text_file(file_path: str | Path, encoding: str = "utf-8") -> TextIO:
    """Open a text dataset file for callers that need direct file access."""
    return Path(file_path).open("r", encoding=encoding)
