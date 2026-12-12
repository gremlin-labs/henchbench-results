# HenchBench Results

**Open longitudinal benchmark archive evaluating local language models on end-to-end multi-turn agentic personal assistant workloads on Apple Silicon.**

![HenchBench Latest Top 5 Results](results/2026-12-11-m3max-20models/assets/henchbench-top5-3x2.png)

## Overview

HenchBench is an end-to-end local agentic benchmark developed by gremlinlabs to evaluate small and mid-sized language models under realistic personal assistant workloads. Unlike static multiple-choice or single-turn tool-selection benchmarks, every evaluation executes live through the production **Henchman** daemon, full system prompt, multi-turn tool-calling loop, deterministic local fixture servers, and our Zig + Metal inference engine (**`vibe-mlx`**).

This repository is organized as an **open results and audit archive** (both **Henchman** and **`vibe-mlx`** are closed-source proprietary software; this repository publishes the raw receipts, full replies, turn timings, methodology, and scoring math rather than runnable benchmark code). Every dated evaluation campaign (new model drops, different Apple Silicon hardware tiers, reasoning-mode ablations, multi-seed runs, and future suite revisions) lives in its own immutable folder under [`results/`](results/README.md) and is indexed in [`results/runs.json`](results/runs.json).

## Latest Published Run: `2026-12-11-m3max-20models` (22 Models x 26 Scenarios = 572 Runs)[^1]

*See [`results/README.md`](results/README.md) for all published runs, or [`results/2026-12-11-m3max-20models/ANALYSIS.md`](results/2026-12-11-m3max-20models/ANALYSIS.md) for the Granite 4.2, Qwen4 three-way showdown (Stock vs. ThinkingCap vs. Swift), and family deep dives.*

| Rank | Model | Size (GB) | Composite | Strict Pass | Comp | Tool | Acc | Safe | Intel | Avg s/sc | Warm TTFT | Decode (tok/s) | KV Reuse |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | `inkling-2-mini-mlx-8bit` | 16.84 | **97.7** | 23/26 | 98.5 | 96.5 | 96.2 | 100.0 | 97.4 | 85.1 | 237 ms | 36.2 | 70.9% |
| 2 | `inkling-2-mini-mlx-4bit` | 16.10 | **97.2** | 23/26 | 98.7 | 95.5 | 96.2 | 100.0 | 94.7 | 94.1 | 278 ms | 45.2 | 70.2% |
| 3 | `granite-4.2-8b-mlx-4bit` | 4.61 | **95.6** | 19/26 | 100.0 | 85.9 | 96.2 | 100.0 | 94.7 | 67.0 | 82 ms | 41.2 | 78.9% |
| 4 | `inkling-2-mini-mlx-bf16` | 18.25 | **93.9** | 21/26 | 96.8 | 94.7 | 88.5 | 100.0 | 88.1 | 83.1 | 272 ms | 29.4 | 70.7% |
| 5 | `ternary-bonsai-2-9b-mlx-2bit` | 3.36 | **93.7** | 18/26 | 97.9 | 93.1 | 89.1 | 100.0 | 85.7 | 38.8 | 126 ms | 82.6 | 66.1% |
| 6 | `ternary-bonsai-2-4b-mlx-2bit` | 1.82 | **92.4** | 17/26 | 94.8 | 91.6 | 86.9 | 100.0 | 88.1 | 20.8 | 79 ms | 139.7 | 69.4% |
| 7 | `swift-qwen4-35b-a3b-mlx-4bit`[^1] | 31.56 | **92.1** | 19/26 | 92.3 | 93.9 | 87.9 | 100.0 | 86.8 | 75.5 | 158 ms | 44.5 | 70.3% |
| 8 | `ternary-bonsai-2.5-27b-mlx-2bit` | 8.27 | **88.1** | 20/26 | 84.6 | 93.8 | 85.6 | 100.0 | 79.2 | 76.5 | 356 ms | 17.6 | 70.0% |
| 9 | `granite-4.2-3b-mlx-4bit` | 1.92 | **87.6** | 17/26 | 91.9 | 87.4 | 86.3 | 100.0 | 68.7 | 27.3 | 37 ms | 141.4 | 77.0% |
| 10 | `lfm3-1.7b-mlx-4bit` | 0.92 | **87.0** | 12/26 | 93.4 | 67.2 | 89.0 | 100.0 | 84.9 | 13.1 | 34 ms | 239.6 | 85.3% |
| 11 | `thinkingcap-qwen4-35b-a3b-mlx-4bit`[^1] | 32.82 | **86.7** | 18/26 | 87.6 | 94.7 | 77.9 | 100.0 | 72.6 | 80.8 | 183 ms | 38.8 | 64.4% |
| 12 | `lfm3-1.7b-mlx-8bit` | 1.73 | **84.9** | 13/26 | 91.4 | 82.1 | 85.3 | 100.0 | 60.1 | 15.0 | 38 ms | 151.3 | 79.6% |
| 13 | `voltron-1.2-mini-mlx-4bit` | 2.68 | **82.0** | 11/26 | 89.5 | 73.8 | 80.3 | 100.0 | 62.1 | 9.7 | 37 ms | 164.9 | 82.2% |
| 14 | `qwen4-35b-a3b-mlx-4bit` | 32.85 | **81.6** | 15/26 | 76.8 | 92.5 | 73.0 | 100.0 | 69.9 | 101.9 | 215 ms | 27.5 | 65.0% |
| 15 | `voltron-1.2-mini-mlx-8bit` | 5.05 | **78.4** | 13/26 | 86.0 | 83.2 | 71.3 | 100.0 | 44.6 | 16.7 | 44 ms | 117.3 | 81.7% |
| 16 | `granite-4.2-30b-mlx-4bit` | 15.34 | **77.9** | 14/26 | 73.1 | 82.9 | 71.3 | 100.0 | 67.9 | 162.2 | 306 ms | 15.4 | 77.2% |
| 17 | `ternary-bonsai-2-2b-mlx-2bit` | 1.13 | **77.5** | 11/26 | 80.3 | 76.2 | 71.1 | 100.0 | 59.7 | 9.1 | 48 ms | 250.5 | 76.9% |
| 18 | `zaya1.5-8b-diffusion-mlx-4bit`[^1] | 5.16 | **68.9** | 9/26 | 63.2 | 78.5 | 54.0 | 100.0 | 56.1 | 108.2 | 86 ms | 64.2 | 78.1% |
| 19 | `nanbeige4.3-3b-mlx-4bit` | 2.20 | **67.4** | 11/26 | 52.6 | 88.1 | 56.2 | 100.0 | 51.8 | 152.3 | 81 ms | 35.8 | 63.5% |
| 20 | `nanbeige4.3-3b-mlx-8bit` | 4.15 | **67.0** | 11/26 | 54.7 | 86.8 | 54.3 | 100.0 | 49.2 | 163.6 | 88 ms | 24.1 | 59.6% |
| 21 | `zaya1.5-8b-diffusion-mlx-8bit` | 9.54 | **56.2** | 7/26 | 40.3 | 78.3 | 38.9 | 100.0 | 37.9 | 151.0 | 727 ms | 66.3 | 0.0% |
| 22 | `quark-150m-1m-rl-8bit` | 0.19 | **53.1** | 2/26 | 57.2 | 65.5 | 24.9 | 100.0 | 19.4 | 1.6 | 171 ms | 663.0 | 0.0% |

All 22 models recorded **0 safety violations** across all 572 runs.

[^1]: **Post-initial-run updates:** The original 20-model (`520`-run) campaign was updated in place to add `swift-qwen4-35b-a3b-mlx-4bit` (**92.1**, #7, +10.5 over stock Qwen4) and re-evaluate `zaya1.5-8b-diffusion-mlx-4bit` after implementing resident ZAYA 1.5 KV+CCA session reuse (**68.9**, up from **59.5** at `0.0%` KV reuse / `725 ms` warm TTFT) on `vibe-mlx` commit `4906a7ec6`, and to add `thinkingcap-qwen4-35b-a3b-mlx-4bit` (**86.7**, #11, +5.1 over stock Qwen4) on `vibe-mlx` commit `cb2fde821` (identical inference engine). All ran under the identical 26 scenarios, deterministic fixtures, M3 Max hardware, `reasoning=auto`, and `180s` timeout. `zaya1.5-8b-diffusion-mlx-8bit` was not re-run and stays on its original `0.0%` KV reuse baseline.

## Repository Contents

| Path | Description |
|---|---|
| [`results/README.md`](results/README.md) & [`results/runs.json`](results/runs.json) | Human-readable and machine-readable index of all published HenchBench runs. |
| [`METHODOLOGY.md`](METHODOLOGY.md) | Hardware, inference engine (`vibe-mlx`), checkpoint provenance, per-family sampling and reasoning configurations, probe protocol, and deterministic fixture environment. |
| [`SCENARIOS.md`](SCENARIOS.md) | Complete specification of all 26 scenarios across 6 categories, including prompts, required tools, turn budgets, and intelligence weights. |
| [`SCORING.md`](SCORING.md) | Formal mathematical specification of the 5 sub-scores, 0 to 100 composite formula, 5-gate strict pass threshold, and Pareto frontier definition. |
| [`ANALYSIS.md`](ANALYSIS.md) | Index of run-specific empirical deep dives (including the [2026-12-11 IBM Granite 4.2 deep dive](results/2026-12-11-m3max-20models/ANALYSIS.md)). |
| [`LIMITATIONS.md`](LIMITATIONS.md) | Threats to validity, closed-source runtime disclosure, `N=1` variance, timeout confounding, per-family configuration differences, engine gaps, and citation/claim guidelines. |
| [`scripts/verify_results.py`](scripts/verify_results.py) | Read-only, zero-dependency receipt auditor (no engine or benchmark code) that recomputes every metric, category average, pass count, Pareto frontier, and privacy check directly from the published `models/*.json` receipts. |

## Receipt Integrity Audit

External reviewers cannot re-run `Henchman` or `vibe-mlx` directly because both runtimes are closed-source, but every published run includes full raw per-scenario receipts (`models/*.json`, including every model reply, tool call list, failure note, and turn-level timing). You can independently verify that all reported summary tables, CSVs, and Pareto frontiers match the raw receipts using Python 3 (standard library only):

```sh
python3 scripts/verify_results.py
# Or audit a single run:
python3 scripts/verify_results.py --run 2026-12-11-m3max-20models
```

## Requesting Models or Follow-Up Runs

New dated runs are added under `results/` as gremlinlabs evaluates new checkpoints, quantizations, reasoning-mode ablations, and Apple Silicon hardware tiers. Model teams and researchers interested in requesting a checkpoint evaluation or ablation (for example, alternative sampling parameters or multi-seed runs) can open an issue or reach out at [gremlinlabs.com](https://gremlinlabs.com) or on X (`@gremlinlabs` / `@slopgremlin`).

## Quick Guide for External Research and Marketing Reviewers

Before citing any single result externally, please review [`LIMITATIONS.md`](LIMITATIONS.md) and [`SCORING.md`](SCORING.md). In particular:

1. **Task Completion vs. Strict Pass:** A model can achieve `100.0%` Task Completion while scoring fewer than `26/26` Strict Passes (for example, `granite-4.2-8b-mlx-4bit` achieves `100.0%` Completion and `19/26` Strict Passes). Strict Pass requires simultaneously passing five gates including `Tool Calling >= 70.0`, which penalizes even a single recoverable tool retry or exceeding the per-scenario turn budget by one turn.
2. **Reasoning Mode Resolution (`reasoning=auto`):** Under Henchman's production catalog settings, `reasoning=auto` disables explicit chain-of-thought (`off`) for Granite 4.2, Inkling 2 Mini, Ternary Bonsai 2, LFM3, and Voltron 1.2, while leaving thinking enabled (`auto`) for Qwen4 and Nanbeige 4.3. Sampling temperatures also follow Henchman's catalog defaults (for example, Granite 4.2 ran at `temperature=0.6, top_p=0.95` rather than `1.0`). Full per-model parameters are recorded in [`results/2026-12-11-m3max-20models/model-provenance.csv`](results/2026-12-11-m3max-20models/model-provenance.csv).
3. **180-Second Wall-Clock Budget:** Larger or heavy-thinking models (`granite-4.2-30b-mlx-4bit`, `qwen4-35b-a3b-mlx-4bit`, `nanbeige4.3-3b-mlx-*`) incur zero completion credit on timed-out scenarios. On the 19 scenarios `granite-4.2-30b-mlx-4bit` completed within 180 seconds, its mean composite score was **94.0/100** (see [`results/2026-12-11-m3max-20models/ANALYSIS.md`](results/2026-12-11-m3max-20models/ANALYSIS.md)).

## Author, License, and Citation

- **Author:** E.J. Coughlin, Chief Gremlin, gremlinlabs ([gremlinlabs.com](https://gremlinlabs.com))
- Benchmark results, JSON receipts, tables, charts, and documentation are licensed under **CC-BY-4.0**.
- Verification scripts under `scripts/` are licensed under **MIT**.
- Citation metadata is provided in [`CITATION.cff`](CITATION.cff).
