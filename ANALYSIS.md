# HenchBench Analyses Index

Run-specific empirical analyses live alongside their raw receipts inside each dated run directory under `results/<run-id>/ANALYSIS.md` so each benchmark campaign remains self-contained and reproducible.

## Published Analyses

- **[2026-12-11 — 22-Model Local Agentic Showdown (`2026-12-11-m3max-20models`)](results/2026-12-11-m3max-20models/ANALYSIS.md):** Full empirical breakdown of the 22-model (572-run) campaign on Apple M3 Max (128 GB), including an **IBM Granite 4.2 family deep dive (`3B`, `8B`, `30B`)**, **three-way Qwen4 35B-A3B showdown (Stock vs. BottleCap ThinkingCap vs. UkisAI Swift-Qwen4)**, ZAYA 1.5 KV+CCA fix before/after receipt, `Inkling 2 Mini` quantization comparison, and 2-bit ternary / sub-1 GB Pareto analysis.

For the full machine-readable index of all published runs, see [`results/README.md`](results/README.md) and [`results/runs.json`](results/runs.json).
