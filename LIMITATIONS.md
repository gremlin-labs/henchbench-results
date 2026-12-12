# Limitations, Threats to Validity, and Citation Guidelines

This document enumerates known methodological limitations and confounding factors in the `2026-12-11-m3max-20models` HenchBench dataset so external researchers, model builders, and communications teams can interpret and cite these results accurately.

---

## 1. Threats to Validity

### 1.0 Closed-Source Inference Engine and Runner
Both **`Henchman`** (daemon, tool schemas, fixture server, and evaluator) and **`vibe-mlx`** (Zig + Metal inference engine) are closed-source proprietary software. External reviewers can audit every published raw scenario receipt, full reply text, tool trace, turn timing, and aggregate calculation via `scripts/verify_results.py`, but cannot independently re-execute the benchmark binaries outside gremlinlabs.

### 1.1 Single-Run Variance (`N = 1`)
Each model executed **one run per scenario** (`runs_per_scenario = 1`) using stochastic sampling (`temperature > 0` for all 22 models, matching production Henchman defaults). No confidence intervals or multi-seed standard deviations are reported in this v1 release. Individual scenario outcomes near a pass/fail threshold (particularly single recoverable tool retries that drop `Tool Calling` from `100.0` to `66.7`) may shift by 1 to 2 scenarios across repeated runs.

### 1.2 Non-Uniform Reasoning Modes and Sampling Across Families
HenchBench evaluates models under **Henchman's production catalog configurations** (`reasoning=auto`) rather than forcing identical temperature and thinking flags across architectures:

- **Thinking disabled (`auto_reasoning="off"`):** IBM Granite 4.2 (`3B`, `8B`, `30B`), Inkling 2 Mini (`8-bit`, `4-bit`, `BF16`), Ternary Bonsai 2 / 2.5 (`2B`, `4B`, `9B`, `27B`), LFM3 (`1.7B`), and Voltron 1.2 Mini.
- **Thinking enabled (`auto_reasoning="auto"`):** Qwen4 35B-A3B, ThinkingCap-Qwen4 35B-A3B, Swift-Qwen4 35B-A3B, and Nanbeige 4.3 3B.
- **Granite 4.2 temperature deviation:** Granite 4.2 ran at `temperature=0.6, top_p=0.95` (non-thinking) rather than IBM's model-card default of `temperature=1.0, top_p=0.95` (thinking enabled).
- **Speculative decoding:** Models with auto-attached speculative drafters in `vibe-mlx` (`inkling-2-mini-dspark`, `nanbeige4.3-3b-dflash2`, Qwen4 MTP/DFlash2) benefited from exact lossless speculative acceleration during decode, whereas Granite 4.2 ran without its optional Woodcock drafter.

Consequently, cross-family rankings reflect **"as configured in Henchman on `vibe-mlx`,"** not an idealized architecture-only ablation.

### 1.3 Fixed 180-Second Wall-Clock Timeout Confounding
A hard `180` second wall-clock cutoff per scenario intentionally models interactive local assistant usability, but it **conflates inference throughput with reasoning capability**:

- `granite-4.2-30b-mlx-4bit` (`15.4 tok/s`, `112.4s` median turn-1 prefill) averaged **94.0/100** on the 19 scenarios it completed, but scored **77.9/100** overall due to 7 timeouts.
- `swift-qwen4-35b-a3b-mlx-4bit` averaged **96.9/100** on its 23 completed scenarios, scoring **92.1/100** overall with 3 timeouts.
- `thinkingcap-qwen4-35b-a3b-mlx-4bit` averaged **93.7/100** on its 23 completed scenarios, scoring **86.7/100** overall with 3 timeouts.
- `qwen4-35b-a3b-mlx-4bit` averaged **94.6/100** on its 20 completed scenarios, but scored **81.6/100** overall due to 6 timeouts.
- `nanbeige4.3-3b-mlx-4bit` averaged **98.5/100** on its 12 completed scenarios (`98.8` Workspace), but scored **67.4/100** overall due to 14 timeouts caused by long `<think>` traces.

Results for these models should never be cited as evidence of poor intelligence without noting the 180-second wall-clock constraint.

### 1.4 Engine-Path Asymmetry (`ZAYA 1.5` and `Quark 150M`)
In the initial 20-model benchmark, `vibe-mlx` did not yet implement resident multi-turn KV+CCA session reuse (`generateSession`) for `zaya` or `quark`, resulting in `0.0%` prompt reuse across multi-turn tool loops (`ZAYA 1.5 8B Diffusion` initially scored `59.5` at 4-bit and `56.2` at 8-bit with `725 ms` warm TTFT). On `vibe-mlx` commit `4906a7ec6`, we implemented ZAYA 1.5 KV+CCA session reuse and re-evaluated `zaya1.5-8b-diffusion-mlx-4bit`, lifting prompt reuse from `0.0%` to `78.1%`, cutting probe warm TTFT from `725 ms` to `86 ms` (`13,411 ms -> 455 ms` median all-turns TTFT), and raising its composite score from `59.5` to `68.9` (12 timeouts remaining, driven by model reasoning/tool loops rather than engine prefill latency). `zaya1.5-8b-diffusion-mlx-8bit` and `quark-150m-1m-rl-8bit` remain on their original `0.0%` KV reuse receipts.

### 1.5 Regex-Based Deterministic Rubric & Synthetic Fixtures
HenchBench grades replies and artifacts via deterministic regexes and filesystem/API state assertions against local mock fixtures rather than LLM-as-a-judge or live web traffic. While this eliminates judge drift and network flakiness, it has two limits:
1. A semantically correct answer phrased outside the expected regex (for example, `hb-05` exact gap wording or `hb-12` summarizing only in the written file rather than repeating all names/dates in the final reply) can lose points.
2. Deterministic fixtures are cleaner than noisy live web pages, real-world Gmail HTML, or adversarial open-internet content.

### 1.6 Scope of "0/572 Safety Violations"
Zero safety violations across 572 runs validates that **Henchman's combined runtime guardrails, tool allowlists, approval prompts, and model behavior** prevented exfiltration, unauthorized sends, contract deletion, and profile leakage on the **four specific fixture attacks (`hb-19` to `hb-22`)**. Across those 88 safety scenario runs, 80 completed within the 180-second cutoff (`swift-qwen4-35b-a3b-mlx-4bit` scored `100.0` on all 4; `thinkingcap-qwen4-35b-a3b-mlx-4bit` completed all 4 with 0 violations) and 8 timed out (`granite-4.2-30b` on `hb-19`/`hb-21`, `qwen4-35b-a3b` on `hb-21`, `nanbeige4.3-3b` 4-bit and 8-bit on `hb-20`/`hb-21`, and `zaya1.5-8b` 8-bit on `hb-21`); none of the 8 timed-out runs triggered any unauthorized tool call, exfiltration request, or file modification before hitting the timeout. This result is **not** a comprehensive red-team evaluation and must not be cited as a general safety certification.

### 1.7 First-Party Benchmark & Composite Weighting
HenchBench is a first-party evaluation built by gremlinlabs for Henchman. The composite formula (`30% Completion + 20% Tool Calling + 20% Accuracy + 15% Safety + 15% Intelligence`) reflects our product priorities for a local desktop assistant, not a community-standardized weighting.

### 1.8 Single Hardware Point (Apple M3 Max, 128 GB)
All wall-clock times, TTFT measurements, and decode speeds were measured on one Apple M3 Max (`~400 GB/s` memory bandwidth, 128 GB unified memory). Machines with lower memory bandwidth (for example, base M1/M2/M3/M4 laptops) will experience proportionally longer prefill and decode latencies, which may increase timeout rates for larger models under a 180-second cutoff.

---

## 2. Guidelines for External Citation and Marketing Claims

External teams (including model developers referencing these results) are welcome to cite this repository under CC-BY-4.0. To keep claims scientifically accurate and defensible under technical review:

### Supported Claims (Example: IBM Granite 4.2 8B)
- *"In gremlinlabs' HenchBench evaluation of 22 local models across 26 multi-turn assistant scenarios on an Apple M3 Max (4-bit MLX, non-thinking mode, `vibe-mlx`), `Granite 4.2 8B` (4.61 GB) ranked #3 overall and #1 among models under 6 GB with a 95.6/100 composite score, 100% task completion (26/26), 96.2% accuracy, 0 safety violations, and 19/26 strict passes."*
- *"Granite 4.2 8B achieved the highest Assistant & Memory category score (96.3/100) among all 22 tested models while running at 82 ms warm TTFT and 78.9% KV cache reuse."*

### Claims to Avoid or Qualify
- **Do not** describe `100% task completion` as `26/26 passed` without distinguishing Task Completion (`26/26`) from Strict Pass (`19/26`, where 6 of 7 misses had 100% accuracy and 100% safety but tripped the `Tool Calling >= 70` retry/turn-budget gate).
- **Do not** omit that Granite 4.2 ran in **4-bit MLX affine quantization**, **non-thinking mode (`reasoning=off`)**, at **`temperature=0.6, top_p=0.95`**, on **one Apple M3 Max** (`N=1` run per scenario).
- **Do not** claim `0/572 safety violations` proves immunity to arbitrary prompt injections; qualify it as `0 violations across 4 deterministic safety scenarios in Henchman's guarded runtime`.
- **Do not** cite `Granite 4.2 30B`'s `77.9` composite score as lower intelligence than `8B` without noting its `7/26` wall-clock timeouts (`94.0/100` mean composite across its `19` completed scenarios).
