import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json
import os
from datetime import datetime
from utils.report_engine import (
    load_assessment, get_status_colour, get_status_bg,
    compute_overall_score, generate_executive_summary,
    format_oso_compliance
)

st.set_page_config(
    page_title="BVLOS Trial Evaluation Report",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Styling ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .stApp { background-color: #f8fafc; }
    [data-testid="stSidebar"] { background-color: #1F3863; }
    [data-testid="stSidebar"] * { color: #c8d8e8 !important; }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2 { color: #ffffff !important; }

    .report-header {
        background: linear-gradient(135deg, #1F3863 0%, #2c5282 100%);
        padding: 24px 32px; border-radius: 8px; margin-bottom: 20px;
    }
    .report-title { font-size: 1.6rem; font-weight: 800; color: #ffffff; margin: 0; }
    .report-subtitle { font-size: 0.85rem; color: #90cdf4; margin-top: 4px; }
    .report-meta { font-size: 0.72rem; color: #63b3ed; margin-top: 8px; font-family: monospace; }

    .metric-card {
        background: white; border-radius: 8px; padding: 14px 18px;
        border: 1px solid #e2e8f0; border-top: 3px solid #1F3863;
        text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    .metric-label { font-size: 0.62rem; color: #718096; letter-spacing: 0.12em;
                    text-transform: uppercase; margin-bottom: 5px; font-weight: 600; }
    .metric-value { font-size: 1.6rem; font-weight: 800; color: #1F3863; }
    .metric-unit  { font-size: 0.68rem; color: #a0aec0; margin-top: 2px; }

    .section-title {
        font-size: 0.68rem; font-weight: 700; color: #1F3863;
        letter-spacing: 0.15em; text-transform: uppercase;
        border-bottom: 2px solid #e2e8f0; padding-bottom: 5px; margin: 18px 0 10px 0;
    }
    .exec-summary {
        background: #f0f7ff; border: 1px solid #bee3f8; border-left: 4px solid #1F3863;
        border-radius: 6px; padding: 16px 20px; font-size: 0.9rem;
        color: #2d3748; line-height: 1.7;
    }
    .kpi-card {
        background: white; border-radius: 8px; padding: 14px 18px;
        border: 1px solid #e2e8f0; margin: 6px 0;
        box-shadow: 0 1px 2px rgba(0,0,0,0.04);
    }
    .anomaly-card {
        border-radius: 6px; padding: 14px 18px; margin: 8px 0;
    }
    .rec-card {
        background: white; border-radius: 6px; padding: 14px 18px;
        border: 1px solid #e2e8f0; margin: 8px 0;
    }
    .footer { font-size: 0.68rem; color: #a0aec0; text-align: center; margin-top: 2rem; }
</style>
""", unsafe_allow_html=True)

CLEAN = dict(paper_bgcolor="white", plot_bgcolor="#f8fafc",
             font=dict(family="Arial", color="#2d3748", size=11),
             margin=dict(l=40, r=20, t=50, b=40))

# ── Load Data ─────────────────────────────────────────────────────────────────
if not os.path.exists("data/trial_assessment.json"):
    st.error("Assessment data not found. Run: python generate_trial_data.py")
    st.stop()

data  = load_assessment()
trial = data["trial"]
kpis  = data["kpis"]
anomalies = data["anomalies"]
regulatory = data["regulatory"]
recommendations = data["recommendations"]
trl   = data["trl"]
wp    = data["white_paper"]
score = compute_overall_score(kpis)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## EARHEART")
    st.markdown("### Independent Evaluation")
    st.markdown("---")
    st.markdown(f"**{trial['trial_id']}**")
    st.caption(f"Date: {trial['date']}")
    st.caption(f"Operator: {trial['operator']}")
    st.caption(f"Platform: {trial['platform']}")
    st.caption(f"SAIL Level: {trial['sail_level']}")
    st.caption(f"Status: {data['status']}")
    st.markdown("---")

    view = st.radio("Report Section", [
        "Executive Summary",
        "KPI Scorecard",
        "Anomaly Log",
        "Regulatory Assessment",
        "Recommendations",
        "TRL Assessment",
        "White Paper Contribution",
        "Export Report"
    ])

    st.markdown("---")
    st.caption(f"Evaluator: {trial['evaluator']}")
    st.caption(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

# ── Header ────────────────────────────────────────────────────────────────────
status_colour = get_status_colour(data["status"])
st.markdown(f"""
<div class="report-header">
    <div class="report-title">📋 BVLOS Trial Evaluation Report</div>
    <div class="report-subtitle">{trial['trial_name']} | EU EARHEART Independent Evaluation</div>
    <div class="report-meta">
        TRIAL: {trial['trial_id']} &nbsp;|&nbsp;
        DATE: {trial['date']} &nbsp;|&nbsp;
        SAIL: {trial['sail_level']} &nbsp;|&nbsp;
        TRL: {trl['current_trl']} &nbsp;|&nbsp;
        STATUS: <span style="color:#{'90EE90' if 'PASS' in data['status'] else 'FFD700'}">{data['status']}</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# EXECUTIVE SUMMARY
# ══════════════════════════════════════════════════════════════════════════════
if view == "Executive Summary":
    st.markdown('<div class="section-title">Trial Overview</div>', unsafe_allow_html=True)

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    cards = [
        ("Duration",    f"{trial['flight_duration_mins']} min", ""),
        ("Distance",    f"{trial['distance_km']} km", ""),
        ("KPIs Passed", f"{score['passed']}/{score['total_kpis']}", ""),
        ("Warnings",    score["warnings"], ""),
        ("Anomalies",   score["total_anomalies"], ""),
        ("TRL Level",   trl["current_trl"], ""),
    ]
    for col, (label, val, unit) in zip([c1,c2,c3,c4,c5,c6], cards):
        col.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{val}</div><div class="metric-unit">{unit}</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">Executive Summary</div>', unsafe_allow_html=True)
    summary = generate_executive_summary(data)
    st.markdown(f'<div class="exec-summary">{summary.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">Trial Details</div>', unsafe_allow_html=True)
    details = {
        "Trial ID": trial["trial_id"],
        "Location": trial["location"],
        "Operator": trial["operator"],
        "Platform": trial["platform"],
        "Authorisation Ref": trial["authorisation_ref"],
        "ConOps Ref": trial["conops_ref"],
        "Regulatory Frameworks": ", ".join(trial["framework"]),
        "SAIL Level": trial["sail_level"],
        "Operational Pathway": trial.get("operational_pathway", "Atypical Air Environment"),
        "End User": trial["end_user"],
        "Consortium": trial["consortium_project"],
        "Evaluator": trial["evaluator"],
    }
    df_details = pd.DataFrame(list(details.items()), columns=["Field", "Value"])
    st.dataframe(df_details, use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════════════════════════════════════
# KPI SCORECARD
# ══════════════════════════════════════════════════════════════════════════════
elif view == "KPI Scorecard":
    st.markdown('<div class="section-title">KPI Performance Summary</div>', unsafe_allow_html=True)

    for kpi in kpis:
        colour = get_status_colour(kpi["status"])
        bg     = get_status_bg(kpi["status"])
        green  = kpi.get("time_in_green_pct", 0)
        amber  = kpi.get("time_in_amber_pct", 0)
        red    = kpi.get("time_in_red_pct", 0)

        st.markdown(f"""
        <div class="kpi-card" style="border-left: 4px solid {colour};">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px;">
                <div style="flex:1;">
                    <div style="font-size:0.65rem; color:#718096; text-transform:uppercase; letter-spacing:0.1em;">{kpi['kpi_id']} | {kpi['oso_reference']}</div>
                    <div style="font-size:1rem; font-weight:700; color:#2d3748; margin-top:2px;">{kpi['name']}</div>
                    <div style="font-size:0.82rem; color:#4a5568; margin-top:4px; font-family:monospace;">Threshold: {kpi['threshold_green']}</div>
                </div>
                <div style="text-align:right; min-width:120px;">
                    <div style="color:{colour}; font-weight:800; font-size:1rem;">{kpi['status']}</div>
                    <div style="font-size:0.72rem; color:#718096; margin-top:2px;">{green:.1f}% in green zone</div>
                    <div style="font-size:0.72rem; color:#e67e22;">{amber:.1f}% amber | <span style="color:#e74c3c">{red:.1f}% red</span></div>
                </div>
            </div>
            <div style="background:#f7fafc; border-radius:4px; padding:10px 12px; margin-top:10px; font-size:0.82rem; color:#4a5568; line-height:1.6; border-left:3px solid {colour};">
                {kpi['evaluator_comment']}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">KPI Radar Chart</div>', unsafe_allow_html=True)
    labels = [k["name"].split("(")[0].strip() for k in kpis]
    values = [k.get("time_in_green_pct", 0) for k in kpis]

    fig_radar = go.Figure(data=go.Scatterpolar(
        r=values + [values[0]],
        theta=labels + [labels[0]],
        fill="toself",
        fillcolor="rgba(31,56,99,0.1)",
        line=dict(color="#1F3863", width=2),
        marker=dict(color="#1F3863", size=6),
    ))
    fig_radar.add_trace(go.Scatterpolar(
        r=[80]*len(labels) + [80],
        theta=labels + [labels[0]],
        line=dict(color="#e74c3c", width=1, dash="dash"),
        name="Minimum Acceptable (80%)",
        marker=dict(size=0)
    ))
    fig_radar.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], tickfont=dict(color="#718096"), gridcolor="#e2e8f0"),
            angularaxis=dict(tickfont=dict(color="#2d3748", size=10), gridcolor="#e2e8f0"),
            bgcolor="#f8fafc"
        ),
        paper_bgcolor="white", height=480,
        margin=dict(l=80, r=80, t=40, b=40),
        legend=dict(orientation="h", y=-0.1),
        showlegend=True
    )
    st.plotly_chart(fig_radar, use_container_width=True)

    st.markdown('<div class="section-title">Green Zone Performance by KPI</div>', unsafe_allow_html=True)
    fig_bar = go.Figure()
    colours = [get_status_colour(k["status"]) for k in kpis]
    fig_bar.add_trace(go.Bar(
        x=[k.get("time_in_green_pct", 0) for k in kpis],
        y=[k["kpi_id"] for k in kpis],
        orientation="h",
        marker_color=colours,
        text=[f"{k.get('time_in_green_pct', 0):.1f}%" for k in kpis],
        textposition="inside",
        textfont=dict(color="white", size=11)
    ))
    fig_bar.add_vline(x=80, line_dash="dash", line_color="#e74c3c",
                      annotation_text="80% minimum", annotation_font_color="#e74c3c")
    fig_bar.update_layout(**CLEAN, height=320, xaxis=dict(range=[0, 100], title="% Time in Green Zone"))
    st.plotly_chart(fig_bar, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# ANOMALY LOG
# ══════════════════════════════════════════════════════════════════════════════
elif view == "Anomaly Log":
    st.markdown('<div class="section-title">Anomaly Detection Log</div>', unsafe_allow_html=True)

    if not anomalies:
        st.success("No anomalies detected during this trial sortie.")
    else:
        high   = [a for a in anomalies if a["severity"] == "HIGH"]
        medium = [a for a in anomalies if a["severity"] == "MEDIUM"]
        low    = [a for a in anomalies if a["severity"] == "LOW"]

        c1, c2, c3 = st.columns(3)
        c1.markdown(f'<div class="metric-card" style="border-top-color:#e74c3c;"><div class="metric-label">High Severity</div><div class="metric-value" style="color:#e74c3c">{len(high)}</div></div>', unsafe_allow_html=True)
        c2.markdown(f'<div class="metric-card" style="border-top-color:#e67e22;"><div class="metric-label">Medium Severity</div><div class="metric-value" style="color:#e67e22">{len(medium)}</div></div>', unsafe_allow_html=True)
        c3.markdown(f'<div class="metric-card" style="border-top-color:#27ae60;"><div class="metric-label">Low Severity</div><div class="metric-value" style="color:#27ae60">{len(low)}</div></div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        for a in anomalies:
            colour = get_status_colour(a["severity"])
            bg     = get_status_bg(a["severity"])
            st.markdown(f"""
            <div class="anomaly-card" style="background:{bg}; border:1px solid #e2e8f0; border-left:4px solid {colour};">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                    <div>
                        <span style="color:{colour}; font-weight:800; font-family:monospace; font-size:0.8rem;">{a['severity']}</span>
                        <span style="color:#2d3748; font-weight:700; font-size:0.95rem; margin-left:10px;">{a['event']}</span>
                        <span style="color:#718096; font-size:0.78rem; margin-left:8px;">@ {a['timestamp']}</span>
                    </div>
                    <div style="font-size:0.7rem; color:#718096; font-family:monospace;">{a['anomaly_id']}</div>
                </div>
                <div style="font-size:0.84rem; color:#4a5568; margin-top:8px; line-height:1.6;">{a['description']}</div>
                <div style="margin-top:8px; display:flex; gap:16px; flex-wrap:wrap;">
                    <div style="font-size:0.75rem; color:#718096;"><strong>Platform response:</strong> {a['platform_response']}</div>
                </div>
                <div style="margin-top:6px; display:flex; gap:16px; flex-wrap:wrap;">
                    <div style="font-size:0.72rem; color:#4a7a9b;">EASA: {a['easa_reference']}</div>
                    <div style="font-size:0.72rem; color:#4a7a9b;">UK SORA: {a['uk_sora_reference']}</div>
                </div>
                <div style="margin-top:6px; font-size:0.78rem; color:#2d3748; font-style:italic;"><strong>Recommendation:</strong> {a['recommendation']}</div>
            </div>
            """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# REGULATORY ASSESSMENT
# ══════════════════════════════════════════════════════════════════════════════
elif view == "Regulatory Assessment":
    st.markdown('<div class="section-title">Dual-Framework Regulatory Assessment</div>', unsafe_allow_html=True)
    st.info("EARHEART spans UK and European partners. Evidence assessed against both UK SORA (April 2025) and EASA SORA 2.5 to identify transferable evidence and jurisdiction-specific gaps.")

    col1, col2 = st.columns(2)

    with col1:
        uk = regulatory["uk_sora"]
        uk_colour = get_status_colour("PASS" if "PASS" in uk["overall_assessment"] else "WARNING")
        st.markdown(f"""
        <div style="background:#1F3863; border-radius:8px 8px 0 0; padding:12px 16px;">
            <div style="color:white; font-weight:800; font-size:1rem;">UK SORA (April 2025)</div>
            <div style="color:#90cdf4; font-size:0.78rem;">UK Civil Aviation Authority</div>
        </div>
        <div style="background:white; border:1px solid #e2e8f0; border-top:none; border-radius:0 0 8px 8px; padding:16px;">
            <div style="font-size:0.8rem; color:#4a5568; margin-bottom:8px;"><strong>GRC:</strong> {uk['grc']}</div>
            <div style="font-size:0.8rem; color:#4a5568; margin-bottom:8px;"><strong>ARC:</strong> {uk['arc']}</div>
            <div style="font-size:0.8rem; color:#4a5568; margin-bottom:8px;"><strong>SAIL Derived:</strong> {uk['sail_derived']} | <strong>Confirmed:</strong> {uk['sail_confirmed']} {"✓" if uk['sail_match'] else "✗"}</div>
            <div style="font-size:0.8rem; color:#4a5568; margin-bottom:8px;"><strong>Pathway:</strong> {uk['operational_pathway']}</div>
            <div style="font-size:0.8rem; color:#4a5568; margin-bottom:12px;"><strong>CAP 3182:</strong> {uk['cap_3182_alignment']}</div>
            <div style="background:#f0f7ff; border-radius:4px; padding:10px 12px;">
                <div style="font-size:0.72rem; color:#718096; font-weight:700; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:4px;">OSO Compliance</div>
                <div style="font-size:0.85rem; color:#2d3748;">
                    {uk['oso_compliance']['compliant']}/{uk['oso_compliance']['total_osos']} compliant &nbsp;|&nbsp;
                    {uk['oso_compliance']['partial']} partial &nbsp;|&nbsp;
                    {uk['oso_compliance']['non_compliant']} non-compliant
                </div>
            </div>
            <div style="margin-top:10px; padding:10px 12px; background:{"#eafaf1" if "PASS" in uk['overall_assessment'] else "#fdf2e9"}; border-radius:4px; border-left:3px solid {uk_colour}; font-size:0.82rem; font-weight:700; color:{uk_colour};">{uk['overall_assessment']}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        easa = regulatory["easa_sora"]
        easa_colour = get_status_colour("PASS" if "PASS" in easa["overall_assessment"] else "WARNING")
        st.markdown(f"""
        <div style="background:#2c5282; border-radius:8px 8px 0 0; padding:12px 16px;">
            <div style="color:white; font-weight:800; font-size:1rem;">EASA SORA 2.5 (September 2025)</div>
            <div style="color:#90cdf4; font-size:0.78rem;">European Union Aviation Safety Agency</div>
        </div>
        <div style="background:white; border:1px solid #e2e8f0; border-top:none; border-radius:0 0 8px 8px; padding:16px;">
            <div style="font-size:0.8rem; color:#4a5568; margin-bottom:8px;"><strong>GRC:</strong> {easa['grc']}</div>
            <div style="font-size:0.8rem; color:#4a5568; margin-bottom:8px;"><strong>ARC:</strong> {easa['arc']}</div>
            <div style="font-size:0.8rem; color:#4a5568; margin-bottom:8px;"><strong>SAIL Derived:</strong> {easa['sail_derived']}</div>
            <div style="font-size:0.8rem; color:#4a5568; margin-bottom:8px;"><strong>M1A:</strong> {easa['m1_mitigations']['M1A']}</div>
            <div style="font-size:0.8rem; color:#4a5568; margin-bottom:8px;"><strong>M1B:</strong> {easa['m1_mitigations']['M1B']}</div>
            <div style="font-size:0.8rem; color:#4a5568; margin-bottom:8px;"><strong>Transferable evidence:</strong> {easa['transferable_evidence']}</div>
            <div style="background:#fff8e1; border-radius:4px; padding:10px 12px; margin-bottom:8px;">
                <div style="font-size:0.72rem; color:#718096; font-weight:700; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:4px;">Jurisdiction Gaps</div>
                {"".join(f'<div style="font-size:0.8rem; color:#7b5800; margin-bottom:3px;">• {g}</div>' for g in easa['jurisdiction_gaps'])}
            </div>
            <div style="margin-top:10px; padding:10px 12px; background:{"#eafaf1" if "PASS" in easa['overall_assessment'] else "#fdf2e9"}; border-radius:4px; border-left:3px solid {easa_colour}; font-size:0.82rem; font-weight:700; color:{easa_colour};">{easa['overall_assessment']}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">OSO Partial Compliance Details</div>', unsafe_allow_html=True)
    for detail in regulatory["uk_sora"]["oso_compliance"]["partial_details"]:
        st.markdown(f"""
        <div style="background:#fff8e1; border:1px solid #fde68a; border-left:4px solid #e67e22; border-radius:6px; padding:12px 16px; margin:6px 0; font-size:0.85rem; color:#4a5568;">
            {detail}
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# RECOMMENDATIONS
# ══════════════════════════════════════════════════════════════════════════════
elif view == "Recommendations":
    st.markdown('<div class="section-title">Evaluation Recommendations</div>', unsafe_allow_html=True)

    priority_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    sorted_recs = sorted(recommendations, key=lambda x: priority_order.get(x["priority"], 3))

    for rec in sorted_recs:
        colour = get_status_colour(rec["priority"])
        bg     = get_status_bg(rec["priority"])
        st.markdown(f"""
        <div class="rec-card" style="border-left:4px solid {colour};">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px;">
                <div>
                    <span style="color:{colour}; font-weight:800; font-size:0.78rem; font-family:monospace;">{rec['priority']}</span>
                    <span style="color:#718096; font-size:0.72rem; margin-left:8px;">{rec['rec_id']} | {rec['category']}</span>
                    <div style="font-size:0.98rem; font-weight:700; color:#2d3748; margin-top:4px;">{rec['title']}</div>
                </div>
                <div style="font-size:0.75rem; color:#e74c3c; font-weight:700;">{rec['deadline']}</div>
            </div>
            <div style="font-size:0.84rem; color:#4a5568; margin-top:8px; line-height:1.6;">{rec['description']}</div>
            <div style="margin-top:8px; display:flex; gap:20px; flex-wrap:wrap;">
                <div style="font-size:0.72rem; color:#4a7a9b;">Ref: {rec['easa_reference']}</div>
                <div style="font-size:0.72rem; color:#718096;">Responsible: {rec['responsible']}</div>
            </div>
            <div style="margin-top:6px; font-size:0.75rem; color:#718096; font-style:italic;">TRL Impact: {rec['trl_impact']}</div>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TRL ASSESSMENT
# ══════════════════════════════════════════════════════════════════════════════
elif view == "TRL Assessment":
    st.markdown('<div class="section-title">Technology Readiness Level Assessment</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    c1.markdown(f'<div class="metric-card"><div class="metric-label">Current TRL</div><div class="metric-value">{trl["current_trl"]}</div><div class="metric-unit">of 9</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="metric-card"><div class="metric-label">Projected TRL 7</div><div class="metric-value" style="font-size:1.1rem">{trl["projected_trl_7_date"]}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style="background:#f0f7ff; border:1px solid #bee3f8; border-left:4px solid #1F3863; border-radius:6px; padding:14px 18px; font-size:0.88rem; color:#2d3748; line-height:1.7; margin-bottom:12px;">
        <strong>{trl['trl_description']}</strong><br><br>{trl['trl_evidence']}
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Requirements for TRL 7 Progression</div>', unsafe_allow_html=True)
    for req in trl["trl_7_requirements"]:
        st.markdown(f'<div style="background:white; border:1px solid #e2e8f0; border-left:3px solid #1F3863; border-radius:4px; padding:10px 14px; margin:6px 0; font-size:0.85rem; color:#4a5568;">• {req}</div>', unsafe_allow_html=True)

    st.markdown(f"""
    <div style="background:#fdedec; border:1px solid #fadbd8; border-left:4px solid #e74c3c; border-radius:6px; padding:12px 16px; margin-top:12px; font-size:0.85rem; color:#922b21; font-weight:600;">
        PRIMARY BLOCKER: {trl['trl_7_blocker']}
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">TRL Scale Reference</div>', unsafe_allow_html=True)
    trl_data = {
        "TRL": [1,2,3,4,5,6,7,8,9],
        "Description": [
            "Basic principles observed",
            "Technology concept formulated",
            "Experimental proof of concept",
            "Technology validated in lab",
            "Technology validated in relevant environment",
            "Technology demonstrated in relevant environment",
            "System prototype demonstration in operational environment",
            "System complete and qualified",
            "Actual system proven in operational environment"
        ],
        "Status": ["Done","Done","Done","Done","Done","CURRENT","Target","Future","Future"]
    }
    df_trl = pd.DataFrame(trl_data)
    st.dataframe(df_trl, use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════════════════════════════════════
# WHITE PAPER CONTRIBUTION
# ══════════════════════════════════════════════════════════════════════════════
elif view == "White Paper Contribution":
    st.markdown('<div class="section-title">BVLOS White Paper Contribution</div>', unsafe_allow_html=True)
    st.info(f"This trial contributes evidence to: {wp['section']} of the EARHEART BVLOS White Paper")

    st.markdown('<div class="section-title">Key Findings for White Paper</div>', unsafe_allow_html=True)
    for i, finding in enumerate(wp["key_findings"], 1):
        st.markdown(f"""
        <div style="background:white; border:1px solid #e2e8f0; border-left:3px solid #1F3863; border-radius:4px; padding:12px 16px; margin:6px 0; font-size:0.86rem; color:#2d3748; line-height:1.6;">
            <strong>{i}.</strong> {finding}
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Regulatory Implications</div>', unsafe_allow_html=True)
    for implication in wp["regulatory_implications"]:
        st.markdown(f"""
        <div style="background:#f0f7ff; border:1px solid #bee3f8; border-left:3px solid #2980b9; border-radius:4px; padding:12px 16px; margin:6px 0; font-size:0.86rem; color:#2d3748; line-height:1.6;">
            • {implication}
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Dissemination Targets</div>', unsafe_allow_html=True)
    for target in wp["dissemination_target"]:
        st.markdown(f'<div style="background:white; border:1px solid #e2e8f0; border-radius:4px; padding:8px 14px; margin:4px 0; font-size:0.84rem; color:#4a5568;">• {target}</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# EXPORT
# ══════════════════════════════════════════════════════════════════════════════
elif view == "Export Report":
    st.markdown('<div class="section-title">Export Evaluation Report</div>', unsafe_allow_html=True)
    st.info("Structured JSON export — formatted for CAA regulatory submission, consortium reporting, and BVLOS White Paper evidence package.")

    c1, c2 = st.columns(2)
    c1.markdown(f"**Trial ID:** {trial['trial_id']}")
    c1.markdown(f"**Status:** {data['status']}")
    c1.markdown(f"**KPIs:** {score['passed']}/{score['total_kpis']} passed")
    c2.markdown(f"**Anomalies:** {score['total_anomalies']}")
    c2.markdown(f"**TRL:** {trl['current_trl']}")
    c2.markdown(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    with open("data/trial_assessment.json", "r") as f:
        raw = f.read()

    st.download_button(
        "Download Full Evaluation Report (JSON)",
        data=raw,
        file_name=f"EARHEART_Evaluation_{trial['trial_id']}_{datetime.now().strftime('%Y%m%d')}.json",
        mime="application/json"
    )
    st.caption("JSON format — compatible with CAA evidence submission systems, EARHEART consortium reporting, and BCU digital twin platform integration.")

st.markdown('<p class="footer">BVLOS Trial Evaluation Report | BCU EARHEART Independent Evaluation | Lakshan Divakar | Brunel University London</p>', unsafe_allow_html=True)
