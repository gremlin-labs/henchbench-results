# HenchBench Published Runs

This archive stores each benchmark campaign in its own self-contained, immutable directory under `results/<YYYY-MM-DD>-<hardware>-<tag>/` and indexes every published run in [`runs.json`](runs.json).

## Run Index

| Run ID | Date | Suite | Hardware | Models | Scenarios | Runs/Sc | Reasoning | Timeout | #1 Overall | #1 <= 6 GB | Artifacts |
|---|---|---|---|---:|---:|---:|---|---:|---|---|---|
| [`2026-12-11-m3max-20models`](2026-12-11-m3max-20models/) *(latest)* | 2026-12-11 | `henchbench-v1` | Apple M3 Max (128 GB) | 20 | 26 | 1 | `auto` (catalog) | 180s | `inkling-2-mini-mlx-8bit` (**97.7**) | `granite-4.2-8b-mlx-4bit` (**95.6**) | [Leaderboard](2026-12-11-m3max-20models/leaderboard.md) · [Analysis](2026-12-11-m3max-20models/ANALYSIS.md) · [Provenance](2026-12-11-m3max-20models/model-provenance.csv) · [Matrix](2026-12-11-m3max-20models/scenario-matrix.csv) |

## Directory Contract Per Run

Every directory under `results/<run-id>/` follows the same layout so scripts and external researchers can compare across dates, hardware tiers, engine builds, and suite versions:

```text
results/<run-id>/
├── run-metadata.json       # Hardware, OS, engine commit, timeout, suite version
├── summary.json            # Aggregate summaries + Pareto frontier
├── leaderboard.md          # Human-readable ranked table and category breakdown
├── leaderboard.csv         # Flat CSV for pandas / R / spreadsheet import
├── scenario-matrix.csv     # Models x Scenarios composite + P/F/T matrix
├── model-provenance.csv    # Checkpoint SHAs, quantization, sampling & reasoning config
├── ANALYSIS.md             # Run-specific empirical deep dive (optional for incremental runs)
├── assets/                 # Optional charts and figures
└── models/
    └── <model_id>.json     # Sanitized raw per-scenario receipts
```

New dated benchmark runs are published by Gremlin Labs as new models, engine builds, or hardware tiers are evaluated. Every published run can be audited locally against its raw receipts with `python3 scripts/verify_results.py`.
