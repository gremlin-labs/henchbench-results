# Adding New Benchmark Runs

`henchbench-results` is structured as a multi-run longitudinal archive. Each benchmark campaign lives in its own immutable directory under `results/<run-id>/` so new models, updated engine builds, multi-seed runs (`N > 1`), reasoning-mode ablations, different Apple Silicon hardware tiers, and future `henchbench-v2` suites can be added side by side without overwriting prior evidence.

---

## 1. Run Naming Convention

Use the format:

```text
YYYY-MM-DD-<hardware>-<short-tag>
```

Examples:
- `2026-12-11-m3max-20models`
- `2026-12-20-m3max-granite-thinking-ablation`
- `2027-01-05-m4pro-24gb-small-models`
- `2027-02-01-m3max-henchbench-v2-n3`

Never mutate an already published run directory once cited externally; publish a new dated run directory instead and link to the earlier baseline in its `ANALYSIS.md`.

---

## 2. Importing a New Run

Use `scripts/import_run.py` to ingest one or more raw HenchBench output directories (from `henchman/scripts/henchbench.sh`), sanitize paths, generate `run-metadata.json`, `summary.json`, `leaderboard.md`, `leaderboard.csv`, `scenario-matrix.csv`, update `results/runs.json` and `results/README.md`, and run full verification automatically:

```sh
python3 scripts/import_run.py \
  --run-id 2026-12-20-m3max-new-models \
  --source /path/to/henchbench/run-dir \
  --title "New Models Evaluation (Apple M3 Max, 128 GB)" \
  --hardware "Apple M3 Max (16-core CPU, 128 GiB unified memory)" \
  --os "macOS 26.6.2 (arm64)" \
  --engine "vibe-mlx (Zig 0.17.1 + Direct Metal, commit <sha>)" \
  --benchmark-version henchbench-v1 \
  --timeout-sec 180 \
  --reasoning-mode "auto" \
  --set-latest
```

Multiple `--source` directories can be passed in precedence order (later sources override earlier ones for the same `model_id`, useful when merging split runs or re-running a fixed model).

---

## 3. Required Disclosure Artifacts Before Publishing

Before opening a pull request or pushing a new run publicly:

1. **Populate `model-provenance.csv`:** Record every tested checkpoint's `config.json` SHA-256 prefix, quantization bit-width/group-size/mode, mixed-precision overrides, resolved `reasoning_mode`, sampling parameters (`temperature`, `top_p`, `top_k`, penalties), speculative drafter status, and KV session reuse support.
2. **Add run notes (`ANALYSIS.md`):** Document any deviations from default settings, timeout patterns, completed-only vs. all-scenario comparisons for timed-out models, and notable failure modes.
3. **Run the full archive verifier:**
   ```sh
   python3 scripts/verify_results.py
   ```
   This verifies every run listed in `results/runs.json` (scenario math, strict-pass booleans, model aggregates, category means, CSV consistency, Pareto frontier, and a privacy check blocking local paths such as `/Users/` or `/home/`).
4. **Update top-level `README.md` only if `--set-latest` changed the headline baseline.** Keep `METHODOLOGY.md`, `SCENARIOS.md`, `SCORING.md`, and `LIMITATIONS.md` synchronized whenever the benchmark suite version changes (for example, `henchbench-v2`).
