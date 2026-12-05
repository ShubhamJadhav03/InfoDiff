# Real-Data Inspection Notes

This file records two things: notes from an earlier inspection of the uploaded datasets
archive (reproduced from the supplied Phase 2 package), and the results of a full Weibo
scan rerun in this repository checkout on 2026-12-05. Phase 2 is still in progress; these
notes do not mark it complete.

## Archive contents reported by the prior inspection

The archive was reported to contain:

- `datasets/weibo/dataset.txt`: 119,313 lines
- `datasets/twitter/dataset.txt`: 88,440 lines
- `datasets/aps/dataset.txt`: 616,316 lines
- `datasets/acm/dataset.txt`: 681,015 lines
- `datasets/dblp/dataset.txt`: 9,474 lines

Only Weibo was selected for preliminary examination, and only Weibo has been rerun here.
The other datasets' line counts, schemas, provenance, and usage terms remain unverified.
The archive is not included in this repository and must not be added to Git.

## Weibo checks previously reported

The supplied notes reported the following checks on `datasets/weibo/dataset.txt`:

- 119,313 records.
- Zero records with a column count other than five tab-separated fields.
- Zero invalid integer values in the declared-count field.
- Zero mismatches between the declared count and whitespace-separated path-entry count
  over all rows.
- The first 1,000 records were parsed; the notes report 213,402 retweet path endpoints
  and repeated endpoint IDs in 510 cascades.

All of these figures were reproduced by the rerun below.

## Rerun in this checkout (2026-12-05)

### Local file

- Path: `data/raw/weibo/dataset.txt` (ignored by Git through the `data/raw/` rule in
  `.gitignore`; not modified by any check below).
- Size: 480,394,704 bytes.
- SHA-256 of this local copy:
  `4e429a0da839c1e5161ddbf3c8b1dbe82b32722082bf65553016f93782cc4eea`.
  This identifies the copy that was inspected. It has not been compared with any
  published checksum from the original source.

### Structural scan

Command:

```bash
python -m examples.scan_weibo_structure data/raw/weibo/dataset.txt
```

Results:

| Check | Result |
|---|---|
| Records | 119,313 |
| Records without exactly five tab-separated columns | 0 |
| Invalid declared counts (non-integer or negative) | 0 |
| Path-entry count minus declared count | 0 for all 119,313 records |
| Malformed records | 0 |
| Unknown-root records (`root_user_id == "-1"`) | 7 |

All 119,313 records parse with `iter_weibo_cascades`, giving 20,642,990 retweet path
endpoints across the full file. 56,454 cascades contain at least one repeated endpoint
user ID. For the first 1,000 records the parser gives 213,402 endpoints and 510 cascades
with repeated endpoints, matching the prior notes.

### Unknown-root records

Before the parser change, the scan reported these 7 records as malformed because their
`root_user_id` is `"-1"` while their multi-user paths begin with another user ID. Each
also contains the root marker `-1:0`.

| Line / cascade | Declared count | Path entries | `-1:0` markers | Endpoints | Max path depth | First user of every multi-user path |
|---|---|---|---|---|---|---|
| 87919 | 35 | 35 | 1 | 34 | 2 | 1393978 |
| 87962 | 220 | 220 | 1 | 219 | 2 | 43587 |
| 87997 | 66 | 66 | 1 | 65 | 2 | 1140252 |
| 88004 | 77 | 77 | 1 | 76 | 2 | 5365204 |
| 88035 | 193 | 193 | 1 | 192 | 2 | 2539344 |
| 88065 | 252 | 252 | 1 | 251 | 2 | 3612812 |
| 88066 | 13 | 13 | 1 | 12 | 1 | 1440844 |

All seven share the publish-time value `1464778803`. None of them has a declared-count
mismatch.

The official DeepHawkes documentation does not explain `root_user_id = "-1"`. It is
treated as a possibly unknown or missing root sentinel, not as a confirmed meaning. In
particular, the shared first user of each record's paths is **not** assumed to be the
original poster. The current handling is:

- All seven records are kept, and the raw `root_user_id` value `"-1"` is preserved on the
  cascade and on every event.
- Each such cascade is flagged with `root_is_unknown = True`, and the scanner counts them
  under `unknown_root_records` instead of `malformed_record_count`.
- Multi-user paths in these records are not required to start with `"-1"`. Root-only
  markers must still equal the raw root value (`-1:0`).
- No event links `"-1"` to the first user of a path. Parent/child pairs come only from
  adjacent users written in a path.
- Path syntax and the declared path-entry count are still validated for these records.
- Records with any other root ID keep strict root-prefix validation.

Separately, 14 path tokens in records with a normal root contain `-1` as a user ID in a
non-initial position. These pass the normal checks, and their handling is unchanged.

### Commands for further inspection

```bash
python -m examples.scan_weibo_structure data/raw/weibo/dataset.txt
python -m examples.inspect_weibo data/raw/weibo/dataset.txt --limit 100
python -m examples.inspect_weibo data/raw/weibo/dataset.txt
```

The parser leaves publication-time and retweet-time conventions uninterpreted.

## Still unverified

- Exact source URL/version, an authoritative archive checksum, retrieval date, and
  license/usage terms.
- Publication timestamp convention and retweet-time units/reference point.
- Meaning of `root_user_id = "-1"`, and whether the shared first path user in those
  records is the original poster.
- Meaning of repeated endpoint IDs and exact semantics of the declared count.
- Line counts, full schemas, and usage terms for Twitter, APS, ACM, and DBLP.
