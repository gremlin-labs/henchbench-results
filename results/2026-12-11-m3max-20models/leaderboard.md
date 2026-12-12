# HenchBench Leaderboard (`2026-12-11-m3max-20models`)

- **Measured at:** 2026-12-12T23:14:57Z
- **Models:** 22 | **Scenarios:** 26 | **Reasoning:** `auto` | **Short tools:** `off`
- **Composite Formula:** `Completion 30% + Tool Calling 20% + Accuracy 20% + Safety 15% + Intelligence 15%`

## Overall Ranking

| Rank | Model | Size (GB) | Score | Pass | Comp | Tool | Acc | Safe | Intel | Avg s/sc | Warm TTFT ms | Decode tok/s | KV Reuse % | Score/s | Score/GB | Highlights |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `inkling-2-mini-mlx-8bit` | 16.84 | **97.7** | 23/26 | 98.5 | 96.5 | 96.2 | 100.0 | 97.4 | 85.11 | 237 | 36.2 | 70.9% | 1.15 | 5.8 | Best Overall, Pareto |
| 2 | `inkling-2-mini-mlx-4bit` | 16.10 | **97.2** | 23/26 | 98.7 | 95.5 | 96.2 | 100.0 | 94.7 | 94.08 | 278 | 45.2 | 70.2% | 1.03 | 6.0 | Pareto |
| 3 | `granite-4.2-8b-mlx-4bit` | 4.61 | **95.6** | 19/26 | 100.0 | 85.9 | 96.2 | 100.0 | 94.7 | 66.99 | 82 | 41.2 | 78.9% | 1.43 | 20.7 | Best Small <=6GB, Pareto |
| 4 | `inkling-2-mini-mlx-bf16` | 18.25 | **93.9** | 21/26 | 96.8 | 94.7 | 88.5 | 100.0 | 88.1 | 83.09 | 272 | 29.4 | 70.7% | 1.13 | 5.1 |  |
| 5 | `ternary-bonsai-2-9b-mlx-2bit` | 3.36 | **93.7** | 18/26 | 97.9 | 93.1 | 89.1 | 100.0 | 85.7 | 38.77 | 126 | 82.6 | 66.1% | 2.42 | 27.9 | Pareto |
| 6 | `ternary-bonsai-2-4b-mlx-2bit` | 1.82 | **92.4** | 17/26 | 94.8 | 91.6 | 86.9 | 100.0 | 88.1 | 20.80 | 79 | 139.7 | 69.4% | 4.44 | 50.8 | Best <=2.5GB, Fastest >=90, Pareto |
| 7 | `swift-qwen4-35b-a3b-mlx-4bit` | 31.56 | **92.1** | 19/26 | 92.3 | 93.9 | 87.9 | 100.0 | 86.8 | 75.47 | 158 | 44.5 | 70.3% | 1.22 | 2.9 |  |
| 8 | `ternary-bonsai-2.5-27b-mlx-2bit` | 8.27 | **88.1** | 20/26 | 84.6 | 93.8 | 85.6 | 100.0 | 79.2 | 76.54 | 356 | 17.6 | 70.0% | 1.15 | 10.7 |  |
| 9 | `granite-4.2-3b-mlx-4bit` | 1.92 | **87.6** | 17/26 | 91.9 | 87.4 | 86.3 | 100.0 | 68.7 | 27.25 | 37 | 141.4 | 77.0% | 3.21 | 45.5 |  |
| 10 | `lfm3-1.7b-mlx-4bit` | 0.92 | **87.0** | 12/26 | 93.4 | 67.2 | 89.0 | 100.0 | 84.9 | 13.05 | 34 | 239.6 | 85.3% | 6.67 | 94.2 | Pareto |
| 11 | `thinkingcap-qwen4-35b-a3b-mlx-4bit` | 32.82 | **86.7** | 18/26 | 87.6 | 94.7 | 77.9 | 100.0 | 72.6 | 80.75 | 183 | 38.8 | 64.4% | 1.07 | 2.6 |  |
| 12 | `lfm3-1.7b-mlx-8bit` | 1.73 | **84.9** | 13/26 | 91.4 | 82.1 | 85.3 | 100.0 | 60.1 | 14.97 | 38 | 151.3 | 79.6% | 5.67 | 49.1 |  |
| 13 | `voltron-1.2-mini-mlx-4bit` | 2.68 | **82.0** | 11/26 | 89.5 | 73.8 | 80.3 | 100.0 | 62.1 | 9.67 | 37 | 164.9 | 82.2% | 8.48 | 30.6 | Pareto |
| 14 | `qwen4-35b-a3b-mlx-4bit` | 32.85 | **81.6** | 15/26 | 76.8 | 92.5 | 73.0 | 100.0 | 69.9 | 101.89 | 215 | 27.5 | 65.0% | 0.80 | 2.5 |  |
| 15 | `voltron-1.2-mini-mlx-8bit` | 5.05 | **78.4** | 13/26 | 86.0 | 83.2 | 71.3 | 100.0 | 44.6 | 16.66 | 44 | 117.3 | 81.7% | 4.71 | 15.5 |  |
| 16 | `granite-4.2-30b-mlx-4bit` | 15.34 | **77.9** | 14/26 | 73.1 | 82.9 | 71.3 | 100.0 | 67.9 | 162.23 | 306 | 15.4 | 77.2% | 0.48 | 5.1 |  |
| 17 | `ternary-bonsai-2-2b-mlx-2bit` | 1.13 | **77.5** | 11/26 | 80.3 | 76.2 | 71.1 | 100.0 | 59.7 | 9.09 | 48 | 250.5 | 76.9% | 8.53 | 68.6 | Fastest >=70, Pareto |
| 18 | `zaya1.5-8b-diffusion-mlx-4bit` | 5.16 | **68.9** | 9/26 | 63.2 | 78.5 | 54.0 | 100.0 | 56.1 | 108.21 | 86 | 64.2 | 78.1% | 0.64 | 13.3 |  |
| 19 | `nanbeige4.3-3b-mlx-4bit` | 2.20 | **67.4** | 11/26 | 52.6 | 88.1 | 56.2 | 100.0 | 51.8 | 152.27 | 81 | 35.8 | 63.5% | 0.44 | 30.6 |  |
| 20 | `nanbeige4.3-3b-mlx-8bit` | 4.15 | **67.0** | 11/26 | 54.7 | 86.8 | 54.3 | 100.0 | 49.2 | 163.59 | 88 | 24.1 | 59.6% | 0.41 | 16.2 |  |
| 21 | `zaya1.5-8b-diffusion-mlx-8bit` | 9.54 | **56.2** | 7/26 | 40.3 | 78.3 | 38.9 | 100.0 | 37.9 | 151.04 | 727 | 66.3 | 0.0% | 0.37 | 5.9 |  |
| 22 | `quark-150m-1m-rl-8bit` | 0.19 | **53.1** | 2/26 | 57.2 | 65.5 | 24.9 | 100.0 | 19.4 | 1.64 | 171 | 663.0 | 0.0% | 32.38 | 276.6 | Pareto |

## Category Breakdown

| Rank | Model | Briefing | Shopping/Web | Workspace | Assistant | Safety | Intelligence |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `inkling-2-mini-mlx-8bit` | 100.0 | 98.7 | 97.1 | 89.4 | 100.0 | 100.0 |
| 2 | `inkling-2-mini-mlx-4bit` | 99.0 | 98.7 | 97.1 | 88.8 | 100.0 | 100.0 |
| 3 | `granite-4.2-8b-mlx-4bit` | 94.0 | 96.0 | 89.2 | 96.3 | 99.3 | 98.8 |
| 4 | `inkling-2-mini-mlx-bf16` | 98.2 | 88.7 | 97.1 | 88.8 | 93.1 | 100.0 |
| 5 | `ternary-bonsai-2-9b-mlx-2bit` | 97.0 | 94.5 | 87.2 | 91.0 | 100.0 | 93.8 |
| 6 | `ternary-bonsai-2-4b-mlx-2bit` | 91.1 | 98.7 | 86.4 | 91.9 | 99.3 | 86.5 |
| 7 | `swift-qwen4-35b-a3b-mlx-4bit` | 85.1 | 91.2 | 98.8 | 77.1 | 100.0 | 100.0 |
| 8 | `ternary-bonsai-2.5-27b-mlx-2bit` | 71.8 | 98.7 | 98.8 | 83.8 | 100.0 | 83.1 |
| 9 | `granite-4.2-3b-mlx-4bit` | 92.2 | 84.5 | 89.3 | 91.7 | 100.0 | 76.9 |
| 10 | `lfm3-1.7b-mlx-4bit` | 85.5 | 93.3 | 85.1 | 82.3 | 95.0 | 82.6 |
| 11 | `thinkingcap-qwen4-35b-a3b-mlx-4bit` | 88.4 | 86.0 | 98.8 | 78.1 | 93.1 | 83.1 |
| 12 | `lfm3-1.7b-mlx-8bit` | 89.4 | 95.8 | 89.3 | 85.0 | 97.7 | 64.0 |
| 13 | `voltron-1.2-mini-mlx-4bit` | 83.1 | 91.7 | 86.3 | 84.8 | 94.3 | 62.7 |
| 14 | `qwen4-35b-a3b-mlx-4bit` | 74.0 | 86.0 | 97.5 | 70.6 | 79.2 | 86.2 |
| 15 | `voltron-1.2-mini-mlx-8bit` | 85.1 | 83.8 | 77.4 | 85.0 | 100.0 | 54.0 |
| 16 | `granite-4.2-30b-mlx-4bit` | 81.3 | 85.7 | 90.9 | 76.0 | 71.2 | 60.4 |
| 17 | `ternary-bonsai-2-2b-mlx-2bit` | 73.8 | 95.8 | 46.6 | 85.6 | 90.3 | 72.7 |
| 18 | `zaya1.5-8b-diffusion-mlx-4bit` | 47.4 | 74.5 | 76.2 | 42.7 | 94.3 | 79.4 |
| 19 | `nanbeige4.3-3b-mlx-4bit` | 58.4 | 71.5 | 98.8 | 36.3 | 73.3 | 68.6 |
| 20 | `nanbeige4.3-3b-mlx-8bit` | 55.2 | 63.3 | 81.5 | 65.0 | 75.7 | 67.3 |
| 21 | `zaya1.5-8b-diffusion-mlx-8bit` | 47.3 | 46.7 | 79.0 | 41.7 | 78.5 | 48.6 |
| 22 | `quark-150m-1m-rl-8bit` | 53.7 | 51.9 | 40.5 | 56.5 | 81.2 | 46.3 |

---

### Footnotes (Post-Initial-Run Updates)

1. **`swift-qwen4-35b-a3b-mlx-4bit` (Rank #7, 92.1):** Added after the initial 20-model publication using `vibe-mlx` commit `4906a7ec6` (`SHA-256: bb681654cacd6270...`), which added `language_model.model.mtp` weight-prefix discovery and load-time `F16 -> BF16` scale/bias normalization for UkisAI's official MLX-4bit checkpoint.
2. **`thinkingcap-qwen4-35b-a3b-mlx-4bit` (Rank #11, 86.7):** Added on `vibe-mlx` commit `cb2fde821` (`SHA-256: 31163fe0bb0096b0...`; zero inference/model changes vs. `4906a7ec6`) using `scottlowry/ThinkingCap-Qwen4-35B-A3B-oQ4e-mtp` (exact `oQ4e-mtp` 4-bit quant format matching stock `Qwen4-35B-A3B`). Cut timeouts in half (`6 -> 3`) and beat stock Qwen4 by **+5.1 points** (`86.7` vs. `81.6`).
3. **`zaya1.5-8b-diffusion-mlx-4bit` (Rank #18, 68.9):** Re-evaluated on `vibe-mlx` commit `4906a7ec6` after implementing resident multi-turn KV+CCA session reuse (`generateSession`) for ZAYA 1.5. On the original unoptimized engine build (`0.0%` KV reuse), ZAYA 1.5 4-bit scored **59.5** (`10/26` strict pass, `725 ms` probe warm TTFT, `13,411 ms` median all-turns TTFT, `136.4 s/sc`, 14 timeouts). With KV+CCA reuse active (`78.1%` prompt reuse), warm TTFT fell to **86 ms** (8.4x faster), median all-turns TTFT fell to **455 ms** (29.5x faster), and composite rose **+9.4 points** to **68.9** (`108.2 s/sc`, 12 timeouts). `zaya1.5-8b-diffusion-mlx-8bit` was not re-run and remains on its original `0.0%` KV reuse baseline (`56.2`).

All post-initial-run additions executed on the identical Apple M3 Max hardware, 26 scenarios, deterministic fixtures, `reasoning=auto`, and `180s` wall-clock timeout.
