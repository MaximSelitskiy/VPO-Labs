"""Render a standalone HTML report from a Newman JSON export.

Usage:
    python lab4/postman/report_html.py [lab4/reports/api-report.json] [lab4/reports/api-report.html]
"""
import html
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SOURCE = HERE.parent / "reports" / "api-report.json"
DEFAULT_TARGET = HERE.parent / "reports" / "api-report.html"

STYLE = """
body { font-family: -apple-system, "Segoe UI", Roboto, sans-serif; margin: 0; background: #f5f6f8; color: #1f2430; }
main { max-width: 1100px; margin: 0 auto; padding: 32px 20px 64px; }
h1 { margin: 0 0 4px; font-size: 28px; }
.sub { color: #5b6472; margin: 0 0 24px; }
.cards { display: flex; flex-wrap: wrap; gap: 14px; margin-bottom: 28px; }
.card { background: #fff; border: 1px solid #e1e5ea; border-radius: 10px; padding: 14px 18px; min-width: 150px; }
.card .num { font-size: 26px; font-weight: 700; }
.card .lbl { color: #5b6472; font-size: 13px; margin-top: 2px; }
.card.bad .num { color: #c0392b; }
.card.good .num { color: #1e8449; }
.folder { background: #fff; border: 1px solid #e1e5ea; border-radius: 10px; margin-bottom: 20px; overflow: hidden; }
.folder > h2 { font-size: 16px; margin: 0; padding: 14px 18px; background: #eef1f5; border-bottom: 1px solid #e1e5ea; }
table { width: 100%; border-collapse: collapse; font-size: 14px; }
th, td { padding: 10px 14px; text-align: left; border-bottom: 1px solid #eef1f5; vertical-align: top; }
th { color: #5b6472; font-weight: 600; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; }
tr:last-child td { border-bottom: none; }
.status { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 12px; font-weight: 600; }
.status.ok { background: #e7f6ec; color: #1e8449; }
.status.err { background: #fdecea; color: #c0392b; }
.assert { margin: 2px 0; }
.assert.fail { color: #c0392b; }
.assert.ok { color: #1e8449; }
.err-detail { color: #7b241c; font-size: 13px; margin-top: 4px; }
.note { background: #fff8e1; border: 1px solid #f0d98c; border-radius: 10px; padding: 14px 18px; margin-bottom: 24px; font-size: 14px; }
code { background: #eef1f5; padding: 1px 5px; border-radius: 4px; font-size: 13px; }
footer { color: #7a8494; font-size: 12px; text-align: center; margin-top: 24px; }
"""


def esc(value):
    return html.escape(str(value))


def badge(ok):
    if ok:
        return '<span class="status ok">PASS</span>'
    return '<span class="status err">FAIL</span>'


def build(source: Path, target: Path) -> None:
    data = json.loads(source.read_text(encoding="utf-8"))
    run = data["run"]
    stats = run["stats"]
    executions = run["executions"]

    folders = []
    for execution in executions:
        name = execution["item"]["name"]
        response = execution.get("response") or {}
        assertion_rows = execution.get("assertions") or []
        passed = all(not a.get("error") for a in assertion_rows)
        folders.append((name, execution, response, assertion_rows, passed))

    total_assertions = stats["assertions"]["total"]
    failed_assertions = stats["assertions"]["failed"]
    passed_assertions = total_assertions - failed_assertions
    failed_requests = sum(1 for row in folders if not row[4])
    generated = datetime.now().strftime("%Y-%m-%d %H:%M")

    parts = [
        "<!DOCTYPE html>",
        '<html lang="ru"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>Lab4 — API/Postman отчёт</title>",
        f"<style>{STYLE}</style></head><body><main>",
        "<h1>Lab4 — HTTP/Postman тестирование</h1>",
        '<p class="sub">OptimusPrime · IGI/LR5 · вариант A (HTML-эндпоинты, session + CSRF)</p>',
        '<div class="note">Полноценного token/JSON API у проекта нет. Коллекция проверяет '
        "существующие HTML/redirect-эндпоинты; авторизация — cookie <code>sessionid</code>, "
        "полученный из <code>Set-Cookie</code> при <code>POST /login/</code>, CSRF — cookie "
        "<code>csrftoken</code>. Запуск с <code>--ignore-redirects</code>. "
        "6 ожидаемых падений — зафиксированные дефекты приложения, а не ошибки коллекции.</div>",
        '<div class="cards">',
        f'<div class="card"><div class="num">{stats["requests"]["total"]}</div><div class="lbl">запросов</div></div>',
        f'<div class="card good"><div class="num">{passed_assertions}</div><div class="lbl">assertions пройдено</div></div>',
        f'<div class="card bad"><div class="num">{failed_assertions}</div><div class="lbl">assertions провалено</div></div>',
        f'<div class="card"><div class="num">{failed_requests}</div><div class="lbl">запросов с падением</div></div>',
        "</div>",
    ]

    def walk(items, folder_name=None, out=None):
        out = out if out is not None else []
        for item in items:
            if "item" in item:
                walk(item["item"], item.get("name", folder_name), out)
            else:
                out.append((item.get("name"), folder_name))
        return out

    ordered_items = walk(data["collection"]["item"])
    grouped = {}
    order = []
    for index, (name, execution, response, assertion_rows, passed) in enumerate(folders):
        folder = (
            ordered_items[index][1]
            if index < len(ordered_items) and ordered_items[index][0] == name
            else "Запросы"
        )
        if folder not in grouped:
            grouped[folder] = []
            order.append(folder)
        grouped[folder].append((name, execution, response, assertion_rows, passed))

    for folder in order:
        parts.append('<section class="folder">')
        parts.append(f"<h2>{esc(folder)}</h2>")
        parts.append("<table><thead><tr><th>Запрос</th><th>Код</th><th>Assertions</th></tr></thead><tbody>")
        for name, execution, response, assertion_rows, passed in grouped[folder]:
            code = response.get("code", "—")
            status = response.get("status", "")
            code_class = "ok" if 200 <= int(code) < 400 else "err" if isinstance(code, int) else ""
            assertion_html = []
            for assertion in assertion_rows:
                ok = not assertion.get("error")
                mark = "ok" if ok else "fail"
                icon = "✓" if ok else "✗"
                assertion_html.append(
                    f'<div class="assert {mark}">{icon} {esc(assertion["assertion"])}</div>'
                )
                if assertion.get("error"):
                    assertion_html.append(
                        f'<div class="err-detail">{esc(assertion["error"].get("message", ""))}</div>'
                    )
            parts.append(
                "<tr>"
                f"<td>{esc(name)}</td>"
                f'<td><span class="status {code_class}">{esc(code)} {esc(status)}</span></td>'
                f"<td>{''.join(assertion_html)}</td>"
                "</tr>"
            )
        parts.append("</tbody></table></section>")

    parts.append(f"<footer>Сгенерировано {esc(generated)}</footer>")
    parts.append("</main></body></html>")
    target.write_text("\n".join(parts), encoding="utf-8")
    print(f"written {target}")


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SOURCE
    target = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_TARGET
    build(source, target)
