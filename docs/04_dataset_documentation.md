# Phase 2 — Dataset Documentation (Working Draft)

## Selected working dataset

The primary working dataset is the Sina Weibo information cascade data associated with
the [DeepHawkes repository](https://github.com/CaoQi92/DeepHawkes). Previous inspection
notes for an uploaded archive identify `datasets/weibo/dataset.txt` with 119,313
records. The uploaded archive itself did not provide a source README, checksum, or
license file, so exact archive provenance is not independently established here.

The source repository describes research-use restrictions and requests citation of the
associated paper. Confirm the exact data release and its terms before use or
redistribution. The other archive datasets (Twitter, APS, ACM, and DBLP) are not yet
selected for experiments; their schemas and terms have not been verified.

The raw dataset is deliberately not stored in Git. Its expected local path is
`data/raw/weibo/dataset.txt`. The `data/raw/`, `data/interim/`, and `data/processed/`
directories are ignored by `.gitignore`.

## Record format

The documented record contains five tab-separated fields:

```text
<message_id>\t<root_user_id>\t<publish_time>\t<retweet_number>\t<retweets>
```

The final field consists of whitespace-separated propagation paths, for example:

```text
<user1>/<user2>/.../<userN>:<retweet_time>
```

Root-only paths such as `root_id:0` are path entries, but not retweet events. The
parser emits one event per multi-user path endpoint, retaining the supplied path order
and recording the immediately preceding user only when that relationship is explicit
in the path.

## Parser and validation behavior

- Message IDs, root-user IDs, publication-time text, declared-count text, path tokens,
  and retweet-time text are retained without normalization where represented in the
  parsed output.
- The declared count is parsed as a non-negative integer and compared with the number
  of whitespace-separated path entries, including root-only markers.
- `path_entry_count`, `root_marker_count`, and the number of emitted retweet events
  are separate quantities.
- Publication time is stored as `publish_time_raw`; no Unix epoch, timezone, or unit
  is assumed by the parser.
- `retweet_time_raw` is retained verbatim. Its unit and reference point are unverified;
  do not derive elapsed times or combine it with publication time until confirmed.
- Repeated endpoint user IDs and duplicate path records are preserved, not
  automatically rejected or deduplicated.
- A malformed record raises a line-numbered error. Blank records are also reported,
  not silently skipped.
- Every path must start with `root_user_id`, except in records whose `root_user_id` is
  `"-1"`. That value is undocumented and is treated as a possibly unknown or missing
  root sentinel, not a confirmed meaning. Such records are kept, flagged with
  `root_is_unknown`, and keep the raw `"-1"`; their multi-user paths may start with
  another user ID. Path syntax and declared counts are still validated, root-only
  markers must still be `-1:0`, and no edge is created between `"-1"` and a path's
  first observed user. See `REAL_DATA_INSPECTION.md` for the seven affected records.
- Parent/end-user relationships are taken only from consecutive user IDs in an
  observed propagation path. This is not a complete follower graph and does not
  establish unobserved social relationships.

## Emitted event schema

| Field | Meaning |
|---|---|
| `cascade_id` | Original message/cascade identifier |
| `root_user_id` | Raw root-user value: the user who posted the original message, or the undocumented sentinel `"-1"` |
| `user_id` | Endpoint user in an observed path |
| `parent_user_id` | Previous user in that same observed path |
| `retweet_time_raw` | Original time text, not yet interpreted |
| `path_depth` | Number of hops from the root in the observed path |
| `path_raw` | Original path token |

Cascade summaries additionally retain publication-time text, raw and parsed declared
count values, total path entries, root markers, parsed event count, unique endpoint
count, maximum observed path depth, and the `root_is_unknown` flag.

## Real-data inspection

Previous inspection notes reported 119,313 Weibo records, with all records having five
tab-separated fields, integer declared counts, and declared counts equal to the number
of path entries. A full rerun on the local `data/raw/weibo/dataset.txt` on 2026-12-05
reproduced these figures and found 0 malformed records and 7 unknown-root records
(`root_user_id == "-1"`). Details, including the local file's SHA-256, are in
`REAL_DATA_INSPECTION.md`.

Further open data questions:

- Confirm exact archive source/version, retrieval date, checksum, citation, and usage
  terms.
- Verify publication-time representation and retweet-time units/reference point against
  the exact release and its preprocessing code.
- Determine what `root_user_id = "-1"` means, and whether the shared first path user
  in those records is the original poster.
- Investigate repeated endpoints and determine what the declared count means
  semantically before selecting a prediction target.
- Validate duplicate cascade IDs, user identifiers, path structure, and temporal ranges
  on the local raw file.
- Verify source terms and schemas before selecting any non-Weibo dataset.

## Limitations for downstream experiments

The cascade paths describe observed diffusion sequences, not a complete follower graph.
The data is historical and should not be treated as representative of current platform
behavior. Any future temporal prediction task must use chronological splits and
features available at the prediction cutoff. No model-ready target, feature set, or
train/validation/test split is defined yet.

## Citation to verify

Cao, Q., Shen, H., Cen, K., Ouyang, W., & Cheng, X. (2017). *DeepHawkes: Bridging the
Gap between Prediction and Understanding of Information Cascades*. Proceedings of
CIKM 2017. Verify the citation and applicable dataset terms against the authoritative
source before research use.
