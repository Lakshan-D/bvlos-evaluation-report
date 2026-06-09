"""
generate_trial_data.py
Generates realistic BVLOS trial assessment data for demonstration.
Simulates a complete EARHEART-style trial evaluation dataset.
Run once: python generate_trial_data.py
"""

import json
import random
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)
np.random.seed(42)

# ── Trial Metadata ────────────────────────────────────────────────────────────
TRIAL = {
    "trial_id": "EARHEART-UK-T003",
    "trial_name": "Network Rail BVLOS Infrastructure Inspection Trial",
    "location": "West Midlands Rail Corridor, UK",
    "coordinates": {"lat": 52.489, "lon": -1.898},
    "date": "2026-06-10",
    "operator": "Purple Transform Ltd",
    "platform": "Hybrid VTOL Fixed Wing",
    "platform_id": "PT-HV-007",
    "evaluator": "Birmingham City University — EARHEART Independent Evaluation",
    "evaluator_lead": "Dr Saeed Talebi",
    "framework": ["UK SORA (April 2025)", "EASA SORA 2.5"],
    "sail_level": "SAIL III",
    "conops_ref": "CONOPS-EARHEART-UK-003-v2.1",
    "authorisation_ref": "CAA-BVLOS-2026-0847",
    "flight_duration_mins": 34,
    "distance_km": 28.4,
    "max_altitude_m": 115,
    "operational_area": "Atypical Air Environment — Rail Corridor",
    "end_user": "Network Rail",
    "consortium_project": "EU EARHEART (CELTIC-Next)"
}

# ── KPI Results ───────────────────────────────────────────────────────────────
KPIS = [
    {
        "kpi_id": "KPI-01",
        "name": "GPS Positioning Accuracy (HDOP)",
        "oso_reference": "EASA SORA OSO #01 — Ensure the UAS operator is competent and/or proven",
        "cap_reference": "UK SORA GRC Assessment",
        "threshold_green": "HDOP < 2.0",
        "threshold_amber": "HDOP < 3.0",
        "threshold_red": "HDOP >= 3.0",
        "observed_mean": 1.42,
        "observed_max": 2.31,
        "observed_min": 0.98,
        "time_in_green_pct": 87.3,
        "time_in_amber_pct": 12.7,
        "time_in_red_pct": 0.0,
        "status": "PASS",
        "anomalies": 0,
        "evaluator_comment": "GPS positioning accuracy was maintained within acceptable limits for the majority of the flight. Brief amber zone exceedance at waypoint 3 consistent with signal multipath near rail infrastructure. No safety-critical events recorded. Meets UK SORA ground risk mitigation requirements."
    },
    {
        "kpi_id": "KPI-02",
        "name": "GPS Satellite Coverage",
        "oso_reference": "EASA SORA OSO #01",
        "cap_reference": "UK CAA CAP 722 Section 4",
        "threshold_green": ">= 8 satellites",
        "threshold_amber": ">= 6 satellites",
        "threshold_red": "< 6 satellites",
        "observed_mean": 11.2,
        "observed_max": 16.0,
        "observed_min": 5.0,
        "time_in_green_pct": 94.1,
        "time_in_amber_pct": 5.9,
        "time_in_red_pct": 0.0,
        "status": "PASS",
        "anomalies": 1,
        "evaluator_comment": "Satellite coverage was consistently strong throughout the trial. One brief degradation event to 5 satellites lasting 47 seconds recorded at timestamp 00:18:23, coinciding with the rail overbridge at waypoint 4. Platform responded correctly by maintaining position hold. No loss of navigation integrity observed."
    },
    {
        "kpi_id": "KPI-03",
        "name": "C2 Link Signal Integrity",
        "oso_reference": "EASA SORA OSO #10 — Safe recovery from technical issue",
        "cap_reference": "CAP 3008 Section 6.2 — C2 Link Requirements",
        "threshold_green": "> -75 dBm",
        "threshold_amber": "> -85 dBm",
        "threshold_red": "<= -85 dBm",
        "observed_mean": -68.4,
        "observed_max": -54.2,
        "observed_min": -91.3,
        "time_in_green_pct": 78.6,
        "time_in_amber_pct": 18.2,
        "time_in_red_pct": 3.2,
        "status": "WARNING",
        "anomalies": 2,
        "evaluator_comment": "C2 link performance recorded two exceedances below the -85 dBm safety threshold. Event 1 at 00:22:41 (duration 38 seconds, minimum -91.3 dBm) and Event 2 at 00:28:15 (duration 19 seconds, minimum -88.7 dBm). Platform initiated predictive RTH protocol correctly during Event 1 before signal fully degraded. The dual-link failover to satellite communications performed within the 2-second specification. However, frequency of amber-zone operation (18.2%) warrants review of cellular coverage planning along the route. This finding requires remediation before next sortie authorisation."
    },
    {
        "kpi_id": "KPI-04",
        "name": "Battery Reserve Margin",
        "oso_reference": "EASA UAS.SPEC.050 — Emergency procedures",
        "cap_reference": "UK SORA OSO #14",
        "threshold_green": ">= 30%",
        "threshold_amber": ">= 20%",
        "threshold_red": "< 20%",
        "observed_mean": 54.2,
        "observed_max": 94.1,
        "observed_min": 28.3,
        "time_in_green_pct": 100.0,
        "time_in_amber_pct": 0.0,
        "time_in_red_pct": 0.0,
        "status": "PASS",
        "anomalies": 0,
        "evaluator_comment": "Battery reserve was maintained above the 30% green threshold throughout the entire sortie. Minimum observed reserve of 28.3% recorded 12 seconds before landing, within acceptable operational margin. Energy consumption profile consistent with ConOps flight plan. No emergency power events recorded."
    },
    {
        "kpi_id": "KPI-05",
        "name": "Altitude Holding Accuracy",
        "oso_reference": "EASA SORA OSO #06 — Procedures are in place to avoid flying over people",
        "cap_reference": "UK SORA GRC — Operational Volume",
        "threshold_green": "Deviation < 5m from planned",
        "threshold_amber": "Deviation < 15m from planned",
        "threshold_red": "Deviation >= 15m from planned",
        "observed_mean_deviation": 2.1,
        "observed_max_deviation": 11.4,
        "observed_min_deviation": 0.1,
        "time_in_green_pct": 91.8,
        "time_in_amber_pct": 8.2,
        "time_in_red_pct": 0.0,
        "status": "PASS",
        "anomalies": 0,
        "evaluator_comment": "Altitude holding performance was within acceptable limits. Maximum deviation of 11.4m recorded during a wind gust event at 00:15:44, within the amber threshold. Flight controller response time of 1.2 seconds to compensate was within specification. No operational volume breaches recorded."
    },
    {
        "kpi_id": "KPI-06",
        "name": "Speed Envelope Compliance",
        "oso_reference": "EASA SORA ConOps Envelope",
        "cap_reference": "CAP 3008 Section 4.1",
        "threshold_green": "<= 25 m/s",
        "threshold_amber": "<= 28 m/s",
        "threshold_red": "> 28 m/s",
        "observed_mean": 18.3,
        "observed_max": 24.7,
        "observed_min": 0.0,
        "time_in_green_pct": 100.0,
        "time_in_amber_pct": 0.0,
        "time_in_red_pct": 0.0,
        "status": "PASS",
        "anomalies": 0,
        "evaluator_comment": "Speed envelope compliance was maintained throughout the sortie. Maximum observed speed of 24.7 m/s remained within the green threshold. Speed profile consistent with ConOps operational parameters. No exceedances recorded."
    },
    {
        "kpi_id": "KPI-07",
        "name": "Wind Envelope Compliance",
        "oso_reference": "Platform manufacturer operating limits",
        "cap_reference": "UK SORA OSO #04",
        "threshold_green": "<= 10 m/s",
        "threshold_amber": "<= 12 m/s",
        "threshold_red": "> 12 m/s",
        "observed_mean": 6.8,
        "observed_max": 13.2,
        "observed_min": 1.2,
        "time_in_green_pct": 82.4,
        "time_in_amber_pct": 14.9,
        "time_in_red_pct": 2.7,
        "status": "WARNING",
        "anomalies": 1,
        "evaluator_comment": "Wind speed exceeded the manufacturer's operating limit of 12 m/s on one occasion at 00:15:44 (peak 13.2 m/s, duration 26 seconds). This coincided with the altitude deviation event recorded under KPI-05, confirming a single meteorological cause for both findings. The platform maintained controlled flight throughout and did not breach the operational volume. However, pre-flight meteorological assessment should have captured this risk. Recommendation: enhance weather monitoring integration in pre-flight planning workflow."
    }
]

# ── Anomaly Log ───────────────────────────────────────────────────────────────
ANOMALIES = [
    {
        "anomaly_id": "ANO-001",
        "timestamp": "00:15:44",
        "event": "Wind Speed Exceedance + Altitude Deviation",
        "severity": "MEDIUM",
        "kpis_affected": ["KPI-05", "KPI-07"],
        "description": "Wind speed exceeded manufacturer operating limit (peak 13.2 m/s) causing altitude deviation of 11.4m from planned flight path. Platform maintained controlled flight. Single meteorological event affecting two KPIs simultaneously.",
        "platform_response": "Automatic altitude correction initiated. Flight controller compensated within 1.2 seconds.",
        "easa_reference": "EASA SORA OSO #04, OSO #06",
        "uk_sora_reference": "UK SORA GRC Mitigation M2",
        "resolution": "Monitored. Flight continued within operational parameters.",
        "recommendation": "Enhance pre-flight meteorological assessment. Consider minimum wind speed threshold for sortie go/no-go decision."
    },
    {
        "anomaly_id": "ANO-002",
        "timestamp": "00:18:23",
        "event": "GPS Satellite Degradation",
        "severity": "LOW",
        "kpis_affected": ["KPI-02"],
        "description": "GPS satellite count dropped to 5 for 47 seconds near rail overbridge at waypoint 4. Consistent with signal multipath from infrastructure. Platform maintained navigation integrity using IMU dead reckoning.",
        "platform_response": "Automatic fallback to IMU-assisted navigation. GPS recovered within 47 seconds.",
        "easa_reference": "EASA SORA OSO #01",
        "uk_sora_reference": "UK SORA GRC Assessment",
        "resolution": "Resolved automatically. No operator intervention required.",
        "recommendation": "Document waypoint 4 as a known signal degradation zone. Include in ConOps risk register."
    },
    {
        "anomaly_id": "ANO-003",
        "timestamp": "00:22:41",
        "event": "C2 Link Degradation — Event 1",
        "severity": "HIGH",
        "kpis_affected": ["KPI-03"],
        "description": "C2 link signal dropped to -91.3 dBm for 38 seconds, breaching the -85 dBm safety threshold. Platform initiated predictive RTH protocol before full signal loss. Dual-link failover to satellite communications activated within 2 seconds.",
        "platform_response": "Predictive RTH initiated. Satellite C2 link activated. Primary cellular link recovered after 38 seconds. RTH cancelled by operator following link recovery.",
        "easa_reference": "EASA SORA OSO #10",
        "uk_sora_reference": "CAP 3008 Section 6.2",
        "resolution": "Managed via failover protocol. Requires investigation before next sortie.",
        "recommendation": "HOLD further sorties pending cellular coverage analysis along route segment 4-5. Review dual-link handover threshold settings. Consider alternative cellular provider coverage assessment."
    },
    {
        "anomaly_id": "ANO-004",
        "timestamp": "00:28:15",
        "event": "C2 Link Degradation — Event 2",
        "severity": "MEDIUM",
        "kpis_affected": ["KPI-03"],
        "description": "Second C2 link degradation event, -88.7 dBm for 19 seconds. Less severe than Event 1. Satellite failover did not activate as signal remained marginally above absolute threshold.",
        "platform_response": "No automatic response triggered. Operator monitored situation. Signal recovered without intervention.",
        "easa_reference": "EASA SORA OSO #10",
        "uk_sora_reference": "CAP 3008 Section 6.2",
        "resolution": "Signal self-recovered. Related to same route segment as Event 1.",
        "recommendation": "Confirms pattern of C2 link weakness on route segment 4-5. Supports recommendation to hold further sorties pending coverage review."
    }
]

# ── Regulatory Assessment ─────────────────────────────────────────────────────
REGULATORY = {
    "uk_sora": {
        "framework": "UK SORA (in force April 2025)",
        "authority": "UK Civil Aviation Authority",
        "grc": "GRC 2 — Sparsely populated area, UAS characteristic class C1",
        "arc": "ARC-a — Controlled airspace with mitigation",
        "sail_derived": "SAIL III",
        "sail_confirmed": "SAIL III",
        "sail_match": True,
        "oso_compliance": {
            "total_osos": 12,
            "compliant": 10,
            "partial": 2,
            "non_compliant": 0,
            "partial_details": ["OSO #10 — C2 link integrity: partial compliance. Two threshold exceedances recorded. Failover protocol performed correctly but frequency of amber-zone operation requires remediation.", "OSO #04 — Wind conditions: partial compliance. One exceedance of manufacturer limits recorded. Pre-flight meteorological assessment gap identified."]
        },
        "operational_pathway": "Atypical Air Environment (AAE) — CAP 3040",
        "aae_justification": "Rail corridor with negligible manned aircraft traffic. Network Rail airspace coordination completed.",
        "cap_3182_alignment": "Trial findings contribute to CAA BVLOS Roadmap evidence base for rail infrastructure inspection use case. Target: routine BVLOS by 2027.",
        "overall_assessment": "CONDITIONAL PASS — Two OSOs require remediation before next sortie authorisation."
    },
    "easa_sora": {
        "framework": "EASA SORA 2.5 (adopted September 2025)",
        "authority": "European Union Aviation Safety Agency",
        "grc": "GRC 2",
        "arc": "ARC-a",
        "sail_derived": "SAIL III",
        "m1_mitigations": {
            "M1A": "Procedural — ConOps route planning avoids populated areas. Verified.",
            "M1B": "Equipment — Geofencing and RTH verified operational during pre-flight check.",
            "M1C": "U-space integration — Not applicable for current trial corridor. Noted for future scalability assessment."
        },
        "transferable_evidence": "GRC, ARC, and SAIL derivation methodology equivalent to UK SORA. KPI evidence transferable with jurisdictional annotation.",
        "jurisdiction_gaps": ["U-space integration requirement under EASA IR 2021/664 not applicable to current UK trial. Will require assessment for European consortium sorties.", "EASA Remote ID class marking verification required for EU operations."],
        "overall_assessment": "CONDITIONAL PASS — Evidence transferable from UK SORA assessment with noted jurisdictional gaps."
    }
}

# ── Recommendations ───────────────────────────────────────────────────────────
RECOMMENDATIONS = [
    {
        "rec_id": "REC-001",
        "priority": "HIGH",
        "category": "C2 Link",
        "title": "Cellular Coverage Remediation on Route Segment 4-5",
        "description": "Two C2 link threshold exceedances recorded on route segment between waypoints 4 and 5. Cellular coverage analysis required before next sortie authorisation. Consider alternative network provider assessment and potential relay station deployment.",
        "responsible": "Purple Transform Ltd — Systems Engineering",
        "deadline": "Before next sortie",
        "easa_reference": "EASA SORA OSO #10",
        "trl_impact": "Blocks progression from TRL 6 to TRL 7 for this route segment."
    },
    {
        "rec_id": "REC-002",
        "priority": "MEDIUM",
        "category": "Pre-Flight Planning",
        "title": "Enhanced Meteorological Assessment Integration",
        "description": "Pre-flight weather assessment failed to capture wind speed exceedance risk at waypoint 3-4 transition. Recommend integration of real-time wind speed monitoring with automated go/no-go threshold check in pre-flight workflow.",
        "responsible": "Purple Transform Ltd — Operations",
        "deadline": "Within 30 days",
        "easa_reference": "EASA SORA OSO #04",
        "trl_impact": "Procedural gap. Does not block sortie authorisation once remediated."
    },
    {
        "rec_id": "REC-003",
        "priority": "MEDIUM",
        "category": "ConOps",
        "title": "Waypoint 4 GPS Degradation Zone Documentation",
        "description": "GPS signal multipath near rail overbridge at waypoint 4 is a predictable environmental characteristic. Document as known degradation zone in ConOps risk register. Evaluate feasibility of RTK GPS ground reference station deployment.",
        "responsible": "BCU Evaluation Team + Purple Transform",
        "deadline": "Within 14 days",
        "easa_reference": "EASA SORA OSO #01",
        "trl_impact": "Informational. Documents known environmental limitation."
    },
    {
        "rec_id": "REC-004",
        "priority": "LOW",
        "category": "Regulatory",
        "title": "U-Space Integration Assessment for European Sorties",
        "description": "Current UK trial operates outside U-space framework. European consortium sorties will require U-space integration under EASA IR 2021/664. Recommend early engagement with U-space service provider to assess integration requirements.",
        "responsible": "BCU Evaluation Team",
        "deadline": "Within 60 days",
        "easa_reference": "EASA IR 2021/664",
        "trl_impact": "Strategic. Required for European scalability of EARHEART platform."
    }
]

# ── TRL Assessment ────────────────────────────────────────────────────────────
TRL = {
    "current_trl": 6,
    "trl_description": "TRL 6 — Technology demonstrated in relevant environment (industrially relevant environment in the case of key enabling technologies)",
    "trl_evidence": "Platform demonstrated controlled BVLOS flight over rail corridor in operational environment. 5 of 7 KPIs fully met. Failover protocols validated. Two KPIs require remediation.",
    "trl_7_requirements": ["C2 link reliability across full route demonstrated across minimum 3 consecutive sorties without threshold exceedance.", "Meteorological pre-flight assessment enhanced and validated.", "Regulatory evidence package complete for UK SORA SAIL III submission."],
    "trl_7_blocker": "C2 link remediation on route segment 4-5 is the primary blocker for TRL 7 progression.",
    "projected_trl_7_date": "Q4 2026 subject to C2 link remediation completion."
}

# ── White Paper Contribution ──────────────────────────────────────────────────
WHITE_PAPER = {
    "section": "Section 4.2 — Rail Infrastructure Inspection Use Case",
    "key_findings": [
        "BVLOS inspection of rail corridor demonstrated viable at TRL 6 for Network Rail use case under Atypical Air Environment pathway (CAP 3040).",
        "C2 link reliability in proximity to rail infrastructure presents a recurring technical challenge requiring route-specific cellular coverage planning.",
        "Dual-link failover architecture (cellular + satellite) performed correctly during C2 degradation events, validating the redundancy design.",
        "GPS signal multipath near rail overbridges is a predictable environmental characteristic requiring documentation in ConOps risk registers.",
        "SAIL III assessment confirmed appropriate for sparsely populated rail corridor operations under UK SORA.",
        "Evidence transferable to EASA SORA 2.5 framework with jurisdictional annotations for European consortium sorties."
    ],
    "regulatory_implications": [
        "AAE pathway (CAP 3040) provides viable regulatory route for rail corridor BVLOS without formal airspace segregation.",
        "CAP 3182 BVLOS Roadmap target of routine rail inspection BVLOS by 2027 is technically achievable subject to C2 link remediation across route network.",
        "Dual-framework evidence approach (UK SORA + EASA SORA 2.5) supports regulatory harmonisation across EARHEART consortium jurisdictions."
    ],
    "dissemination_target": ["UK CAA — BVLOS Roadmap evidence submission", "EASA — SORA 2.5 evidence base", "Network Rail — Operational adoption assessment", "EARHEART Consortium Governance Meeting Q3 2026"]
}

# ── Save everything ───────────────────────────────────────────────────────────
Path("data").mkdir(exist_ok=True)

trial_data = {
    "trial": TRIAL,
    "kpis": KPIS,
    "anomalies": ANOMALIES,
    "regulatory": REGULATORY,
    "recommendations": RECOMMENDATIONS,
    "trl": TRL,
    "white_paper": WHITE_PAPER,
    "generated": datetime.now().isoformat(),
    "status": "CONDITIONAL PASS"
}

with open("data/trial_assessment.json", "w") as f:
    json.dump(trial_data, f, indent=2)

print("Trial assessment data generated:")
print(f"  Trial ID:      {TRIAL['trial_id']}")
print(f"  KPIs:          {len(KPIS)}")
print(f"  Anomalies:     {len(ANOMALIES)}")
print(f"  Status:        CONDITIONAL PASS")
print(f"Saved to data/trial_assessment.json")
print("Run: streamlit run app.py")
