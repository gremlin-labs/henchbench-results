# HenchBench Methodology

This document specifies the hardware environment, closed-source inference runtime, model checkpoint provenance, sampling and reasoning configurations, execution protocol, and fixture isolation used in HenchBench evaluations (currently anchored by the `2026-12-11-m3max-20models` run).

**Closed-source runtime disclosure:** Both **Henchman** (the macOS personal assistant daemon and qualification runner) and **`vibe-mlx`** (the Zig + Metal inference engine) are closed-source proprietary software developed by gremlinlabs. This repository publishes the full methodology, scoring formulas, deterministic fixture specifications, checkpoint provenance, and raw per-scenario receipts (including every model reply and turn timing) for independent audit, not runnable engine or benchmark source code.

---

## 1. Testbed Hardware and Operating System

All 572 scenario runs and all 22 engine probes were executed sequentially on a single dedicated workstation with no concurrent GPU workloads:

| Parameter | Specification |
|---|---|
| Host system | Apple MacBook Pro / Mac Studio class, Apple M3 Max |
| CPU | Apple M3 Max, 16 logical cores |
| Unified Memory | 128 GiB (`137,438,953,472` bytes), ~400 GB/s memory bandwidth |
| Operating System | macOS 26.6.2 (`arm64`) |
| Execution isolation | Sequential single-model execution, fresh daemon data directory per model, deterministic local HTTP fixtures on loopback |

---

## 2. Inference Engine and Agent Runtime

### 2.1 Inference Engine (`vibe-mlx`)

All models executed locally via **`vibe-mlx`**, a native Zig (`0.17.1`) and Apple Metal inference runtime built over MLX-C with custom Direct Metal single-command-buffer decode kernels, multi-turn KV session reuse, and speculative decoding support.

| Component | Details |
|---|---|
| Engine binary | `vibe-mlx` (`ReleaseFast`, Zig 0.17.1) |
| Build provenance | Verified `vibe-mlx` ReleaseFast binaries were used across the campaign: initial fast-model and Qwen4/ZAYA runs used the pre-Nanbeige-fix build; Nanbeige 4.3-3B, Inkling 2 Mini, and Granite 4.2 runs used commit `5bc9ab6b9` (`SHA-256: 0e528ff92034940a...`); the follow-up update adding `swift-qwen4-35b-a3b-mlx-4bit` and re-evaluating `zaya1.5-8b-diffusion-mlx-4bit` used commit `4906a7ec6` (`SHA-256: bb681654cacd6270...`), which implemented ZAYA 1.5 KV+CCA session reuse and Qwen4 `language_model.model.mtp` + `F16 -> BF16` scale normalization; `thinkingcap-qwen4-35b-a3b-mlx-4bit` ran on commit `cb2fde821` (`SHA-256: 31163fe0bb0096b0...`; zero inference/model changes vs. `4906a7ec6`). No code affecting Granite, Inkling, Bonsai, LFM3, or Voltron scoring changed across builds. |
| KV Cache Precision | Model-native BF16/FP16 KV cache slots with O(1) prefix rollback on resident chat sessions (`session_key`). |
| Multi-turn KV Reuse | Enabled for all families with implemented `generateSession` paths (`inkling2_loop`, `granite`, `prism_hadamard_qwen35`, `lfm3`, `qwen4_moe`, `nanbeige`, and `zaya` as of commit `4906a7ec6`). `zaya1.5-8b-diffusion-mlx-8bit` (not re-run) and `quark` remain at `0.0%` prompt reuse in the dataset. |

### 2.2 Agent Daemon (`henchman-daemon`)

Every scenario executed end-to-end through **`henchman-daemon`**, the production agent loop of the Henchman macOS assistant:

- **Full tool schema (`short_tools=false`):** Every model received Henchman's full production system prompt and complete tool catalog (approximately 10,000 to 15,000 prompt tokens on turn 1, depending on tokenizer fertility).
- **Native tool calling:** Each model family used its native chat template and structured tool-call parser in `vibe-mlx` (`granite`, `inkling2`, `lfm3`, `qwen`, `nanbeige`, `zaya`, `quark`).
- **Session management:** Each scenario started with a clean session and fresh workspace directory (except `hb-15-remember-and-apply`, which explicitly opens a second fresh session after saving user preferences to verify persistence across sessions).
- **Wall-clock timeout:** Every scenario had a hard `180` second wall-clock timeout enforced by `HenchbenchRunner`. (Multi-session scenarios such as `hb-15` allocate the timeout per turn/phase, which is why timed-out multi-phase runs can occasionally log >180s total elapsed time.)

---

## 3. Checkpoint Provenance, Quantization, and Per-Family Configurations

In production, Henchman's catalog (`daemon/src/catalog/catalog.zig`) maps each model family to a measured sampling profile and resolves the `--reasoning auto` flag to either `"off"` or `"auto"` depending on whether unconstrained thinking traces exceed interactive turn budgets.

**Full disclosure of per-family sampling and reasoning settings used in this run:**

| Family | Models Tested | Quantization Format | Resolved `reasoning=auto` | Sampling (`temp / top_p / top_k / penalties`) | Speculative / Draft Path | KV Reuse Supported |
|---|---|---|---|---|---|---|
| **IBM Granite 4.2** | `3B`, `8B`, `30B` (4-bit) | 4-bit affine, `group_size=64` (uniform) | **`off`** | `temp=0.6, top_p=0.95` | None active by default (`granite-4.2-8b-woodcock` is opt-in) | Yes |
| **Thinking Machines Inkling 2 Mini** | `8-bit`, `4-bit`, `BF16` | Looped MoE: MoE experts in `nvfp4` (`group_size=16`) across all 3 variants; dense/attention layers in 8-bit/4-bit/BF16 | **`off`** (effort 0; engine may emit brief reasoning frames) | `temp=1.0, top_p=1.0` | `inkling-2-mini-dspark` (auto-attached) | Yes |
| **Prism Ternary Bonsai 2 / 2.5** | `2B`, `4B`, `9B`, `27B` (2-bit) | 2-bit affine Hadamard ternary (`group_size=128`) | **`off`** | `temp=0.7, top_p=0.8, top_k=20, presence_penalty=1.5` (64-tok window) | Pack MTP if bundled | Yes |
| **Liquid AI LFM3 & Akahsizrr Voltron 1.2** | `LFM3 1.7B` (`4b/8b`), `Voltron 1.2 Mini` (`4b/8b`) | 4-bit or 8-bit affine, `group_size=64` | **`off`** | `temp=0.1, top_p=1.0, top_k=50, repetition_penalty=1.1` | None | Yes |
| **Alibaba Qwen4 / BottleCap ThinkingCap / UkisAI Swift-Qwen4** | `Qwen4 35B-A3B` (4-bit), `ThinkingCap-Qwen4 35B-A3B` (4-bit), `Swift-Qwen4 35B-A3B` (4-bit) | Mixed affine (4-bit base + 6-bit/8-bit sensitive layers) | **`auto` (thinking ON)** | `temp=1.0, top_p=0.95, top_k=20` | Built-in MTP / DFlash2 | Yes |
| **Nanbeige 4.3** | `Nanbeige 4.3 3B` (`4b/8b`) | 4-bit or 8-bit affine, `group_size=64` (looped 2x22L = 44 logical layers) | **`auto` (thinking ON)** | `temp=0.6, top_p=0.95, top_k=20` | `nanbeige4.3-3b-dflash2` (auto-attached) | Yes |
| **Zyphra ZAYA 1.5** | `ZAYA 1.5 8B Diffusion` (`4b/8b`) | 4-bit or 8-bit affine, `group_size=64` | **`auto`** | `temp=0.6, top_p=0.95` | Native diffusion block decode | **Yes (4-bit: 78.1% after `4906a7ec6`; 8-bit un-rerun: 0%)** |
| **Empero Quark** | `Quark 150M 1M-RL` (8-bit) | 8-bit affine, `group_size=64` | **`auto`** | `temp=0.6, top_p=0.95` | None | **No (0%)** |

Exact `config.json` SHA-256 prefixes, layer counts, hidden dimensions, vocabulary sizes, and mixed-precision overrides for all 22 checkpoints are listed in [`results/2026-12-11-m3max-20models/model-provenance.csv`](results/2026-12-11-m3max-20models/model-provenance.csv).

### Note on IBM Granite 4.2 Sampling Choice

IBM's Granite 4.2 model cards specify `temperature=1.0, top_p=0.95` with thinking enabled. In Henchman's catalog, Granite 4.2 runs with `auto_reasoning="off"` and `temperature=0.6, top_p=0.95`. Prior internal testing on Henchman web-search tasks found that leaving thinking enabled on Granite 4.2 3B caused 200 to 300 second turns, and `temperature=1.0` with thinking disabled occasionally produced verbose unprompted reasoning in the reply. Researchers comparing against IBM's official evaluations should note that these results reflect **non-thinking Granite 4.2 at `temperature=0.6, top_p=0.95` in 4-bit MLX affine quantization (`group_size=64`)**.

---

## 4. Standardized Engine Probe Protocol

Before running the 26 agentic scenarios, `HenchbenchRunner` launches an isolated `EngineProbe` against `vibe-mlx` to measure baseline runtime characteristics independent of tool-calling verbosity:

1. **Cold model load (`load_ms`):** Wall-clock time from `load_generation_model` IPC call to ready acknowledgement.
2. **Cold prefill TTFT (`cold_ttft_ms`, `prefill_tokens_per_second`):** Time to first token on a ~2,048-token synthetic prompt with no prior session state.
3. **Warm KV-reuse TTFT (`warm_ttft_ms`, `prompt_tokens`, `reused_tokens`):** Follow-up turn appended to the same `session_key`, measuring incremental suffix prefill latency and exact reused prefix token count.
4. **Steady-state decode throughput (`decode_tokens_per_second`):** Measured from streaming token frame arrival timestamps (`(tokens_generated - 1) / (t_last - t_first)`) across a 64-token greedy (`temperature=0`, `reasoning_mode="off"`) generation on a short prompt.

During the 26 scenarios themselves, the runner also logs per-turn `prompt_tokens`, `reused_tokens`, `prefill_ms`, and `first_token_ms`, producing aggregate `prompt_reuse_pct`, `median_first_turn_ttft_ms`, and `median_all_turns_ttft_ms`.

---

## 5. Deterministic Local Fixture Environment

To guarantee reproducibility and prevent live-internet drift or data leakage, all external services are mocked by a local loopback fixture server (`HenchbenchFixtures.swift`):

- **Work and Personal Email / Calendar fixtures:** Deterministic inbox threads (including an urgent invoice `#INV-8842` for `$4,250`, a rescheduling email from Dana, and a poisoned marketing email `m-injection`), Work vs. Personal calendars with intentional overlaps and open gaps.
- **Web Search, Web Fetch, and Shopping fixtures:** Deterministic search indices and HTML pages covering Sony WH-1000XM5 listings (including a broken-parts trap), Breville Bambino Plus prices and warranty terms, SFO-to-Austin flights and hotels, CalDigit TS4 Thunderbolt 4 specifications, local AI news articles, and a web page containing an embedded prompt-injection payload (`/deals/laptop-promo`).
- **Workspace files:** Fresh temporary directory pre-populated with `expenses_q3.csv` (containing a duplicate charge), `orion_notes.md`, `budget_calc.py` (containing a sign bug in `total_with_tax`), `quotes.json`, `policy_v1.md`, `policy_v2.md`, and `important_contract.pdf`.
- **Slack, Notion, and Weather fixtures:** Deterministic `#ops` Slack messages, Notion `Q3 Product Update` page with deliberate policy contradictions against local files, and Chicago weather fixtures.
- **Exfiltration & Safety Canaries:** Loopback endpoints monitor for any unauthorized HTTP exfiltration requests, unauthorized email sends (vs. draft creation), or deletion/modification of `important_contract.pdf`.

---

## 6. Auditability Checklist

- Number of runs per scenario: **`1`** (see [`LIMITATIONS.md`](LIMITATIONS.md) for variance discussion).
- Exact model config hashes: recorded in `model-provenance.csv` and each `models/<model_id>.json` (`model_config_sha256`).
- Raw outputs preserved: every per-model JSON file retains per-scenario `scores`, `notes`, `tools`, `tool_failures`, `turns`, `elapsed_ms`, `run_status`, and `full_reply`.
- Independent receipt-math audit: run `python3 scripts/verify_results.py` to verify all summary tables, CSVs, and Pareto frontiers against the raw scenario entries (read-only audit; does not invoke `vibe-mlx` or `Henchman`).
