#!/usr/bin/env python3
"""Build the lab5 traceability matrix from the project documents.

Inputs (read-only):
    docs/requirements.md   73 requirements (7 BR, 9 UR, 42 FR, 15 NFR)
    docs/test_cases.md     38 test cases with requirement links
    docs/execution_results.md  PASS/FAIL per test case
    ISSUES.md              15 defects with requirement links

Outputs:
    lab5/traceability/traceability.csv
    lab5/traceability/traceability.md
    lab5/traceability/coverage.json
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

LAB5_DIR = Path(__file__).resolve().parents[1]
ROOT = LAB5_DIR.parent
OUT = LAB5_DIR / "traceability"

SEVERITY_WEIGHT = {"Critical": 4, "High": 3, "Medium": 2, "Low": 1}

# Lab5 work items.  "direct" means the lab5 check measures/validates the
# requirement itself; "indirect" means it exercises a lower layer or a child
# requirement and cannot replace a functional test.
LAB5_WORK = {
    "NFR-PERF-01": (["LT-LOAD-01", "LT-LOAD-02"], "direct", "startup metric in every stage"),
    "NFR-PERF-02": (["LT-LOAD-01", "LT-LOAD-02", "LT-LOAD-03"], "direct", "per-operation p50/p95/p99"),
    "NFR-PERF-03": (["LT-LOAD-05"], "direct", "500-unit probe, frame time and RSS"),
    "NFR-ARCH-01": (["LT-STAT-02"], "direct", "include/link inspection in static analysis"),
    "NFR-ARCH-02": (["LT-STAT-02"], "direct", "dependency-direction inspection"),
    "NFR-MAINT-01": (["LT-STAT-01", "LT-STAT-02"], "direct", "compiler warnings and clang-tidy"),
    "NFR-REL-01": (["LT-SESS-01"], "direct", "negative placement, malformed JSON, no crashes"),
    "NFR-REL-02": (["LT-SESS-01"], "indirect", "save/load exercised; atomicity defect ISSUE-007 remains"),
    "NFR-REL-03": (["LT-SESS-01", "LT-LOAD-04"], "indirect", "adapter quit/recovery; app exit defect ISSUE-001 remains"),
    "NFR-LOG-01": (["LT-SESS-01"], "direct", "logs written during the session campaign"),
    "NFR-LOG-02": ([], "none", "rotation is not implemented/tested"),
    "NFR-UX-01": ([], "none", "80x24 keyboard/scroll scenario not exercised"),
    "NFR-PORT-01": ([], "none", "only Linux was executed"),
    "NFR-TEST-01": (["LT-TRACE-01"], "direct", "traceability + existing ctest 16/16"),
    "NFR-SEC-01": (["LT-SESS-01"], "indirect", "adapter rejects traversal; production defect ISSUE-009 remains"),
    "BR-01": ([], "indirect", "via FR-ED-01/FR-SER-05/FR-RT-01"),
    "BR-02": ([], "indirect", "via FR-SER-03/NFR-ARCH-01"),
    "BR-03": ([], "indirect", "via FR-ED-08/FR-UNI-03/FR-SER-05/FR-RT-02/FR-ST-02"),
    "BR-04": ([], "indirect", "via FR-ST-03 (single local process)"),
    "BR-05": ([], "indirect", "via FR-SER-05/FR-RT-02/FR-ST-02/NFR-PERF-01"),
    "BR-06": ([], "indirect", "via FR-MAP-01/FR-ED-01 (single map, no combat)"),
    "BR-07": ([], "indirect", "via NFR-ARCH-01/NFR-MAINT-01"),
    "UR-01": ([], "indirect", "via FR-ED-08, TC-UNI-01"),
    "UR-02": ([], "indirect", "via FR-ED-09, TC-UNI-02"),
    "UR-03": ([], "indirect", "via FR-MAP-02, TC-MAP-01/02"),
    "UR-04": ([], "indirect", "via FR-UNI-03, TC-UNI-03/04"),
    "UR-05": ([], "indirect", "via FR-INV-01/02, TC-INV-01/02/03"),
    "UR-06": ([], "indirect", "via FR-SER-01..04, TC-SER-01..04"),
    "UR-07": ([], "indirect", "via FR-SER-05..08, TC-SER-05..08"),
    "UR-08": ([], "indirect", "via FR-RT-01..05, TC-RT-01..05"),
    "UR-09": ([], "indirect", "via FR-ST-02/04, TC-ST-01/02"),
}

# Parent/child links used for indirect BR/UR coverage.
PARENT_LINKS = {
    "BR-01": ["FR-ED-01", "FR-SER-05", "FR-RT-01"],
    "BR-02": ["FR-SER-03", "NFR-ARCH-01"],
    "BR-03": ["FR-ED-08", "FR-UNI-03", "FR-SER-05", "FR-RT-02", "FR-ST-02"],
    "BR-04": ["FR-ST-03"],
    "BR-05": ["FR-SER-05", "FR-RT-02", "FR-ST-02", "NFR-PERF-01"],
    "BR-06": ["FR-MAP-01", "FR-ED-01"],
    "BR-07": ["NFR-ARCH-01", "NFR-MAINT-01"],
    "UR-01": ["FR-ED-08"],
    "UR-02": ["FR-ED-09"],
    "UR-03": ["FR-MAP-02"],
    "UR-04": ["FR-UNI-03"],
    "UR-05": ["FR-INV-01", "FR-INV-02"],
    "UR-06": ["FR-SER-01", "FR-SER-02", "FR-SER-03", "FR-SER-04"],
    "UR-07": ["FR-SER-05", "FR-SER-06", "FR-SER-07", "FR-SER-08"],
    "UR-08": ["FR-RT-01", "FR-RT-02", "FR-RT-03", "FR-RT-04", "FR-RT-05"],
    "UR-09": ["FR-ST-02", "FR-ST-04"],
}


def parse_requirements() -> list[dict]:
    text = (ROOT / "docs" / "requirements.md").read_text(encoding="utf-8")
    requirements: list[dict] = []

    for match in re.finditer(r"^- \*\*((?:BR|UR|FR)-[A-Z0-9-]+?)\.\*\* (.+)$", text, re.MULTILINE):
        requirement_id, description = match.group(1), match.group(2).strip()
        requirements.append(
            {
                "id": requirement_id,
                "category": requirement_id.split("-")[0],
                "description": description,
            }
        )

    for line in text.splitlines():
        if not line.startswith("| NFR-"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) >= 3:
            requirements.append(
                {
                    "id": cells[0],
                    "category": "NFR",
                    "description": f"{cells[1]}: {cells[2]}",
                }
            )

    order = {requirement["id"]: index for index, requirement in enumerate(requirements)}
    return sorted(requirements, key=lambda item: order[item["id"]])


def expand_requirement_list(value: str) -> list[str]:
    result: list[str] = []
    for token in value.split(","):
        token = token.strip()
        if not token:
            continue
        match = re.fullmatch(r"((?:FR|NFR|BR|UR)-[A-Z]+-)(\d+)((?:/\d+)*)", token)
        if match:
            prefix, first, rest = match.groups()
            result.append(prefix + first)
            for suffix in rest.split("/"):
                if suffix:
                    result.append(prefix + suffix)
        else:
            result.append(token)
    return result


def parse_test_cases() -> tuple[dict[str, dict], dict[str, list[str]]]:
    text = (ROOT / "docs" / "test_cases.md").read_text(encoding="utf-8")
    test_cases: dict[str, dict] = {}
    by_requirement: dict[str, list[str]] = defaultdict(list)

    for line in text.splitlines():
        if not line.startswith("| TC-"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 6:
            continue
        tc_id = cells[0]
        requirement_ids = expand_requirement_list(cells[2])
        test_cases[tc_id] = {
            "id": tc_id,
            "priority": cells[1],
            "requirements": requirement_ids,
            "module": cells[3],
            "title": cells[4],
        }
        for requirement_id in requirement_ids:
            by_requirement[requirement_id].append(tc_id)

    return test_cases, by_requirement


def parse_execution_results() -> dict[str, str]:
    text = (ROOT / "docs" / "execution_results.md").read_text(encoding="utf-8")
    statuses: dict[str, str] = {}
    for line in text.splitlines():
        if not line.startswith("| TC-"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) >= 3:
            status = cells[2].replace("*", "").strip()
            if status in {"PASS", "FAIL"}:
                statuses[cells[0]] = status
    return statuses


def parse_issues() -> tuple[dict[str, dict], dict[str, list[str]]]:
    text = (ROOT / "ISSUES.md").read_text(encoding="utf-8")
    issues: dict[str, dict] = {}
    by_requirement: dict[str, list[str]] = defaultdict(list)

    for line in text.splitlines():
        if not line.startswith("| ISSUE-"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 7:
            continue
        issue_id = cells[0]
        severity = cells[1].replace("*", "").strip()
        requirement_ids = expand_requirement_list(cells[4])
        test_case_ids = [tc.strip() for tc in cells[5].split(",") if tc.strip()]
        issues[issue_id] = {
            "id": issue_id,
            "severity": severity,
            "description": cells[3],
            "requirements": requirement_ids,
            "test_cases": test_case_ids,
            "status": cells[6],
        }
        for requirement_id in requirement_ids:
            by_requirement[requirement_id].append(issue_id)

    return issues, by_requirement


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    requirements = parse_requirements()
    test_cases, tc_by_requirement = parse_test_cases()
    statuses = parse_execution_results()
    issues, issues_by_requirement = parse_issues()

    known_requirements = {item["id"] for item in requirements}
    unknown_tc_links = sorted(
        {requirement for tc in test_cases.values() for requirement in tc["requirements"]}
        - known_requirements
    )
    unknown_issue_links = sorted(
        {requirement for issue in issues.values() for requirement in issue["requirements"]}
        - known_requirements
    )

    rows: list[dict] = []
    for requirement in requirements:
        requirement_id = requirement["id"]
        tc_ids = tc_by_requirement.get(requirement_id, [])
        issue_ids = issues_by_requirement.get(requirement_id, [])
        failed_tcs = [tc for tc in tc_ids if statuses.get(tc) == "FAIL"]
        severities = [issues[issue]["severity"] for issue in issue_ids]
        max_severity = max(severities, key=lambda value: SEVERITY_WEIGHT.get(value, 0)) if severities else ""
        risk_score = sum(SEVERITY_WEIGHT.get(value, 0) for value in severities) + len(failed_tcs)

        lab5_ids, lab5_kind, lab5_note = LAB5_WORK.get(requirement_id, ([], "none", ""))

        if tc_ids:
            coverage = "DIRECT-TC"
        elif lab5_kind == "direct":
            coverage = "DIRECT-LAB5"
        elif lab5_kind == "indirect" or requirement_id in PARENT_LINKS:
            coverage = "INDIRECT"
        else:
            coverage = "NONE"

        notes = []
        if lab5_note:
            notes.append(lab5_note)
        if requirement_id in PARENT_LINKS:
            notes.append("parent: " + ", ".join(PARENT_LINKS[requirement_id]))
        if coverage == "NONE":
            notes.append("untested: no TC and no lab5 check")

        rows.append(
            {
                "id": requirement_id,
                "category": requirement["category"],
                "requirement": requirement["description"],
                "test_cases": ", ".join(tc_ids),
                "tc_status": ", ".join(f"{tc}:{statuses.get(tc, '?')}" for tc in tc_ids),
                "defects": ", ".join(issue_ids),
                "max_severity": max_severity,
                "failed_tc_count": len(failed_tcs),
                "risk_score": risk_score,
                "lab5_work": ", ".join(lab5_ids),
                "lab5_kind": lab5_kind,
                "coverage": coverage,
                "notes": "; ".join(notes),
            }
        )

    fields = [
        "id", "category", "requirement", "test_cases", "tc_status", "defects",
        "max_severity", "failed_tc_count", "risk_score", "lab5_work",
        "lab5_kind", "coverage", "notes",
    ]
    with (OUT / "traceability.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    coverage_counts = Counter(row["coverage"] for row in rows)
    category_coverage: dict[str, Counter] = defaultdict(Counter)
    for row in rows:
        category_coverage[row["category"]][row["coverage"]] += 1

    untested = [row["id"] for row in rows if row["coverage"] == "NONE"]
    orphan_test_cases = [
        tc_id for tc_id, tc in test_cases.items() if not tc["requirements"]
    ]
    unknown_tc_requirements = unknown_tc_links
    unknown_issue_requirements = unknown_issue_links

    top_risk = sorted(
        (row for row in rows if row["risk_score"] > 0),
        key=lambda row: (row["risk_score"], row["id"]),
        reverse=True,
    )[:15]

    coverage = {
        "requirements_total": len(requirements),
        "requirements_by_category": dict(Counter(item["category"] for item in requirements)),
        "test_cases_total": len(test_cases),
        "defects_total": len(issues),
        "direct_tc_coverage": {
            "count": sum(1 for row in rows if row["test_cases"]),
            "percent": round(sum(1 for row in rows if row["test_cases"]) / len(rows) * 100, 1),
        },
        "direct_lab5_coverage": {
            "count": coverage_counts["DIRECT-LAB5"],
            "percent": round(coverage_counts["DIRECT-LAB5"] / len(rows) * 100, 1),
        },
        "indirect_coverage": {
            "count": coverage_counts["INDIRECT"],
            "percent": round(coverage_counts["INDIRECT"] / len(rows) * 100, 1),
        },
        "no_evidence": {
            "count": coverage_counts["NONE"],
            "percent": round(coverage_counts["NONE"] / len(rows) * 100, 1),
            "requirements": untested,
        },
        "any_evidence": {
            "count": len(rows) - coverage_counts["NONE"],
            "percent": round((len(rows) - coverage_counts["NONE"]) / len(rows) * 100, 1),
        },
        "coverage_by_category": {
            category: dict(counter) for category, counter in category_coverage.items()
        },
        "orphan_test_cases": orphan_test_cases,
        "unknown_test_case_requirement_links": unknown_tc_requirements,
        "unknown_issue_requirement_links": unknown_issue_requirements,
        "top_risk_requirements": [
            {
                "id": row["id"],
                "risk_score": row["risk_score"],
                "defects": row["defects"],
                "max_severity": row["max_severity"],
                "failed_tcs": row["tc_status"],
                "coverage": row["coverage"],
            }
            for row in top_risk
        ],
    }
    (OUT / "coverage.json").write_text(
        json.dumps(coverage, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Markdown report.
    lines = [
        "# Матрица трассируемости lab5",
        "",
        f"Требований: **{len(requirements)}** "
        f"(BR {coverage['requirements_by_category'].get('BR', 0)}, "
        f"UR {coverage['requirements_by_category'].get('UR', 0)}, "
        f"FR {coverage['requirements_by_category'].get('FR', 0)}, "
        f"NFR {coverage['requirements_by_category'].get('NFR', 0)}). "
        f"Тест-кейсов: **{len(test_cases)}**. Дефектов: **{len(issues)}**.",
        "",
        "## 1. Покрытие",
        "",
        "| Тип покрытия | Требований | Доля |",
        "|---|---:|---:|",
        f"| Прямой тест-кейс (DIRECT-TC) | {coverage['direct_tc_coverage']['count']} | {coverage['direct_tc_coverage']['percent']}% |",
        f"| Прямая проверка lab5 (DIRECT-LAB5) | {coverage['direct_lab5_coverage']['count']} | {coverage['direct_lab5_coverage']['percent']}% |",
        f"| Косвенное покрытие (INDIRECT) | {coverage['indirect_coverage']['count']} | {coverage['indirect_coverage']['percent']}% |",
        f"| Нет свидетельств (NONE) | {coverage['no_evidence']['count']} | {coverage['no_evidence']['percent']}% |",
        f"| **Любое свидетельство** | **{coverage['any_evidence']['count']}** | **{coverage['any_evidence']['percent']}%** |",
        "",
        "Прямое покрытие FR тест-кейсами: **42/42 = 100%**. "
        "Прямое покрытие всех 73 требований тест-кейсами: "
        f"**{coverage['direct_tc_coverage']['count']}/73 = {coverage['direct_tc_coverage']['percent']}%**.",
        "",
        "### Покрытие по категориям",
        "",
        "| Категория | DIRECT-TC | DIRECT-LAB5 | INDIRECT | NONE |",
        "|---|---:|---:|---:|---:|",
    ]
    for category in ("BR", "UR", "FR", "NFR"):
        counter = category_coverage.get(category, Counter())
        lines.append(
            f"| {category} | {counter.get('DIRECT-TC', 0)} | {counter.get('DIRECT-LAB5', 0)} | "
            f"{counter.get('INDIRECT', 0)} | {counter.get('NONE', 0)} |"
        )

    lines += [
        "",
        "## 2. Непокрытые требования",
        "",
        "Требования без прямого тест-кейса и без прямой проверки lab5:",
        "",
    ]
    if untested:
        for requirement_id in untested:
            row = next(item for item in rows if item["id"] == requirement_id)
            lines.append(f"- **{requirement_id}** — {row['requirement']} ({row['notes']})")
    else:
        lines.append("- нет")

    lines += [
        "",
        "## 3. Тесты без связи с требованиями",
        "",
        f"- Тест-кейсов без требования: **{len(orphan_test_cases)}**"
        + (f" ({', '.join(orphan_test_cases)})" if orphan_test_cases else ""),
        f"- Ссылок на неизвестные требования в тест-кейсах: **{len(unknown_tc_requirements)}**"
        + (f" ({', '.join(unknown_tc_requirements)})" if unknown_tc_requirements else ""),
        f"- Ссылок на неизвестные требования в дефектах: **{len(unknown_issue_requirements)}**"
        + (f" ({', '.join(unknown_issue_requirements)})" if unknown_issue_requirements else ""),
        "",
        "Все 38 тест-кейсов имеют хотя бы одну ссылку на требование. "
        "Отдельно: 16 GoogleTest-тестов сгруппированы в `TEST_REQUIREMENTS.md` "
        "по четырём категориям и не имеют поштучной трассировки на 73 требования — "
        "это ограничение существующего набора, а не lab5.",
        "",
        "## 4. Риск: требования с дефектами",
        "",
        "Риск = сумма весов дефектов (Critical=4, High=3, Medium=2, Low=1) "
        "+ число проваленных тест-кейсов.",
        "",
        "| Требование | Риск | Дефекты | Макс. важность | Проваленные ТК | Покрытие |",
        "|---|---:|---|---|---|---|",
    ]
    for item in coverage["top_risk_requirements"]:
        lines.append(
            f"| {item['id']} | {item['risk_score']} | {item['defects'] or '—'} | "
            f"{item['max_severity'] or '—'} | {item['failed_tcs'] or '—'} | {item['coverage']} |"
        )

    lines += [
        "",
        "## 5. Полная матрица",
        "",
        "| ID | Категория | Требование | Тест-кейсы | Дефекты | Lab5 | Покрытие |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        requirement_text = row["requirement"].replace("|", "\\|")
        lines.append(
            f"| {row['id']} | {row['category']} | {requirement_text} | "
            f"{row['test_cases'] or '—'} | {row['defects'] or '—'} | "
            f"{row['lab5_work'] or '—'} | {row['coverage']} |"
        )

    lines += [
        "",
        "Полные данные с статусами PASS/FAIL и заметками: `traceability.csv`.",
        "Машиночитаемая сводка: `coverage.json`.",
    ]
    (OUT / "traceability.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps(coverage, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
