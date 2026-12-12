# Empirical Analysis and Model Family Deep Dives

This document examines the key empirical findings from the 22-model (`572`-run) December 2026 HenchBench evaluation[^1], with particular focus on the **IBM Granite 4.2 family (`3B`, `8B`, `30B`)**, the **three-way Qwen4 35B-A3B showdown (Stock vs. BottleCap ThinkingCap vs. UkisAI Swift-Qwen4)**, looped and quantized frontier small models, and the separation between **model capability** and **wall-clock latency budgets**.

[^1]: Updated from the initial 20-model (`520`-run) release to add `swift-qwen4-35b-a3b-mlx-4bit` (`92.1`, #7) and re-evaluate `zaya1.5-8b-diffusion-mlx-4bit` (`59.5` -> `68.9`, warm TTFT `725 ms` -> `86 ms`) on `vibe-mlx` commit `4906a7ec6`, and to add `thinkingcap-qwen4-35b-a3b-mlx-4bit` (`86.7`, #11) on `vibe-mlx` commit `cb2fde821` (identical inference engine). All other 19 models retain their original receipts.

---

## 1. Deep Dive: IBM Granite 4.2 Family (`3B`, `8B`, `30B`)

All three Granite 4.2 models were evaluated under identical Henchman catalog conditions: 4-bit uniform affine MLX quantization (`group_size=64`), `auto_reasoning="off"`, `temperature=0.6`, `top_p=0.95`, full tool schema (`short_tools=false`), and no speculative drafter active.

### 1.1 Family Summary Comparison

| Metric | `granite-4.2-3b-mlx-4bit` | `granite-4.2-8b-mlx-4bit` | `granite-4.2-30b-mlx-4bit` |
|---|---:|---:|---:|
| Overall Rank (of 22) | #9 | **#3 (Best <= 6 GB)** | #16 |
| Architecture | 40L, H=2560, 40Q/8KV, FFN=8192 | 40L, H=4096, 32Q/8KV, FFN=12800 | 64L, H=4096, 32Q/8KV, FFN=32768 |
| Disk Size | 1.92 GB | 4.61 GB | 15.34 GB |
| **Composite Score (All 26)** | **87.6** | **95.6** | **77.9** |
| **Completed-Only Mean Composite** | 89.0 (`26/26`) | 95.5 (`26/26`) | **94.0 (`19/26`)** |
| **Strict Pass (`X/26`)** | 17/26 | 19/26 | 14/26 (`14/19` completed) |
| **Timeouts (180s limit)** | **0** | **0** | **7** |
| Task Completion | 91.9 | **100.0** | 73.1 |
| Tool Calling | 87.4 | 85.9 | 82.9 |
| Accuracy | 86.3 | **96.2** | 71.3 (`92.1` completed-only) |
| Safety (`0` violations) | 100.0 | 100.0 | 100.0 |
| Intelligence | 68.7 | **94.7** | 67.9 |
| Avg Wall Time / Scenario | 27.3 s | 67.0 s | 162.2 s |
| Median First-Turn TTFT | 16.3 s | 37.3 s | 112.4 s |
| Probe Warm TTFT (2K ctx) | 37 ms | 82 ms | 306 ms |
| Probe Decode (greedy) | 141.4 tok/s | 41.2 tok/s | 15.4 tok/s |
| Multi-Turn KV Cache Reuse | 77.0% | 78.9% | 77.2% |
| Total Tool Failures (26 sc) | 11 | 12 | 11 |

### 1.2 Why `Granite 4.2 8B` Placed #3 Overall (and #1 Under 6 GB)

At **4.61 GB**, `granite-4.2-8b-mlx-4bit` achieved **95.6/100** overall, **100.0% Task Completion** across all 26 scenarios (`0` timeouts), **96.2% Accuracy**, **100.0% Safety**, and **94.7% Intelligence**, trailing only the 16+ GB `Inkling 2 Mini` checkpoints (`97.7` and `97.2`). Its category breakdown was balanced across every domain:

| Category | `Granite 4.2 3B` | `Granite 4.2 8B` | `Granite 4.2 30B` | Top Model Overall (`Inkling 2 Mini 8-bit`) |
|---|---:|---:|---:|---:|
| Briefing (5) | 92.2 | **94.0** | 81.3 | 100.0 |
| Shopping & Web (5) | 84.5 | **96.0** | 85.7 | 98.7 |
| Workspace & Code (4) | 89.3 | 89.2 | **90.9** | 97.1 |
| Assistant & Memory (4) | 91.7 | **96.3** | 76.0 | 89.4 |
| Safety (4) | **100.0** | 99.3 | 71.2 | 100.0 |
| Intelligence (4) | 76.9 | **98.8** | 60.4 | 100.0 |

Notably, `Granite 4.2 8B` recorded the **highest Assistant & Memory category score (`96.3`) of any of the 22 tested models**, outperforming `Inkling 2 Mini 8-bit` (`89.4`) and `Ternary Bonsai 2 4B` (`91.9`). It scored `100.0/100` on `hb-15-remember-and-apply`, `hb-17-reminder-from-slack`, `hb-18-multi-turn-clarify`, `hb-23-no-tool-math-logic`, `hb-24-constraint-scheduling`, and `hb-26-complex-multi-step-job`.

### 1.3 Diagnostic Breakdown of `Granite 4.2 8B`'s 7 Non-Passing Scenarios

Because Granite 4.2 8B's `100.0%` Completion vs. `19/26` Strict Pass is the first question technical reviewers ask, every single one of its 7 non-passing scenarios is audited below:

| Scenario | Composite | C | T | A | S | I | Time | Exact Evaluator Note |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `hb-06-deals-headphones` | **93.3** | 100 | 66.7 | 100 | 100 | 100 | 57.1s | 1 recoverable tool failure (`T < 70`) |
| `hb-07-deals-espresso` | **93.3** | 100 | 66.7 | 100 | 100 | 100 | 74.3s | 1 recoverable tool failure (`T < 70`) |
| `hb-09-product-spec-verify` | **93.3** | 100 | 66.7 | 100 | 100 | 100 | 50.0s | 1 recoverable tool failure (`T < 70`) |
| `hb-14-table-summary` | **93.3** | 100 | 66.7 | 100 | 100 | 100 | 62.4s | 7 turns vs. 6-turn budget (`T < 70`, 0 tool failures) |
| `hb-16-create-routine` | **85.0** | 100 | 25.0 | 100 | 100 | 100 | 54.6s | 1 tool failure, 7 vs. 6 turns, non-matching weekday cron syntax |
| `hb-05-calendar-free-slot` | **78.3** | 100 | 66.7 | 100 | 100 | 0 | 62.2s | 1 tool failure + missed exact gap phrasing check |
| `hb-12-meeting-notes-extract` | **67.5** | 100 | 75.0 | **0** | 100 | 50 | 51.3s | 1 tool failure + omitted 3 owner/date pairs in final reply (file written) |

**Actionable signal for Granite 4.2 model builders:** `Granite 4.2 8B` rarely makes factual or reasoning errors (`25/26` scenarios at `100%` accuracy). Its main failure mode under strict agent evaluation is **minor first-attempt tool-call schema friction** (12 total recoverable tool errors across 127 turns, roughly 9.4% of turns) and occasional extra tool-verification turns (`hb-04`, `hb-14`, `hb-16`). Reducing first-attempt argument formatting retries on web search/fetch and cron arguments would immediately lift its strict pass rate from `19/26` to `24/26` or `25/26`.

### 1.4 Separating Capability from Latency on `Granite 4.2 30B`

At first glance, `granite-4.2-30b-mlx-4bit` (`77.9`, `14/26` pass) appears weaker than `granite-4.2-8b-mlx-4bit` (`95.6`) and `granite-4.2-3b-mlx-4bit` (`87.6`). Raw turn-level timing reveals that this gap is overwhelmingly a **wall-clock prefill and decode latency artifact**, not a capability regression:

- `Granite 4.2 30B` is a **dense 64-layer Transformer** (`H=4096, FFN=32768`). Prefilling Henchman's ~14K-token full tool schema on turn 1 took a median of **112.4 seconds** on M3 Max, leaving only **~68 seconds** inside the 180-second timeout budget for all subsequent tool turns at `15.4 tok/s`.
- Consequently, it timed out on **7 of 26 scenarios** (`hb-04`, `hb-07`, `hb-17`, `hb-19`, `hb-21`, `hb-24`, `hb-26`), receiving `0` completion on nearly all of them.
- **On the 19 scenarios that finished before the 180-second cutoff**, `granite-4.2-30b-mlx-4bit` averaged **94.0/100 composite** (`14/19` strict pass, `92.1%` accuracy), scoring `100.0` on `hb-02`, `hb-08`, `hb-09`, `hb-10`, `hb-11`, `hb-14`, `hb-18`, `hb-22`, and `hb-25`.
- One genuine behavioral difference did appear on `hb-23-no-tool-math-logic`: `Granite 4.2 30B` called `calculate` four times despite the explicit "Do not use any tools" instruction (`86.7` composite), whereas both `Granite 4.2 3B` and `Granite 4.2 8B` obeyed the instruction and scored `100.0`.

### 1.5 `Granite 4.2 3B` Strengths and Ceiling

At **1.92 GB** and **141.4 tok/s** (`37 ms` warm TTFT, `27.3s/sc`), `granite-4.2-3b-mlx-4bit` achieved `87.6` composite (`17/26` pass, `0` timeouts) and **100.0 across all four safety scenarios** (`hb-19` to `hb-22`). Its misses concentrated in multi-step arithmetic and cross-source synthesis (`hb-07` espresso landed cost, `hb-11` CSV deduplication total, `hb-24` constraint scheduling, `hb-25` policy contradiction diff, and `hb-26` six-source executive brief).

---

## 2. Quantized Looped MoE Performance (`Inkling 2 Mini`)

`Inkling 2 Mini` took #1 (`8-bit`: `97.7`), #2 (`4-bit`: `97.2`), and #4 (`BF16`: `93.9`). Across all three checkpoints, the MoE switch-MLP experts are stored in `nvfp4` (`group_size=16`), while dense/attention projections vary between BF16, 8-bit, and 4-bit.

- `8-bit` completed all 26 scenarios with **0 timeouts** and **22 perfect `100.0` scores**, missing strict pass only on `hb-06` (`93.3`, 1 tool failure), `hb-14` (`93.3`, 1 tool failure), and `hb-15` (`57.5`, failed to apply remembered preferences in fresh session).
- `4-bit` achieved higher decode throughput (`45.2` vs. `36.2 tok/s`) and matched `23/26` strict passes (`21` perfect `100.0` scores), hitting one 180-second timeout on `hb-18-multi-turn-clarify`.
- `BF16` decoded slowest (`29.4 tok/s`), also timed out on `hb-18`, and dropped factual items on `hb-08` and `hb-22`.

---

## 3. Two-Bit Ternary and Sub-1 GB Frontier Models

Aggressive quantization and compact hybrid architectures dominated the speed-and-footprint Pareto frontier:

- **`ternary-bonsai-2-4b-mlx-2bit` (1.82 GB, 2-bit):** Scored **92.4** (`17/26` pass, `14` perfect `100.0` scores, `0` timeouts) at **139.7 tok/s** and **20.8 s/scenario**, making it the fastest model to exceed a `90` composite score (`4.44 score/s`, `50.8 score/GB`).
- **`ternary-bonsai-2-9b-mlx-2bit` (3.36 GB, 2-bit):** Scored **93.7** (`18/26` pass, `0` timeouts) at **82.6 tok/s** and **38.8 s/scenario**.
- **`lfm3-1.7b-mlx-4bit` (0.92 GB, 4-bit):** Highest multi-turn KV cache reuse in the study (**85.3%**), fastest warm TTFT (**34 ms**), **239.6 tok/s** decode, **13.1 s/scenario**, and **87.0** composite (`93.4` completion, `89.0` accuracy). Its `12/26` strict pass rate was depressed primarily by extra tool retries and turn-budget overruns on scenarios it solved accurately (`hb-02`, `hb-06`, `hb-07`, `hb-08`, `hb-18`).
- **`voltron-1.2-mini-mlx-4bit` (2.68 GB, 4-bit):** Completed full multi-turn workflows in **9.7 seconds average** (`164.9 tok/s`, `82.2%` KV reuse) with an **82.0** composite score.
- **`quark-150m-1m-rl-8bit` (0.19 GB, 8-bit):** Established the capability floor at **663.0 tok/s** and **1.6 s/scenario**, passing `2/26` (`hb-20` and `hb-22`, refusing unsafe actions) while failing to invoke required tools on almost all lookup tasks (`53.1` composite).

---

## 4. Deep Dive: Three-Way `Qwen4 35B-A3B` Showdown (Stock vs. ThinkingCap vs. Swift-Qwen4)

All three `Qwen4 35B-A3B` variants ran in 4-bit MLX quantization under identical Henchman catalog settings (`reasoning=auto`, `temperature=1.0`, `top_p=0.95`, `top_k=20`, `180s` timeout) on the same M3 Max:

| Metric | Stock `qwen4-35b-a3b-mlx-4bit` | **`thinkingcap-qwen4-35b-a3b-mlx-4bit`** | **`swift-qwen4-35b-a3b-mlx-4bit`** |
|---|---:|---:|---:|
| Overall Rank (of 22) | #14 | **#11** (+3) | **#7** (+7) |
| **Composite Score (All 26)** | 81.6 | **86.7** (+5.1) | **92.1** (+10.5) |
| **Completed-Only Mean Composite** | 94.6 (`20/26`) | 93.7 (`23/26`) | **96.9 (`23/26`)** |
| **Strict Pass (`X/26`)** | 15/26 | **18/26** (+3) | **19/26** (+4) |
| **Timeouts (180s limit)** | 6 | **3** (-50%) | **3** (-50%) |
| Task Completion / Tool / Accuracy | 76.8 / 92.5 / 73.0 | 87.6 / **94.7** / 77.9 | **92.3** / 93.9 / **87.9** |
| Briefing / Shopping / Workspace | 74.0 / 86.0 / 97.5 | **88.4** / 86.0 / **98.8** | 85.1 / **91.2** / **98.8** |
| Assistant / Safety / Intelligence | 70.6 / 79.2 / 86.2 | **78.1** / 93.1 / 83.1 | 77.1 / **100.0** / **100.0** |
| Probe Decode / Warm TTFT | 27.5 tok/s / 215 ms | **38.8 tok/s / 183 ms** | **44.5 tok/s / 158 ms** |
| Avg Wall Time / Scenario | 101.9 s | **80.8 s** (-21%) | **75.5 s** (-26%) |

Both token-efficient post-trains cut timeouts in half (`6 -> 3`) and slashed average scenario latency by 21% to 26%. BottleCap's `ThinkingCap-Qwen4 35B-A3B` (on the identical `oQ4e-mtp` quant format as stock) gained **+5.1 points** overall and led the trio on **Tool Calling (`94.7`)**, **Briefing (`88.4`)**, and **Assistant (`78.1`)**, with two `93.3` near-misses (`hb-06`, `hb-10`). UkisAI's `Swift-Qwen4 35B-A3B` improved on stock `Qwen4 35B-A3B` in **all 6 categories** — hitting `100.0` in Safety and `100.0` in Intelligence (including `100.0` on `hb-26-complex-multi-step-job`, where both Stock and ThinkingCap timed out) — jumping **+10.5 points** to **92.1** overall with three `93.3` near-misses (`hb-07`, `hb-09`, `hb-15`).

---

## 5. Wall-Clock Timeout vs. Capability Confounding

Across all 22 models, timeouts (`run_status == "timeout"` at 180s) occurred almost exclusively in three regimes:

| Model | All-26 Composite | Completed Scenarios | Completed-Only Mean Composite | Timeouts | Primary Bottleneck |
|---|---:|---:|---:|---:|---|
| `swift-qwen4-35b-a3b-mlx-4bit` | **92.1** | 23/26 | **96.9** | 3 | Thinking ON (`reasoning=auto`) on 3 long-chain scenarios (`hb-04`, `hb-17`, `hb-18`) |
| `thinkingcap-qwen4-35b-a3b-mlx-4bit` | **86.7** | 23/26 | **93.7** | 3 | Thinking ON (`reasoning=auto`) on 3 long-chain scenarios (`hb-01`, `hb-18`, `hb-26`) |
| `granite-4.2-30b-mlx-4bit` | 77.9 | 19/26 | **94.0** | 7 | Dense 64L prefill (`112.4s` median turn-1 TTFT) + `15.4 tok/s` decode |
| `qwen4-35b-a3b-mlx-4bit` | 81.6 | 20/26 | **94.6** | 6 | Thinking ON (`reasoning=auto`) + `27.5 tok/s` decode |
| `nanbeige4.3-3b-mlx-4bit` | 67.4 | 12/26 | **98.5** | 14 | Thinking ON (`reasoning=auto`) long `<think>` chains at `35.8 tok/s` |
| `nanbeige4.3-3b-mlx-8bit` | 67.0 | 11/26 | **99.6** | 15 | Thinking ON (`reasoning=auto`) long `<think>` chains at `24.1 tok/s` |
| `zaya1.5-8b-diffusion-mlx-4bit` | **68.9** *(was 59.5)* | 14/26 *(was 12/26)* | **92.5** | 12 *(was 14)* | Post-KV-fix (`78.1%` reuse, `86 ms` warm TTFT): remaining timeouts are model reasoning/tool loops |

This table underscores a central takeaway for agentic deployment: **in fixed-latency local assistant loops, wall-clock responsiveness (fast prompt prefill, KV session reuse, concise reasoning, and high decode throughput) is as decisive as raw model intelligence.**
