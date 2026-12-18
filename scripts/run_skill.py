#!/usr/bin/env python3
"""Python runner and input validator for dat-data-quality-anomaly-checks."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "210",
  "slug": "dat-data-quality-anomaly-checks",
  "title": "Automated Data Freshness, Null-Spike, and Distribution Anomaly Checks",
  "description": "Implements automated data observability checks for pipeline freshness, volume drops, null-rate spikes, schema drift, and distribution shifts with severity-based alerting.",
  "category": "Data Analytics & Spreadsheets",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Target Tables",
      "detail": "Critical tables/views, timestamp columns, and expected update schedule."
    },
    {
      "field": "Key Columns",
      "detail": "Non-nullable IDs, categorical status fields, and key numeric metrics."
    },
    {
      "field": "Historical Baseline",
      "detail": "Number of trailing days/weeks (e.g., 28 days) to establish normal ranges."
    },
    {
      "field": "Alerting Channels",
      "detail": "Slack/email/PagerDuty routing and severity definitions."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Configure Freshness and Volume Checks",
      "actions": [
        "Assert max(loaded_at) is within the SLA window (e.g., < 2 hours for hourly, < 26 hours for daily).",
        "Compare today's row count against the trailing 4-week same-weekday median; flag drops > 30% or spikes > 100%."
      ]
    },
    {
      "stepTitle": "Monitor Null Rates and Key Uniqueness",
      "actions": [
        "Track null_rate per critical column and alert if it exceeds baseline + 3*std or a hard cap (e.g., > 1% on customer_id).",
        "Verify primary key uniqueness on every incremental batch."
      ]
    },
    {
      "stepTitle": "Detect Distribution and Categorical Drift",
      "actions": [
        "Track daily mean/median/p95 of core numeric columns (order_value, session_duration) using z-score or PSI.",
        "Alert on newly appearing unexpected categorical values or sudden disappearance of major categories."
      ]
    },
    {
      "stepTitle": "Implement Circuit Breakers",
      "actions": [
        "Add pre-publish validation gates that halt downstream dashboard cache refreshes if P0 checks fail.",
        "Emit structured check results (table, check_name, observed, expected, status) to an audit log table."
      ]
    },
    {
      "stepTitle": "Define Triage Runbook",
      "actions": [
        "Document exact first-response queries for each alert type (upstream ingestion vs transformation vs source schema change).",
        "Review false-positive rates monthly and tune thresholds."
      ]
    }
  ],
  "rules": [
    "Robust Anomaly Z-Score = (observed - rolling_median) / (1.4826 * MAD); flag if |z| > 3.5.",
    "Freshness Lag = CURRENT_TIMESTAMP - MAX(event_timestamp) <= SLA_threshold.",
    "Null Spike Rule: alert if current_null_pct > max(0.01, baseline_null_pct * 2.5)."
  ],
  "pitfalls": [
    "Comparing Monday's volume against Sunday's volume without weekday-aware seasonality, causing weekly false alarms.",
    "Alerting on every minor metric fluctuation until the team ignores all Slack alerts (alert fatigue).",
    "Checking row count > 0 only, which misses partial loads where 80% of rows were dropped."
  ],
  "checklist": [
    "SQL/Python check suite covering Freshness, Volume, Nulls, Uniqueness, and Distribution.",
    "Severity classification matrix (P0 blocker vs P1 warning) with alert routing.",
    "Audit table schema for logging historical check runs and pass/fail trends.",
    "Concise incident triage runbook for common failure modes."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
