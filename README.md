# Automated Data Freshness, Null-Spike, and Distribution Anomaly Checks (Kiểm tra tự động độ mới dữ liệu, tăng đột biến Null và bất thường phân phối)

> **Category / Danh mục:** Data Analytics & Spreadsheets | **Repository:** `vbc-official/dat-data-quality-anomaly-checks` | **License:** MIT

- **EN:** Implements automated data observability checks for pipeline freshness, volume drops, null-rate spikes, schema drift, and distribution shifts with severity-based alerting.
- **VI:** **Kiểm tra tự động độ mới dữ liệu, tăng đột biến Null và bất thường phân phối** - Triển khai giám sát chất lượng dữ liệu tự động về độ trễ pipeline, sụt giảm khối lượng, tăng tỷ lệ null, trôi schema và dịch chuyển phân phối kèm cảnh báo theo mức độ.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Automated Data Freshness, Null-Spike, and Distribution Anomaly Checks** (**Kiểm tra tự động độ mới dữ liệu, tăng đột biến Null và bất thường phân phối**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Setting up automated monitoring on production analytics tables before executive dashboards refresh.
- Preventing silent data incidents such as truncated loads, timezone shifts, or sudden null spikes.
- Establishing SLA thresholds and triage runbooks for data engineering and analytics teams.

**Sample Prompts (EN / VI):**
- *"Use `dat-data-quality-anomaly-checks` to execute Automated Data Freshness, Null-Spike, and Distribution Anomaly Checks for my current project."*
- *"Áp dụng skill `dat-data-quality-anomaly-checks` (Kiểm tra tự động độ mới dữ liệu, tăng đột biến Null và bất thường phân phối) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Automated Data Freshness, Null-Spike, and Distribution Anomaly Checks."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Monitor the four pillars of data reliability: Freshness, Volume, Schema, and Distribution/Nulls.
- Use rolling historical baselines (e.g., same-day-of-week median + MAD) rather than brittle static thresholds for volatile volume.
- Route alerts by severity: block downstream BI/ML on critical P0 failures; log warnings for non-blocking P2 drifts.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Target Tables** | Critical tables/views, timestamp columns, and expected update schedule. |
| **Key Columns** | Non-nullable IDs, categorical status fields, and key numeric metrics. |
| **Historical Baseline** | Number of trailing days/weeks (e.g., 28 days) to establish normal ranges. |
| **Alerting Channels** | Slack/email/PagerDuty routing and severity definitions. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Target Tables": "<Critical tables/views, timestamp columns, and ex>",
  "Key Columns": "<Non-nullable IDs, categorical status fields, and>",
  "Historical Baseline": "<Number of trailing days/weeks (e.g., 28 days) to>",
  "Alerting Channels": "<Slack/email/PagerDuty routing and severity defin>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Configure Freshness and Volume Checks
  - Assert max(loaded_at) is within the SLA window (e.g., < 2 hours for hourly, < 26 hours for daily).
  - Compare today's row count against the trailing 4-week same-weekday median; flag drops > 30% or spikes > 100%.

### Step 2: Monitor Null Rates and Key Uniqueness
  - Track null_rate per critical column and alert if it exceeds baseline + 3*std or a hard cap (e.g., > 1% on customer_id).
  - Verify primary key uniqueness on every incremental batch.

### Step 3: Detect Distribution and Categorical Drift
  - Track daily mean/median/p95 of core numeric columns (order_value, session_duration) using z-score or PSI.
  - Alert on newly appearing unexpected categorical values or sudden disappearance of major categories.

### Step 4: Implement Circuit Breakers
  - Add pre-publish validation gates that halt downstream dashboard cache refreshes if P0 checks fail.
  - Emit structured check results (table, check_name, observed, expected, status) to an audit log table.

### Step 5: Define Triage Runbook
  - Document exact first-response queries for each alert type (upstream ingestion vs transformation vs source schema change).
  - Review false-positive rates monthly and tune thresholds.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Robust Anomaly Z-Score = (observed - rolling_median) / (1.4826 * MAD); flag if |z| > 3.5.
- Freshness Lag = CURRENT_TIMESTAMP - MAX(event_timestamp) <= SLA_threshold.
- Null Spike Rule: alert if current_null_pct > max(0.01, baseline_null_pct * 2.5).

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Comparing Monday's volume against Sunday's volume without weekday-aware seasonality, causing weekly false alarms.
- [!] Alerting on every minor metric fluctuation until the team ignores all Slack alerts (alert fatigue).
- [!] Checking row count > 0 only, which misses partial loads where 80% of rows were dropped.

### Verification Checklist
- [ ] SQL/Python check suite covering Freshness, Volume, Nulls, Uniqueness, and Distribution.
- [ ] Severity classification matrix (P0 blocker vs P1 warning) with alert routing.
- [ ] Audit table schema for logging historical check runs and pass/fail trends.
- [ ] Concise incident triage runbook for common failure modes.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/dat-data-quality-anomaly-checks.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\dat-data-quality-anomaly-checks` (Windows) or `~/.gemini/config/plugins/dat-data-quality-anomaly-checks` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/dat-data-quality-anomaly-checks/` into `.agents/skills/dat-data-quality-anomaly-checks` or `.claude/skills/dat-data-quality-anomaly-checks`.

### Repository Layout / Cấu trúc tệp
```text
dat-data-quality-anomaly-checks/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/dat-data-quality-anomaly-checks/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
