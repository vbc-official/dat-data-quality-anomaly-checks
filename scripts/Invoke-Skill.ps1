<#
.SYNOPSIS
PowerShell runner for standalone skill repository dat-data-quality-anomaly-checks.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal', 'Playbook')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/dat-data-quality-anomaly-checks'
)

$ErrorActionPreference = 'Stop'
$SkillId = '210'
$SkillSlug = 'dat-data-quality-anomaly-checks'
$RepoUrl = 'https://github.com/vbc-official/dat-data-quality-anomaly-checks.git'

$RequiredInputs = @(
    @{ Field = 'Target Tables'; Detail = 'Critical tables/views, timestamp columns, and expected update schedule.' },
    @{ Field = 'Key Columns'; Detail = 'Non-nullable IDs, categorical status fields, and key numeric metrics.' },
    @{ Field = 'Historical Baseline'; Detail = 'Number of trailing days/weeks (e.g., 28 days) to establish normal ranges.' },
    @{ Field = 'Alerting Channels'; Detail = 'Slack/email/PagerDuty routing and severity definitions.' }
)
$Checklist = @(
    'SQL/Python check suite covering Freshness, Volume, Nulls, Uniqueness, and Distribution.',
    'Severity classification matrix (P0 blocker vs P1 warning) with alert routing.',
    'Audit table schema for logging historical check runs and pass/fail trends.',
    'Concise incident triage runbook for common failure modes.'
)

$WorkflowSteps = @(
    @{ Step = 'Configure Freshness and Volume Checks'; Actions = @('Assert max(loaded_at) is within the SLA window (e.g., < 2 hours for hourly, < 26 hours for daily).', 'Compare today''s row count against the trailing 4-week same-weekday median; flag drops > 30% or spikes > 100%.') },
    @{ Step = 'Monitor Null Rates and Key Uniqueness'; Actions = @('Track null_rate per critical column and alert if it exceeds baseline + 3*std or a hard cap (e.g., > 1% on customer_id).', 'Verify primary key uniqueness on every incremental batch.') },
    @{ Step = 'Detect Distribution and Categorical Drift'; Actions = @('Track daily mean/median/p95 of core numeric columns (order_value, session_duration) using z-score or PSI.', 'Alert on newly appearing unexpected categorical values or sudden disappearance of major categories.') },
    @{ Step = 'Implement Circuit Breakers'; Actions = @('Add pre-publish validation gates that halt downstream dashboard cache refreshes if P0 checks fail.', 'Emit structured check results (table, check_name, observed, expected, status) to an audit log table.') },
    @{ Step = 'Define Triage Runbook'; Actions = @('Document exact first-response queries for each alert type (upstream ingestion vs transformation vs source schema change).', 'Review false-positive rates monthly and tune thresholds.') }
)
$Rules = @(
    'Robust Anomaly Z-Score = (observed - rolling_median) / (1.4826 * MAD); flag if |z| > 3.5.',
    'Freshness Lag = CURRENT_TIMESTAMP - MAX(event_timestamp) <= SLA_threshold.',
    'Null Spike Rule: alert if current_null_pct > max(0.01, baseline_null_pct * 2.5).'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Automated Data Freshness, Null-Spike, and Distribution Anomaly Checks'
            Category = 'Data Analytics & Spreadsheets'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Playbook' {
        Write-Output "Playbook for $SkillSlug ($SkillId)"
        for ($i = 0; $i -lt $WorkflowSteps.Count; $i++) {
            Write-Output ("{0}. {1}" -f ($i + 1), $WorkflowSteps[$i].Step)
            foreach ($act in $WorkflowSteps[$i].Actions) { Write-Output "   - $act" }
        }
        Write-Output "Rules:"
        foreach ($r in $Rules) { Write-Output "  * $r" }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
