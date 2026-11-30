"""Run the Playwright UI suite in every available engine and build a matrix.

Usage:
    /path/to/venv/bin/python lab4/scripts/run_ui_matrix.py

Results are written to:
    lab4/reports/ui-<browser>.log     raw unittest output
    lab4/reports/ui-matrix.json       parsed per-test results
    lab4/reports/ui-matrix.md         human-readable matrix
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

LAB4 = Path(__file__).resolve().parents[1]
PROJECT = LAB4.parent
REPORTS = LAB4 / "reports"
BROWSERS = ("chromium", "firefox", "webkit")

START_RE = re.compile(
    r"^(test_\d+_\w+) \(lab4\.ui\.tests\.UiTests\.test_\d+_\w+\) \.\.\.\s*(.*)$"
)
SUMMARY_RE = re.compile(r"^(FAILED|OK) \(.*\)$")


def parse_log(text):
    results = {}
    current = None
    skipped = {}
    for line in text.splitlines():
        match = START_RE.match(line)
        if match:
            current = match.group(1)
            tail = match.group(2).strip()
            if tail in ("ok", "FAIL", "ERROR"):
                results[current] = tail
                current = None
            elif tail.startswith("skipped"):
                results[current] = "skipped"
                skipped[current] = tail
                current = None
            continue
        stripped = line.strip()
        if current and stripped in ("ok", "FAIL", "ERROR"):
            results[current] = stripped
            current = None
            continue
        if current and stripped.startswith("skipped "):
            results[current] = "skipped"
            skipped[current] = stripped
            current = None

    failures = {}
    for match in re.finditer(
        r"^(?:FAIL|ERROR): (test_\d+_\w+) \(lab4\.ui\.tests\.UiTests\.test_\d+_\w+\)\n(.*?)(?=\n(?:FAIL|ERROR): |\n-{20,}\nRan |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    ):
        block = match.group(2)
        messages = [
            line.strip()
            for line in block.splitlines()
            if re.match(
                r"^(AssertionError|Assertion|playwright\._impl\._errors\.\w+|[\w.]*\w+Error|Exception): ",
                line.strip(),
            )
        ]
        failures[match.group(1)] = messages[-1] if messages else block.strip().splitlines()[-1]

    summary = ""
    for line in text.splitlines():
        if SUMMARY_RE.match(line.strip()):
            summary = line.strip()
    return results, failures, skipped, summary


def main():
    REPORTS.mkdir(parents=True, exist_ok=True)
    matrix = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "browsers": {},
    }
    all_tests = []

    env_base = os.environ.copy()
    env_base["PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS"] = "1"

    for browser in BROWSERS:
        env = {**env_base, "BROWSER": browser}
        print(f"=== {browser} ===")
        proc = subprocess.run(
            [sys.executable, "manage.py", "test", "lab4.ui", "-v", "2"],
            cwd=PROJECT,
            env=env,
            capture_output=True,
            text=True,
            timeout=1800,
        )
        log_path = REPORTS / f"ui-{browser}.log"
        log_path.write_text(proc.stdout + proc.stderr, encoding="utf-8")
        results, failures, skipped, summary = parse_log(proc.stdout + proc.stderr)
        all_tests = list(dict.fromkeys(all_tests + list(results)))
        matrix["browsers"][browser] = {
            "exit_code": proc.returncode,
            "summary": summary,
            "results": results,
            "failures": failures,
            "skipped": skipped,
            "log": str(log_path.relative_to(PROJECT)),
        }
        passed = sum(1 for value in results.values() if value == "ok")
        failed = sum(1 for value in results.values() if value in ("FAIL", "ERROR"))
        print(f"{browser}: {passed} pass, {failed} fail — {summary}")

    matrix["tests"] = all_tests
    (REPORTS / "ui-matrix.json").write_text(
        json.dumps(matrix, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    icons = {"ok": "✅", "FAIL": "❌", "ERROR": "❌", "skipped": "⏭️"}
    lines = [
        "# UI-матрица: Playwright × браузеры",
        "",
        f"Сгенерировано: {matrix['generated_at'].replace('T', ' ')}",
        "",
        "| # | Тест | " + " | ".join(BROWSERS) + " |",
        "|---|---|" + "---|" * len(BROWSERS),
    ]
    for index, test in enumerate(all_tests, start=1):
        cells = []
        for browser in BROWSERS:
            value = matrix["browsers"][browser]["results"].get(test, "—")
            cells.append(icons.get(value, value))
        lines.append(f"| {index} | `{test}` | " + " | ".join(cells) + " |")

    lines.extend(["", "## Сводка", ""])
    for browser in BROWSERS:
        info = matrix["browsers"][browser]
        passed = sum(1 for value in info["results"].values() if value == "ok")
        failed = sum(1 for value in info["results"].values() if value in ("FAIL", "ERROR"))
        lines.append(
            f"- **{browser}**: {passed} pass / {failed} fail — `{info['summary'] or 'нет summary'}` "
            f"(лог: `{info['log']}`)"
        )

    lines.extend(["", "## Подтверждённые дефекты", ""])
    seen = set()
    for browser in BROWSERS:
        for test, message in matrix["browsers"][browser]["failures"].items():
            key = (test, message)
            if key in seen:
                continue
            seen.add(key)
            where = [
                name
                for name in BROWSERS
                if matrix["browsers"][name]["failures"].get(test) == message
            ]
            lines.append(f"- `{test}` — {message}")
            lines.append(f"  - браузеры: {', '.join(where)}")
    lines.append("")

    (REPORTS / "ui-matrix.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"written {REPORTS / 'ui-matrix.md'}")


if __name__ == "__main__":
    main()
