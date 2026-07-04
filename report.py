"""
report.py
---------
Turns a list of RuleResult objects into:
  - a compliance score
  - a plain-text console report
  - a JSON report
  - a Markdown report
  - an HTML report
"""

import json
from datetime import datetime, timezone
from typing import Any

from rules import RuleResult

SEVERITY_WEIGHT = {"High": 3, "Medium": 2, "Low": 1}


def compute_score(results: list[RuleResult]) -> dict:
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    failed = total - passed

    simple_score = round((passed / total) * 100, 1) if total else 0.0

    max_weight = sum(SEVERITY_WEIGHT[r.rule.severity] for r in results)
    earned_weight = sum(
        SEVERITY_WEIGHT[r.rule.severity] for r in results if r.passed
    )
    weighted_score = (
        round((earned_weight / max_weight) * 100, 1) if max_weight else 0.0
    )

    failed_by_severity = {"High": 0, "Medium": 0, "Low": 0}
    for r in results:
        if not r.passed:
            failed_by_severity[r.rule.severity] += 1

    return {
        "total_checks": total,
        "passed": passed,
        "failed": failed,
        "simple_score_pct": simple_score,
        "severity_weighted_score_pct": weighted_score,
        "failed_by_severity": failed_by_severity,
    }


def _grade(score_pct: float) -> str:
    if score_pct >= 90:
        return "A"
    if score_pct >= 80:
        return "B"
    if score_pct >= 70:
        return "C"
    if score_pct >= 60:
        return "D"
    return "F"


# ---------------------------------------------------------------------------
# Console report
# ---------------------------------------------------------------------------

def render_console(results: list[RuleResult], score: dict, system_name: str) -> str:
    lines = []
    lines.append("=" * 70)
    lines.append(f"COMPLIANCE REPORT — {system_name}")
    lines.append(f"Generated: {datetime.now(timezone.utc).isoformat(timespec='seconds')}")
    lines.append("=" * 70)
    lines.append("")

    by_category: dict[str, list[RuleResult]] = {}
    for r in results:
        by_category.setdefault(r.rule.category, []).append(r)

    for category, items in by_category.items():
        lines.append(f"-- {category} " + "-" * max(1, 50 - len(category)))
        for r in items:
            status = "PASS" if r.passed else "FAIL"
            lines.append(
                f"  [{status}] {r.rule.id}  {r.rule.name} "
                f"(severity: {r.rule.severity})"
            )
            lines.append(f"         expected: {r.rule.expected_description}")
            lines.append(f"         actual:   {r.actual_display}")
            if not r.passed:
                lines.append(f"         fix:      {r.rule.remediation}")
        lines.append("")

    lines.append("-" * 70)
    lines.append(
        f"Checks passed: {score['passed']}/{score['total_checks']}  "
        f"| Simple score: {score['simple_score_pct']}%  "
        f"| Severity-weighted score: {score['severity_weighted_score_pct']}% "
        f"(grade {_grade(score['severity_weighted_score_pct'])})"
    )
    fbs = score["failed_by_severity"]
    lines.append(
        f"Failed checks by severity — High: {fbs['High']}, "
        f"Medium: {fbs['Medium']}, Low: {fbs['Low']}"
    )
    lines.append("-" * 70)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# JSON report
# ---------------------------------------------------------------------------

def render_json(results: list[RuleResult], score: dict, system_name: str) -> str:
    payload = {
        "system_name": system_name,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "score": score,
        "checks": [
            {
                "id": r.rule.id,
                "name": r.rule.name,
                "category": r.rule.category,
                "severity": r.rule.severity,
                "status": "pass" if r.passed else "fail",
                "expected": r.rule.expected_description,
                "actual": r.actual_display,
                "remediation": None if r.passed else r.rule.remediation,
            }
            for r in results
        ],
    }
    return json.dumps(payload, indent=2)


# ---------------------------------------------------------------------------
# Markdown report
# ---------------------------------------------------------------------------

def render_markdown(results: list[RuleResult], score: dict, system_name: str) -> str:
    lines = [f"# Compliance Report — {system_name}", ""]
    lines.append(
        f"_Generated: {datetime.now(timezone.utc).isoformat(timespec='seconds')}_"
    )
    lines.append("")
    lines.append(
        f"**Score:** {score['simple_score_pct']}% simple / "
        f"{score['severity_weighted_score_pct']}% severity-weighted "
        f"(grade **{_grade(score['severity_weighted_score_pct'])}**) "
        f"— {score['passed']}/{score['total_checks']} checks passed"
    )
    lines.append("")
    lines.append("| ID | Check | Category | Severity | Status | Actual | Expected |")
    lines.append("|----|-------|----------|----------|--------|--------|----------|")
    for r in results:
        status = "✅ Pass" if r.passed else "❌ Fail"
        lines.append(
            f"| {r.rule.id} | {r.rule.name} | {r.rule.category} | "
            f"{r.rule.severity} | {status} | {r.actual_display} | "
            f"{r.rule.expected_description} |"
        )

    failed = [r for r in results if not r.passed]
    if failed:
        lines.append("")
        lines.append("## Remediation Recommendations")
        lines.append("")
        for r in failed:
            lines.append(f"- **{r.rule.id} ({r.rule.severity}) — {r.rule.name}:** {r.rule.remediation}")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# HTML report
# ---------------------------------------------------------------------------

def render_html(results: list[RuleResult], score: dict, system_name: str) -> str:
    grade = _grade(score["severity_weighted_score_pct"])
    grade_color = {
        "A": "#1a7f37", "B": "#3fa34d", "C": "#c9a227",
        "D": "#d9822b", "F": "#c92a2a",
    }[grade]

    rows = []
    for r in results:
        status_class = "pass" if r.passed else "fail"
        status_label = "PASS" if r.passed else "FAIL"
        remediation = "" if r.passed else f'<div class="remediation">Fix: {r.rule.remediation}</div>'
        rows.append(f"""
        <tr class="{status_class}">
          <td>{r.rule.id}</td>
          <td>{r.rule.name}<div class="cat">{r.rule.category}</div>{remediation}</td>
          <td>{r.rule.severity}</td>
          <td class="status-cell">{status_label}</td>
          <td>{r.actual_display}</td>
          <td>{r.rule.expected_description}</td>
        </tr>""")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Compliance Report — {system_name}</title>
<style>
  body {{ font-family: -apple-system, Segoe UI, Roboto, Arial, sans-serif;
          background: #f6f7f9; color: #1c1c1e; margin: 0; padding: 32px; }}
  .card {{ max-width: 900px; margin: 0 auto; background: #fff; border-radius: 12px;
           box-shadow: 0 1px 4px rgba(0,0,0,0.08); padding: 32px; }}
  h1 {{ margin-top: 0; font-size: 22px; }}
  .meta {{ color: #6b7280; font-size: 13px; margin-bottom: 24px; }}
  .score-row {{ display: flex; gap: 24px; margin-bottom: 28px; flex-wrap: wrap; }}
  .score-box {{ flex: 1; min-width: 160px; background: #f9fafb; border-radius: 10px;
                padding: 16px; text-align: center; }}
  .score-box .value {{ font-size: 28px; font-weight: 700; }}
  .score-box .label {{ font-size: 12px; color: #6b7280; margin-top: 4px; }}
  .grade {{ color: {grade_color}; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th {{ text-align: left; background: #f3f4f6; padding: 10px 8px; }}
  td {{ padding: 10px 8px; border-bottom: 1px solid #eee; vertical-align: top; }}
  tr.fail {{ background: #fff5f5; }}
  tr.pass td.status-cell {{ color: #1a7f37; font-weight: 600; }}
  tr.fail td.status-cell {{ color: #c92a2a; font-weight: 600; }}
  .cat {{ color: #6b7280; font-size: 11px; margin-top: 2px; }}
  .remediation {{ color: #a34b00; font-size: 12px; margin-top: 6px; }}
</style>
</head>
<body>
  <div class="card">
    <h1>Compliance Report — {system_name}</h1>
    <div class="meta">Generated {datetime.now(timezone.utc).isoformat(timespec='seconds')}</div>

    <div class="score-row">
      <div class="score-box"><div class="value">{score['simple_score_pct']}%</div><div class="label">Simple score</div></div>
      <div class="score-box"><div class="value">{score['severity_weighted_score_pct']}%</div><div class="label">Severity-weighted score</div></div>
      <div class="score-box"><div class="value grade">{grade}</div><div class="label">Grade</div></div>
      <div class="score-box"><div class="value">{score['passed']}/{score['total_checks']}</div><div class="label">Checks passed</div></div>
    </div>

    <table>
      <thead>
        <tr><th>ID</th><th>Check</th><th>Severity</th><th>Status</th><th>Actual</th><th>Expected</th></tr>
      </thead>
      <tbody>
        {''.join(rows)}
      </tbody>
    </table>
  </div>
</body>
</html>"""
    return html
