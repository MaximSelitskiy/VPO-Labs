#!/usr/bin/env python3
"""Aggregate Locust + system-sampler output and build lab5 graphs.

Input layout (created by run_load_tests.sh):
    results/<stage>/stage.json
    results/<stage>/stats_stats.csv
    results/<stage>/system.csv

Outputs:
    results/summary.csv
    results/summary.md
    results/per_operation.csv
    results/degradation.json
    results/response_time_vs_users.png/.svg
    results/throughput_errors_vs_users.png/.svg
    results/resources_vs_users.png/.svg
    results/operation_p95.png/.svg
"""

from __future__ import annotations

import csv
import json
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

LAB5_DIR = Path(__file__).resolve().parents[1]
RESULTS = LAB5_DIR / "results"

# Success criteria from docs/requirements.md (NFR-PERF-02 and the lab5 plan).
P95_LIMIT_MS = 100.0
ERROR_LIMIT_PCT = 1.0

STRESS_ORDER = [
    "stress_10u",
    "stress_20u",
    "stress_30u",
    "stress_40u",
    "stress_60u",
    "stress_80u",
    "stress_100u",
]
COLORS = {
    "p50": "#2E86AB",
    "p95": "#D1495B",
    "p99": "#6A4C93",
    "throughput": "#2E86AB",
    "errors": "#D1495B",
    "cpu": "#2E86AB",
    "rss": "#6A4C93",
}


def to_float(value: str | None, default: float = 0.0) -> float:
    if value is None or value == "":
        return default
    try:
        return float(value)
    except ValueError:
        return default


def to_int(value: str | None, default: int = 0) -> int:
    if value is None or value == "":
        return default
    try:
        return int(float(value))
    except ValueError:
        return default


def read_stage(stage_dir: Path) -> dict | None:
    stage_file = stage_dir / "stage.json"
    stats_file = stage_dir / "stats_stats.csv"
    if not stage_file.exists() or not stats_file.exists():
        return None

    stage = json.loads(stage_file.read_text(encoding="utf-8"))
    rows = list(csv.DictReader(stats_file.open(encoding="utf-8")))
    if not rows:
        return None

    aggregate = next((row for row in rows if row.get("Name") == "Aggregated"), None)
    if aggregate is None:
        aggregate = rows[-1]

    operations = [row for row in rows if row.get("Name") != "Aggregated"]

    stage["aggregate"] = aggregate
    stage["operations"] = operations

    system_file = stage_dir / "system.csv"
    samples: list[dict] = []
    if system_file.exists():
        with system_file.open(encoding="utf-8") as handle:
            samples = list(csv.DictReader(handle))
    stage["system"] = samples
    return stage


def stage_metrics(stage: dict) -> dict:
    agg = stage["aggregate"]
    requests = to_int(agg.get("Request Count"))
    failures = to_int(agg.get("Failure Count"))
    samples = stage["system"]
    cpu = [to_float(sample.get("cpu_percent")) for sample in samples]
    rss = [to_float(sample.get("session_rss_mb")) for sample in samples]
    procs = [to_float(sample.get("session_processes")) for sample in samples]
    load1 = [to_float(sample.get("load1")) for sample in samples]
    operations = {row.get("Name", ""): row for row in stage["operations"]}

    def avg(values: list[float]) -> float:
        return statistics.fmean(values) if values else 0.0

    def op_p95(name: str) -> float:
        return to_float(operations.get(name, {}).get("95%"))

    def op_p99(name: str) -> float:
        return to_float(operations.get(name, {}).get("99%"))

    return {
        "stage": stage["id"],
        "users": to_int(str(stage["users"])),
        "duration_s": to_float(str(stage["duration_s"])),
        "world_units": to_int(str(stage.get("world_units", 0))),
        "requests": requests,
        "failures": failures,
        "error_rate_pct": (failures / requests * 100.0) if requests else 0.0,
        "throughput_rps": to_float(agg.get("Requests/s")),
        "p50_ms": to_float(agg.get("50%")),
        "p95_ms": to_float(agg.get("95%")),
        "p99_ms": to_float(agg.get("99%")),
        "avg_ms": to_float(agg.get("Average Response Time")),
        "max_ms": to_float(agg.get("Max Response Time")),
        "cpu_avg_pct": avg(cpu),
        "cpu_max_pct": max(cpu) if cpu else 0.0,
        "rss_avg_mb": avg(rss),
        "rss_max_mb": max(rss) if rss else 0.0,
        "procs_avg": avg(procs),
        "load1_avg": avg(load1),
        "render_p95_ms": op_p95("render"),
        "render_p99_ms": op_p99("render"),
        "load_p95_ms": op_p95("load"),
        "save_p95_ms": op_p95("save"),
        "startup_p95_ms": op_p95("startup"),
        "p95_ok": to_float(agg.get("95%")) <= P95_LIMIT_MS,
        "error_ok": (failures / requests * 100.0 if requests else 0.0) <= ERROR_LIMIT_PCT,
    }


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def write_summary_md(path: Path, metrics: list[dict], degradation: dict) -> None:
    lines = [
        "# Lab5 load-test summary",
        "",
        f"Success criteria: p95 <= {P95_LIMIT_MS:.0f} ms, error rate <= {ERROR_LIMIT_PCT:.0f} %.",
        "",
        "| Stage | Users | Requests | Throughput, req/s | Errors, % | p50, ms | p95, ms | p99, ms | Render p95, ms | Load p95, ms | Save p95, ms | CPU avg, % | RSS avg, MB |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for item in metrics:
        lines.append(
            "| {stage} | {users} | {requests} | {throughput_rps:.2f} | {error_rate_pct:.2f} | "
            "{p50_ms:.1f} | {p95_ms:.1f} | {p99_ms:.1f} | {render_p95_ms:.1f} | "
            "{load_p95_ms:.1f} | {save_p95_ms:.1f} | {cpu_avg_pct:.1f} | "
            "{rss_avg_mb:.1f} |".format(**item)
        )
    lines += [
        "",
        "## Degradation",
        "",
        f"- First degraded stress stage by aggregate p95: **{degradation.get('first_degraded_stage') or 'not reached'}**",
        f"- Degradation users: **{degradation.get('degradation_users') or 'n/a'}**",
        f"- Reason: {degradation.get('reason') or 'criteria not exceeded'}",
        f"- First operation-level degradation: **{degradation.get('first_degraded_operation_stage') or 'not reached'}**"
        f" (users: {degradation.get('degradation_operation_users') or 'n/a'})",
        f"- Operation reason: {degradation.get('operation_reason') or 'criteria not exceeded'}",
        f"- Throughput plateau starts at: **{degradation.get('throughput_plateau_start_stage') or 'n/a'}**"
        f" (users: {degradation.get('throughput_plateau_start_users') or 'n/a'})",
        "",
        "Generated by `lab5/scripts/plot_results.py`.",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def style_axis(axis: plt.Axes) -> None:
    axis.grid(True, which="major", linestyle="--", linewidth=0.6, alpha=0.5)
    axis.spines["top"].set_visible(False)


def save_figure(figure: plt.Figure, name: str) -> None:
    figure.tight_layout()
    figure.savefig(RESULTS / f"{name}.png", dpi=150)
    figure.savefig(RESULTS / f"{name}.svg")
    plt.close(figure)


def main() -> int:
    RESULTS.mkdir(parents=True, exist_ok=True)
    stages: list[dict] = []
    for stage_dir in sorted(path for path in RESULTS.iterdir() if path.is_dir()):
        stage = read_stage(stage_dir)
        if stage is not None:
            stages.append(stage)

    if not stages:
        print(f"no stage results in {RESULTS}")
        return 1

    metrics = [stage_metrics(stage) for stage in stages]
    by_id = {item["stage"]: item for item in metrics}
    stress = [by_id[name] for name in STRESS_ORDER if name in by_id]
    stress.sort(key=lambda item: item["users"])

    summary_fields = [
        "stage", "users", "duration_s", "world_units", "requests", "failures",
        "error_rate_pct", "throughput_rps", "p50_ms", "p95_ms", "p99_ms", "avg_ms",
        "max_ms", "render_p95_ms", "render_p99_ms", "load_p95_ms", "save_p95_ms",
        "startup_p95_ms", "cpu_avg_pct", "cpu_max_pct", "rss_avg_mb", "rss_max_mb",
        "procs_avg", "load1_avg", "p95_ok", "error_ok",
    ]
    write_csv(RESULTS / "summary.csv", metrics, summary_fields)

    per_operation: list[dict] = []
    for stage in stages:
        for operation in stage["operations"]:
            requests = to_int(operation.get("Request Count"))
            failures = to_int(operation.get("Failure Count"))
            per_operation.append(
                {
                    "stage": stage["id"],
                    "users": stage["users"],
                    "operation": operation.get("Name", ""),
                    "requests": requests,
                    "failures": failures,
                    "error_rate_pct": (failures / requests * 100.0) if requests else 0.0,
                    "throughput_rps": to_float(operation.get("Requests/s")),
                    "p50_ms": to_float(operation.get("50%")),
                    "p95_ms": to_float(operation.get("95%")),
                    "p99_ms": to_float(operation.get("99%")),
                    "avg_ms": to_float(operation.get("Average Response Time")),
                    "max_ms": to_float(operation.get("Max Response Time")),
                }
            )
    write_csv(
        RESULTS / "per_operation.csv",
        per_operation,
        [
            "stage", "users", "operation", "requests", "failures", "error_rate_pct",
            "throughput_rps", "p50_ms", "p95_ms", "p99_ms", "avg_ms", "max_ms",
        ],
    )

    degradation: dict = {
        "p95_limit_ms": P95_LIMIT_MS,
        "error_limit_pct": ERROR_LIMIT_PCT,
        "first_degraded_stage": None,
        "degradation_users": None,
        "reason": None,
        "first_degraded_operation_stage": None,
        "degradation_operation_users": None,
        "operation_reason": None,
        "throughput_plateau_start_stage": None,
        "throughput_plateau_start_users": None,
        "throughput_peak_rps": max((item["throughput_rps"] for item in stress), default=0.0),
    }
    for item in stress:
        reasons = []
        if item["error_rate_pct"] > ERROR_LIMIT_PCT:
            reasons.append(f"error rate {item['error_rate_pct']:.2f}% > {ERROR_LIMIT_PCT:.0f}%")
        if item["p95_ms"] > P95_LIMIT_MS:
            reasons.append(f"aggregate p95 {item['p95_ms']:.1f} ms > {P95_LIMIT_MS:.0f} ms")
        if reasons:
            degradation["first_degraded_stage"] = item["stage"]
            degradation["degradation_users"] = item["users"]
            degradation["reason"] = "; ".join(reasons)
            break

    # Operation-level degradation: the aggregate p95 can hide a slow operation
    # (render is only ~16% of requests), so check every interactive operation.
    operation_rows = {
        (row["stage"], row["operation"]): row
        for row in per_operation
        if row["operation"] != "startup"
    }
    for item in stress:
        slow = []
        for operation in (
            "render", "load", "save", "place", "assign", "resize",
            "create_unit", "create_item", "negative_place",
        ):
            row = operation_rows.get((item["stage"], operation))
            if row and row["p95_ms"] > P95_LIMIT_MS:
                slow.append(f"{operation} p95 {row['p95_ms']:.1f} ms")
        if slow:
            degradation["first_degraded_operation_stage"] = item["stage"]
            degradation["degradation_operation_users"] = item["users"]
            degradation["operation_reason"] = "; ".join(slow) + f" > {P95_LIMIT_MS:.0f} ms"
            break

    peak = degradation["throughput_peak_rps"]
    if peak > 0 and stress:
        for item in stress:
            if item["throughput_rps"] >= peak * 0.95:
                degradation["throughput_plateau_start_stage"] = item["stage"]
                degradation["throughput_plateau_start_users"] = item["users"]
                break

    (RESULTS / "degradation.json").write_text(
        json.dumps(degradation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    write_summary_md(RESULTS / "summary.md", metrics, degradation)

    # 1. Response time vs users (stress profile) with reference stages.
    if stress:
        figure, axis = plt.subplots(figsize=(10.5, 6))
        users = [item["users"] for item in stress]
        for key, label in (("p50_ms", "p50"), ("p95_ms", "p95"), ("p99_ms", "p99")):
            axis.plot(users, [item[key] for item in stress], marker="o", linewidth=2,
                      color=COLORS[label], label=label)
        axis.axhline(P95_LIMIT_MS, color="#D1495B", linestyle="--", linewidth=1.2,
                     label=f"p95 limit {P95_LIMIT_MS:.0f} ms")
        reference_groups = {
            "baseline_1u": ("x", "#555555", "baseline (1 user)"),
            "recovery_1u": ("x", "#555555", "recovery (1 user)"),
            "load_10u": ("x", "#E08A00", "target load (10 users)"),
            "probe_500_1u": ("D", "#111111", "500-unit probe"),
            "probe_500_10u": ("D", "#111111", None),
        }
        labelled: set[str] = set()
        for name, (marker, color, label) in reference_groups.items():
            if name not in by_id:
                continue
            item = by_id[name]
            axis.scatter([item["users"]], [item["p95_ms"]], marker=marker, s=70,
                         color=color, zorder=5,
                         label=label if label and label not in labelled else None)
            if label:
                labelled.add(label)
            if name.startswith("probe"):
                axis.annotate(f"p95={item['p95_ms']:.0f} ms",
                              (item["users"], item["p95_ms"]), textcoords="offset points",
                              xytext=(6, 8), fontsize=8, color="#111111")
        axis.set_xlabel("Concurrent users")
        axis.set_ylabel("Response time, ms")
        axis.set_title("Response time vs concurrent users (stress profile, 100x100, 150 units)")
        axis.set_xticks(sorted({item["users"] for item in stress}))
        axis.set_xlim(0, 105)
        axis.legend()
        style_axis(axis)
        save_figure(figure, "response_time_vs_users")

        # 1b. Render p95/p99 vs users.  This is the operation that hits the
        # NFR-PERF-02 limit first; the aggregate p95 hides it.
        render_rows = {
            row["stage"]: row for row in per_operation if row["operation"] == "render"
        }
        render_users = [item["users"] for item in stress]
        figure, axis = plt.subplots(figsize=(10.5, 6))
        axis.plot(render_users,
                  [render_rows[item["stage"]]["p95_ms"] for item in stress],
                  marker="o", linewidth=2, color=COLORS["p95"], label="render p95")
        axis.plot(render_users,
                  [render_rows[item["stage"]]["p99_ms"] for item in stress],
                  marker="s", linewidth=2, color=COLORS["p99"], label="render p99")
        axis.axhline(P95_LIMIT_MS, color="#D1495B", linestyle="--", linewidth=1.2,
                     label=f"limit {P95_LIMIT_MS:.0f} ms")
        axis.set_xlabel("Concurrent users")
        axis.set_ylabel("Render response time, ms")
        axis.set_title("Runtime render response vs concurrent users (100x100, 150 units)")
        axis.set_xticks(sorted({item["users"] for item in stress}))
        axis.legend()
        style_axis(axis)
        save_figure(figure, "render_p95_vs_users")

        # 2. Throughput and error rate vs users.
        figure, axis = plt.subplots(figsize=(10.5, 6))
        axis.plot(users, [item["throughput_rps"] for item in stress], marker="o",
                  linewidth=2, color=COLORS["throughput"], label="Throughput, req/s")
        axis.set_xlabel("Concurrent users")
        axis.set_ylabel("Throughput, req/s", color=COLORS["throughput"])
        axis.tick_params(axis="y", labelcolor=COLORS["throughput"])
        axis.set_xticks(sorted({item["users"] for item in stress}))
        style_axis(axis)

        error_axis = axis.twinx()
        error_axis.plot(users, [item["error_rate_pct"] for item in stress], marker="s",
                        linewidth=2, color=COLORS["errors"], label="Error rate, %")
        error_axis.set_ylabel("Error rate, %", color=COLORS["errors"])
        error_axis.tick_params(axis="y", labelcolor=COLORS["errors"])
        error_axis.axhline(ERROR_LIMIT_PCT, color=COLORS["errors"], linestyle=":", linewidth=1.2)
        error_axis.spines["top"].set_visible(False)

        lines = axis.get_lines() + error_axis.get_lines()
        axis.legend(lines, [line.get_label() for line in lines], loc="upper left")
        axis.set_title("Throughput and error rate vs concurrent users")
        save_figure(figure, "throughput_errors_vs_users")

        # 3. CPU and RSS vs users.
        figure, axis = plt.subplots(figsize=(10.5, 6))
        axis.plot(users, [item["cpu_avg_pct"] for item in stress], marker="o",
                  linewidth=2, color=COLORS["cpu"], label="CPU avg, %")
        axis.set_xlabel("Concurrent users")
        axis.set_ylabel("CPU, %", color=COLORS["cpu"])
        axis.tick_params(axis="y", labelcolor=COLORS["cpu"])
        axis.set_xticks(sorted({item["users"] for item in stress}))
        style_axis(axis)

        rss_axis = axis.twinx()
        rss_axis.plot(users, [item["rss_avg_mb"] for item in stress], marker="s",
                      linewidth=2, color=COLORS["rss"], label="Session RSS avg, MB")
        rss_axis.set_ylabel("Session RSS, MB", color=COLORS["rss"])
        rss_axis.tick_params(axis="y", labelcolor=COLORS["rss"])
        rss_axis.spines["top"].set_visible(False)

        lines = axis.get_lines() + rss_axis.get_lines()
        axis.legend(lines, [line.get_label() for line in lines], loc="upper left")
        axis.set_title("Host CPU and session memory vs concurrent users")
        save_figure(figure, "resources_vs_users")

    # 4. Per-operation p95: baseline vs highest stress stage.
    if stress:
        baseline = by_id.get("baseline_1u")
        worst = max(stress, key=lambda item: item["users"])
        operations = sorted({row["operation"] for row in per_operation})
        baseline_map = {
            row["operation"]: row["p95_ms"]
            for row in per_operation
            if baseline and row["stage"] == baseline["stage"]
        }
        worst_map = {
            row["operation"]: row["p95_ms"]
            for row in per_operation
            if row["stage"] == worst["stage"]
        }
        operations = [op for op in operations if op in baseline_map or op in worst_map]
        positions = list(range(len(operations)))
        width = 0.38
        figure, axis = plt.subplots(figsize=(11, 6.5))
        axis.barh([p - width / 2 for p in positions],
                  [baseline_map.get(op, 0.0) for op in operations],
                  height=width, color="#8AB6D6", label="baseline, 1 user")
        axis.barh([p + width / 2 for p in positions],
                  [worst_map.get(op, 0.0) for op in operations],
                  height=width, color="#D1495B", label=f"{worst['stage']}, {worst['users']} users")
        axis.set_yticks(positions)
        axis.set_yticklabels(operations)
        axis.set_xlabel("p95 response time, ms")
        axis.set_title("Per-operation p95: baseline vs highest stress stage")
        axis.legend()
        style_axis(axis)
        save_figure(figure, "operation_p95")

    print(f"stages: {len(metrics)}")
    print(f"degradation: {degradation}")
    print(f"summary: {RESULTS / 'summary.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
