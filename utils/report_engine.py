"""
report_engine.py
Core evaluation report generation engine.
Processes BVLOS trial assessment data into structured regulatory reports.
"""

import json
from datetime import datetime
from typing import Dict, List


def load_assessment(path: str = "data/trial_assessment.json") -> Dict:
    with open(path, "r") as f:
        return json.load(f)


def get_status_colour(status: str) -> str:
    return {
        "PASS":             "#27ae60",
        "WARNING":          "#e67e22",
        "FAIL":             "#e74c3c",
        "CONDITIONAL PASS": "#2980b9",
        "HIGH":             "#e74c3c",
        "MEDIUM":           "#e67e22",
        "LOW":              "#27ae60",
    }.get(status.upper(), "#95a5a6")


def get_status_bg(status: str) -> str:
    return {
        "PASS":             "#eafaf1",
        "WARNING":          "#fdf2e9",
        "FAIL":             "#fdedec",
        "CONDITIONAL PASS": "#eaf4fb",
        "HIGH":             "#fdedec",
        "MEDIUM":           "#fdf2e9",
        "LOW":              "#eafaf1",
    }.get(status.upper(), "#f8f9fa")


def compute_overall_score(kpis: List[Dict]) -> Dict:
    total = len(kpis)
    passed  = sum(1 for k in kpis if k["status"] == "PASS")
    warning = sum(1 for k in kpis if k["status"] == "WARNING")
    failed  = sum(1 for k in kpis if k["status"] == "FAIL")

    avg_green = sum(k.get("time_in_green_pct", 0) for k in kpis) / total
    total_anomalies = sum(k.get("anomalies", 0) for k in kpis)

    if failed > 0:
        overall = "FAIL"
    elif warning > 1:
        overall = "CONDITIONAL PASS"
    elif warning == 1:
        overall = "CONDITIONAL PASS"
    else:
        overall = "PASS"

    return {
        "total_kpis":       total,
        "passed":           passed,
        "warnings":         warning,
        "failed":           failed,
        "avg_green_pct":    round(avg_green, 1),
        "total_anomalies":  total_anomalies,
        "overall":          overall
    }


def generate_executive_summary(data: Dict) -> str:
    trial = data["trial"]
    score = compute_overall_score(data["kpis"])
    trl   = data["trl"]
    recs  = data["recommendations"]
    high_recs = [r for r in recs if r["priority"] == "HIGH"]

    summary = f"""Trial {trial['trial_id']} — {trial['trial_name']} — was conducted on {trial['date']} over the {trial['location']} under the {trial['operational_pathway'] if 'operational_pathway' in trial else 'Atypical Air Environment'} pathway, authorised under reference {trial['authorisation_ref']}.

The independent evaluation assessed the {trial['platform']} platform operated by {trial['operator']} against seven Key Performance Indicators derived from UK SORA and EASA SORA 2.5 Operational Safety Objectives across a {trial['flight_duration_mins']}-minute, {trial['distance_km']}km BVLOS sortie.

OVERALL RESULT: {score['overall']}. {score['passed']} of {score['total_kpis']} KPIs passed. {score['warnings']} KPI(s) recorded warning-level performance. {score['total_anomalies']} anomalous events were detected and documented. Average time in the green performance zone across all KPIs was {score['avg_green_pct']}%.

The platform demonstrated controlled BVLOS flight at Technology Readiness Level {trl['current_trl']}. {len(high_recs)} high-priority recommendation(s) require remediation before the next sortie can be authorised. The primary blocker for TRL 7 progression is {trl['trl_7_blocker']}

Trial findings contribute to the EARHEART BVLOS White Paper evidence base for the rail infrastructure inspection use case and the UK CAA BVLOS Roadmap (CAP 3182) target of routine BVLOS operations by 2027."""

    return summary


def format_oso_compliance(regulatory: Dict) -> Dict:
    uk = regulatory["uk_sora"]["oso_compliance"]
    return {
        "total":         uk["total_osos"],
        "compliant":     uk["compliant"],
        "partial":       uk["partial"],
        "non_compliant": uk["non_compliant"],
        "partial_details": uk["partial_details"]
    }
