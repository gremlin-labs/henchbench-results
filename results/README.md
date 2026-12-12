# HenchBench Published Runs

This archive stores each benchmark campaign in its own self-contained, immutable directory under `results/<YYYY-MM-DD>-<hardware>-<tag>/` and indexes every published run in [`runs.json`](runs.json).

## Run Index

| Run ID | Date | Suite | Hardware | Models | Scenarios | Runs/Sc | Reasoning | Timeout | #1 Overall | #1 <= 6 GB | Artifacts |
|---|---|---|---|---:|---:|---:|---|---:|---|---|---|
| [`2026-12-11-m3max-20models`](2026-12-11-m3max-20models/) *(latest)* | 2026-12-11 | `henchbench-v1` | Apple M3 Max (16-core CPU, 128 GiB unified memory) | 22 | 26 | 1 | `auto` | 180s | `inkling-2-mini-mlx-8bit` (**97.7**) | `granite-4.2-8b-mlx-4bit` (**95.6**) | [Leaderboard](2026-12-11-m3max-20models/leaderboard.md) · [Analysis](2026-12-11-m3max-20models/ANALYSIS.md) · [Provenance](2026-12-11-m3max-20models/model-provenance.csv) · [Matrix](2026-12-11-m3max-20models/scenario-matrix.csv) |

New dated benchmark runs are published by gremlinlabs as new models, engine builds, or hardware tiers are evaluated. To request a model or scenario, open an issue or reach out on X (`@gremlinlabs` / `@slopgremlin`).
