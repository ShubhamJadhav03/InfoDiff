# InfoDiff — Information Diffusion Prediction Engine

InfoDiff is a research and learning project for inspecting information propagation in
social networks. The repository currently contains graph fundamentals and the initial
real-data ingestion, validation, and exploratory data analysis (EDA) utilities. It does
not yet train or evaluate a prediction model.

## Development status

- **Phase 1 — Graph fundamentals: completed.** Manual directed graph construction,
  synthetic Erdos-Renyi and Barabasi-Albert generation, topology conversion, out-degree
  ranking, and directed graph diagnostics are implemented and tested.
- **Phase 2 — Real data and EDA: in progress.** A streaming parser and validation/EDA
  helpers are integrated for the DeepHawkes-style Sina Weibo cascade format. Data
  provenance and timestamp semantics still need confirmation.
- Diffusion models, feature engineering, model training/evaluation, and an application
  are future work.

## Setup

Use Python 3.10 or later. From the repository root:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

The graph-only examples can be run with:

```bash
python -m examples.01_networkx_basics
python -m examples.02_synthetic_networks
```

## Data layout and handling

Place the locally obtained Weibo file at `data/raw/weibo/dataset.txt`:

```text
data/
├── raw/
│   └── weibo/
│       └── dataset.txt
├── interim/
└── processed/
```

The `raw`, `interim`, and `processed` directories are excluded by `.gitignore`. Raw
datasets, derived data, and the original downloaded archive must not be committed. The
data file is not included in this repository; acquire it separately and review its
distribution terms before use.

### Selected working dataset

The primary working dataset is the Sina Weibo cascade data associated with the
[DeepHawkes repository](https://github.com/CaoQi92/DeepHawkes). Its documented five-field
record consists of message ID, root user ID, publication-time text, declared count, and
whitespace-separated propagation paths. Previous inspection notes for the uploaded
archive report 119,313 Weibo records and no five-column, integer-count, or declared
count/path-entry mismatches. The raw dataset is not currently present in this checkout,
so those real-data checks have **not** been rerun as part of this integration.

Treat provenance and license/usage terms as requiring confirmation against the exact
source release. The source repository describes research-use restrictions; do not
redistribute the dataset or use it commercially without confirming permission. The
associated work is Cao et al., *DeepHawkes: Bridging the Gap between Prediction and
Understanding of Information Cascades* (CIKM 2017); verify and cite the source paper and
dataset terms for any research use.

### Parser and interpretation notes

- Publication timestamps are retained as `publish_time_raw`; no epoch, timezone, or
  timestamp-unit conversion is assumed.
- Retweet time is retained verbatim as `retweet_time_raw`. Its unit and reference point
  are unverified, so do not calculate elapsed times from it yet.
- `path_entry_count` counts every whitespace-separated path entry. The declared count is
  checked against this count, including root-only markers.
- `root_marker_count` is separate from emitted retweet events. Root-only markers do not
  produce events.
- Repeated endpoint user IDs are preserved; they are not automatically deduplicated or
  rejected.
- An event's preceding user is recorded only when the source path explicitly supplies
  that ordered sequence. These are observed path relationships, not a reconstructed
  follower graph.
- Malformed records raise a line-numbered error instead of being silently skipped.

See [docs/04_dataset_documentation.md](docs/04_dataset_documentation.md) for the working
schema, limitations, and outstanding checks.

## Phase 2 commands

Run a low-memory raw-file structure and path scan:

```bash
python -m examples.scan_weibo_structure data/raw/weibo/dataset.txt
```

Inspect parsed cascades and EDA summaries (start with a bounded sample):

```bash
python -m examples.inspect_weibo data/raw/weibo/dataset.txt --limit 100
python -m examples.inspect_weibo data/raw/weibo/dataset.txt
```

Run only the Phase 2 tests:

```bash
python -m pytest tests/test_weibo_loader.py -q
```

The EDA tables are convenience summaries, not a frozen model-ready schema. No model has
been trained or evaluated.

## Documentation

Phase 1 notes are in `docs/02_learning_notes.md` and
`docs/03_networkx_synthetic_networks.md`. Phase 2 dataset documentation and prior
real-archive inspection notes are in `docs/04_dataset_documentation.md` and
`docs/REAL_DATA_INSPECTION.md`.