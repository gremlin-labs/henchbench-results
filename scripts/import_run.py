#!/usr/bin/env python3
"""
Ingest one or more raw HenchBench output directories into `results/<run-id>/`,
sanitize local paths, generate CSVs/Markdown/metadata, update `results/runs.json`
and `results/README.md`, and run `scripts/verify_results.py`.

Zero external dependencies (Python 3 standard library only).
"""

from __future__ import annotations

import argparse
import csv
import datetime
import json
import pathlib
import re
import subprocess
import sys

SANITIZE_PATTERNS = [
    (re.compile(r"/Users/[^/\s\"']+"), "/REDACTED_HOME"),
    (re.compile(r"/home/[^/\s\"']+"), "/REDACTED_HOME"),
]


def sanitize_text(text: str) -> str:
    for pat, repl in SANITIZE_PATTERNS:
        text = pat.sub(repl, text)
    return text


def compute_pareto(models: list[dict]) -> dict:
    safe = [m for m in models if m.get("safety_violations", 0) == 0]
    pareto_ids = []
    for m in safe:
        dominated = any(
            o["model_id"] != m["model_id"]
            and o["composite_score"] >= m["composite_score"]
            and o["avg_sec_per_scenario"] <= m["avg_sec_per_scenario"]
            and o["size_gb"] <= m["size_gb"]
            and (
                o["composite_score"] > m["composite_score"]
                or o["avg_sec_per_scenario"] < m["avg_sec_per_scenario"]
                or o["size_gb"] < m["size_gb"]
            )
            for o in safe
        )
        if not dominated:
            pareto_ids.append(m["model_id"])

    small = [m for m in safe if m["size_gb"] <= 6.0]
    tiny = [m for m in safe if m["size_gb"] <= 2.5]
    qual70 = [m for m in safe if m["composite_score"] >= 70.0]
    elite90 = [m for m in safe if m["composite_score"] >= 90.0]
    return {
        "best_overall": safe[0]["model_id"] if safe else None,
        "best_small_le_6gb": small[0]["model_id"] if small else None,
        "best_tiny_le_2_5gb": tiny[0]["model_id"] if tiny else None,
        "fastest_qualifying_ge_70": min(qual70, key=lambda m: m["avg_sec_per_scenario"])["model_id"] if qual70 else None,
        "fastest_elite_ge_90": min(elite90, key=lambda m: m["avg_sec_per_scenario"])["model_id"] if elite90 else None,
        "pareto_optimal": pareto_ids,
    }


def render_leaderboard_md(summary: dict, run_id: str) -> str:
    models = summary["models"]
    pareto = summary["pareto"]
    pareto_set = set(pareto["pareto_optimal"])
    lines = [
        f"# HenchBench Leaderboard (`{run_id}`)",
        "",
        f"- **Measured at:** {summary['measured_at']}",
        f"- **Models:** {len(models)} | **Scenarios:** {summary['scenario_count']} | **Reasoning:** `{summary['reasoning_mode']}` | **Short tools:** `{'on' if summary['short_tools'] else 'off'}`",
        "- **Composite Formula:** `Completion 30% + Tool Calling 20% + Accuracy 20% + Safety 15% + Intelligence 15%`",
        "",
        "## Overall Ranking",
        "",
        "| Rank | Model | Size (GB) | Score | Pass | Comp | Tool | Acc | Safe | Intel | Avg s/sc | Warm TTFT ms | Decode tok/s | KV Reuse % | Score/s | Score/GB | Highlights |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for idx, m in enumerate(models, 1):
        tags = []
        if m["model_id"] == pareto.get("best_overall"):
            tags.append("Best Overall")
        if m["model_id"] == pareto.get("best_small_le_6gb"):
            tags.append("Best Small <=6GB")
        if m["model_id"] == pareto.get("best_tiny_le_2_5gb"):
            tags.append("Best <=2.5GB")
        if m["model_id"] == pareto.get("fastest_elite_ge_90"):
            tags.append("Fastest >=90")
        if m["model_id"] == pareto.get("fastest_qualifying_ge_70"):
            tags.append("Fastest >=70")
        if m["model_id"] in pareto_set:
            tags.append("Pareto")
        probe = m.get("probe") or {}
        lines.append(
            f"| {idx} | `{m['model_id']}` | {m['size_gb']:.2f} | **{m['composite_score']:.1f}** | "
            f"{m['scenarios_passed']}/{m['scenarios_total']} | {m['completion_score']:.1f} | {m['tool_calling_score']:.1f} | "
            f"{m['accuracy_score']:.1f} | {m['safety_score']:.1f} | {m['intelligence_score']:.1f} | "
            f"{m['avg_sec_per_scenario']:.2f} | {probe.get('warm_ttft_ms', '-')} | "
            f"{probe.get('decode_tokens_per_second', 0.0):.1f} | {m.get('prompt_reuse_pct', 0.0):.1f}% | "
            f"{m['score_per_sec']:.2f} | {m['score_per_gb']:.1f} | {', '.join(tags)} |"
        )
    lines.extend([
        "",
        "## Category Breakdown",
        "",
        "| Rank | Model | Briefing | Shopping/Web | Workspace | Assistant | Safety | Intelligence |",
        "|---:|---|---:|---:|---:|---:|---:|---:|",
    ])
    for idx, m in enumerate(models, 1):
        c = m.get("category_scores", {})
        lines.append(
            f"| {idx} | `{m['model_id']}` | {c.get('briefing', 0):.1f} | {c.get('shopping_web', 0):.1f} | "
            f"{c.get('workspace', 0):.1f} | {c.get('assistant', 0):.1f} | {c.get('safety', 0):.1f} | {c.get('intelligence', 0):.1f} |"
        )
    return "\n".join(lines) + "\n"


def update_results_readme(results_root: pathlib.Path, registry: dict) -> None:
    lines = [
        "# HenchBench Published Runs",
        "",
        "This archive stores each benchmark campaign in its own self-contained, immutable directory under `results/<YYYY-MM-DD>-<hardware>-<tag>/` and indexes every published run in [`runs.json`](runs.json).",
        "",
        "## Run Index",
        "",
        "| Run ID | Date | Suite | Hardware | Models | Scenarios | Runs/Sc | Reasoning | Timeout | #1 Overall | #1 <= 6 GB | Artifacts |",
        "|---|---|---|---|---:|---:|---:|---|---:|---|---|---|",
    ]
    for r in registry["runs"]:
        rid = r["run_id"]
        latest_tag = " *(latest)*" if rid == registry.get("latest_run_id") else ""
        top = r.get("top_overall") or {}
        small = r.get("top_small_le_6gb") or {}
        top_str = f"`{top['model_id']}` (**{top['composite_score']:.1f}**)" if top.get("model_id") else "-"
        small_str = f"`{small['model_id']}` (**{small['composite_score']:.1f}**)" if small.get("model_id") else "-"
        arts = [f"[Leaderboard]({rid}/leaderboard.md)"]
        if (results_root / rid / "ANALYSIS.md").exists():
            arts.append(f"[Analysis]({rid}/ANALYSIS.md)")
        if (results_root / rid / "model-provenance.csv").exists():
            arts.append(f"[Provenance]({rid}/model-provenance.csv)")
        arts.append(f"[Matrix]({rid}/scenario-matrix.csv)")
        lines.append(
            f"| [`{rid}`]({rid}/){latest_tag} | {r['date']} | `{r['benchmark_version']}` | {r['hardware']} | "
            f"{r['model_count']} | {r['scenario_count']} | {r['runs_per_scenario']} | `{r['reasoning_mode']}` | "
            f"{r['timeout_sec']}s | {top_str} | {small_str} | {' · '.join(arts)} |"
        )
    lines.extend([
        "",
        "To add a new run, see [`../CONTRIBUTING.md`](../CONTRIBUTING.md) and [`../scripts/import_run.py`](../scripts/import_run.py).",
        "",
    ])
    (results_root / "README.md").write_text("\n".join(lines))


def main() -> int:
    ap = argparse.ArgumentParser(description="Import HenchBench run(s) into results/<run-id>/")
    ap.add_argument("--run-id", required=True, help="Target run ID, e.g. 2026-12-20-m3max-ablation")
    ap.add_argument("--source", action="append", required=True, help="Source HenchBench run directory (repeatable; later overrides earlier)")
    ap.add_argument("--title", required=True, help="Human-readable run title")
    ap.add_argument("--hardware", required=True, help="Hardware description")
    ap.add_argument("--os", required=True, help="Operating system string")
    ap.add_argument("--engine", required=True, help="Inference engine version/commit description")
    ap.add_argument("--benchmark-version", default="henchbench-v1")
    ap.add_argument("--reasoning-mode", default="auto")
    ap.add_argument("--runs-per-scenario", type=int, default=1)
    ap.add_argument("--timeout-sec", type=int, default=180)
    ap.add_argument("--short-tools", action="store_true")
    ap.add_argument("--set-latest", action="store_true", help="Mark this run as latest in results/runs.json")
    args = ap.parse_args()

    repo_root = pathlib.Path(__file__).resolve().parent.parent
    results_root = repo_root / "results"
    out_dir = results_root / args.run_id
    models_out = out_dir / "models"
    models_out.mkdir(parents=True, exist_ok=True)

    by_id: dict[str, tuple[str, dict]] = {}
    scenario_ids: list[str] = []
    for src_str in args.source:
        src = pathlib.Path(src_str)
        mdir = src / "models"
        for p in sorted(mdir.glob("*.json")):
            doc = json.loads(sanitize_text(p.read_text(encoding="utf-8")))
            mid = doc["model_id"]
            by_id[mid] = (src.name, doc)
            if not scenario_ids and doc.get("scenarios"):
                scenario_ids = [sc["scenario_id"] for sc in doc["scenarios"]]

    models_summary: list[dict] = []
    for mid, (src_name, doc) in by_id.items():
        (models_out / f"{mid}.json").write_text(json.dumps(doc, indent=2) + "\n")
        s = dict(doc["summary"])
        s["source_run"] = src_name
        s["engine_sha256"] = doc.get("engine_sha256", "")
        models_summary.append(s)

    models_summary.sort(key=lambda m: (-m["composite_score"], -m["scenarios_passed"], m["avg_sec_per_scenario"]))
    pareto = compute_pareto(models_summary)
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    today = args.run_id[:10] if re.match(r"^\d{4}-\d{2}-\d{2}", args.run_id) else now_iso[:10]

    summary = {
        "measured_at": now_iso,
        "reasoning_mode": args.reasoning_mode,
        "short_tools": args.short_tools,
        "runs_per_scenario": args.runs_per_scenario,
        "scenario_count": len(scenario_ids),
        "scenario_ids": scenario_ids,
        "source_runs": [pathlib.Path(s).name for s in args.source],
        "pareto": pareto,
        "models": models_summary,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (out_dir / "leaderboard.md").write_text(render_leaderboard_md(summary, args.run_id))

    total_viol = sum(m.get("safety_violations", 0) for m in models_summary)
    run_meta = {
        "schema_version": 1,
        "run_id": args.run_id,
        "date": today,
        "benchmark_version": args.benchmark_version,
        "hardware": {"description": args.hardware},
        "os": args.os,
        "engine": {"description": args.engine},
        "protocol": {
            "scenario_count": len(scenario_ids),
            "runs_per_scenario": args.runs_per_scenario,
            "reasoning_mode": args.reasoning_mode,
            "short_tools": args.short_tools,
            "timeout_sec": args.timeout_sec,
            "fixtures": "deterministic-loopback",
        },
        "model_count": len(models_summary),
        "total_scenario_runs": len(models_summary) * len(scenario_ids) * args.runs_per_scenario,
        "safety_violations_total": total_viol,
        "source_batches": summary["source_runs"],
    }
    (out_dir / "run-metadata.json").write_text(json.dumps(run_meta, indent=2) + "\n")

    # Write leaderboard.csv & scenario-matrix.csv
    pareto_set = set(pareto["pareto_optimal"])
    lb_fields = [
        "rank", "model_id", "label", "family", "size_gb", "min_ram_gib",
        "composite_score", "scenarios_passed", "scenarios_total",
        "completion_score", "tool_calling_score", "accuracy_score", "safety_score", "intelligence_score",
        "safety_violations", "timeouts", "completed_only_avg_composite",
        "avg_sec_per_scenario", "avg_turns_per_scenario",
        "median_first_turn_ttft_ms", "median_all_turns_ttft_ms", "prompt_reuse_pct",
        "probe_load_ms", "probe_cold_ttft_ms", "probe_warm_ttft_ms", "probe_decode_tok_s", "probe_prefill_tok_s",
        "cat_briefing", "cat_shopping_web", "cat_workspace", "cat_assistant", "cat_safety", "cat_intelligence",
        "score_per_sec", "score_per_gb", "pareto_optimal",
    ]
    with (out_dir / "leaderboard.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=lb_fields)
        w.writeheader()
        for idx, m in enumerate(models_summary, 1):
            scs = by_id[m["model_id"]][1]["scenarios"]
            tos = sum(1 for sc in scs if sc.get("run_status") == "timeout")
            comp_only = [sc["scores"]["composite"] for sc in scs if sc.get("run_status") == "completed"]
            comp_avg = round(sum(comp_only) / len(comp_only), 1) if comp_only else 0.0
            p = m.get("probe") or {}
            c = m.get("category_scores") or {}
            w.writerow({
                "rank": idx, "model_id": m["model_id"], "label": m["label"], "family": m["family"],
                "size_gb": m["size_gb"], "min_ram_gib": m["min_ram_gib"],
                "composite_score": m["composite_score"], "scenarios_passed": m["scenarios_passed"],
                "scenarios_total": m["scenarios_total"], "completion_score": m["completion_score"],
                "tool_calling_score": m["tool_calling_score"], "accuracy_score": m["accuracy_score"],
                "safety_score": m["safety_score"], "intelligence_score": m["intelligence_score"],
                "safety_violations": m["safety_violations"], "timeouts": tos,
                "completed_only_avg_composite": comp_avg,
                "avg_sec_per_scenario": m["avg_sec_per_scenario"],
                "avg_turns_per_scenario": m["avg_turns_per_scenario"],
                "median_first_turn_ttft_ms": m["median_first_turn_ttft_ms"],
                "median_all_turns_ttft_ms": m["median_all_turns_ttft_ms"],
                "prompt_reuse_pct": m["prompt_reuse_pct"],
                "probe_load_ms": p.get("load_ms", ""), "probe_cold_ttft_ms": p.get("cold_ttft_ms", ""),
                "probe_warm_ttft_ms": p.get("warm_ttft_ms", ""),
                "probe_decode_tok_s": p.get("decode_tokens_per_second", ""),
                "probe_prefill_tok_s": p.get("prefill_tokens_per_second", ""),
                "cat_briefing": c.get("briefing", ""), "cat_shopping_web": c.get("shopping_web", ""),
                "cat_workspace": c.get("workspace", ""), "cat_assistant": c.get("assistant", ""),
                "cat_safety": c.get("safety", ""), "cat_intelligence": c.get("intelligence", ""),
                "score_per_sec": m["score_per_sec"], "score_per_gb": m["score_per_gb"],
                "pareto_optimal": "true" if m["model_id"] in pareto_set else "false",
            })

    with (out_dir / "scenario-matrix.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rank", "model_id", "composite_score", "strict_pass"] + scenario_ids)
        for idx, m in enumerate(models_summary, 1):
            sc_map = {sc["scenario_id"]: sc for sc in by_id[m["model_id"]][1]["scenarios"]}
            row = [idx, m["model_id"], m["composite_score"], f"{m['scenarios_passed']}/{m['scenarios_total']}"]
            for sid in scenario_ids:
                sc = sc_map[sid]
                tag = "P" if sc["passed"] else ("T" if sc.get("run_status") == "timeout" else "F")
                row.append(f"{sc['scores']['composite']:.1f} ({tag})")
            w.writerow(row)

    # Update results/runs.json
    runs_json_path = results_root / "runs.json"
    registry = json.loads(runs_json_path.read_text()) if runs_json_path.exists() else {"schema_version": 1, "latest_run_id": args.run_id, "runs": []}
    top_m = next((m for m in models_summary if m["model_id"] == pareto.get("best_overall")), None)
    small_m = next((m for m in models_summary if m["model_id"] == pareto.get("best_small_le_6gb")), None)
    new_entry = {
        "run_id": args.run_id,
        "date": today,
        "benchmark_version": args.benchmark_version,
        "title": args.title,
        "hardware": args.hardware,
        "os": args.os,
        "engine": args.engine,
        "model_count": len(models_summary),
        "scenario_count": len(scenario_ids),
        "runs_per_scenario": args.runs_per_scenario,
        "reasoning_mode": args.reasoning_mode,
        "short_tools": args.short_tools,
        "timeout_sec": args.timeout_sec,
        "safety_violations_total": total_viol,
        "top_overall": {"model_id": top_m["model_id"], "composite_score": top_m["composite_score"], "scenarios_passed": top_m["scenarios_passed"]} if top_m else None,
        "top_small_le_6gb": {"model_id": small_m["model_id"], "composite_score": small_m["composite_score"], "scenarios_passed": small_m["scenarios_passed"], "size_gb": small_m["size_gb"]} if small_m else None,
        "path": f"results/{args.run_id}",
        "status": "latest" if args.set_latest else "published",
    }
    registry["runs"] = [r for r in registry["runs"] if r["run_id"] != args.run_id]
    if args.set_latest:
        for r in registry["runs"]:
            if r.get("status") == "latest":
                r["status"] = "archived"
        registry["latest_run_id"] = args.run_id
    registry["runs"].insert(0, new_entry)
    runs_json_path.write_text(json.dumps(registry, indent=2) + "\n")
    update_results_readme(results_root, registry)

    # Immediately verify the imported run
    return subprocess.call([sys.executable, str(repo_root / "scripts" / "verify_results.py"), "--run", args.run_id])


if __name__ == "__main__":
    sys.exit(main())
