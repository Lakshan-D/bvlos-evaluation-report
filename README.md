# 📋 BVLOS Trial Evaluation Report Generator

**Independent evaluation report system for BVLOS UAV trial assessments — aligned with the EU-funded [EARHEART project](https://earheart-project.eu) and UK CAA BVLOS Roadmap (CAP 3182).**

---

## What It Does

This tool generates structured, evidence-based evaluation reports from BVLOS trial flight assessments. It implements the independent evaluation methodology that BCU applies on the EARHEART project — assessing UAV platform performance against SORA-derived KPIs, documenting anomalies with regulatory references, mapping findings against dual UK and EU frameworks, and producing structured outputs for regulatory submission and the BVLOS White Paper.

**The pipeline:**
```
Trial flight data → KPI evaluation → Anomaly documentation → Regulatory mapping → White Paper contribution → CAA/EASA submission
```

**This is the output side of BVLOS evaluation.** The drone telemetry analyser assesses the raw flight data. This tool takes those findings and turns them into the structured regulatory report that goes to the CAA, the consortium, and the BVLOS White Paper.

---

## Report Sections

| Section | What It Contains |
|---|---|
| Executive Summary | Trial overview, overall result, key metrics |
| KPI Scorecard | 7 SORA-derived KPIs with evaluator comments and radar chart |
| Anomaly Log | All safety events with severity, regulatory references, platform response |
| Regulatory Assessment | Dual-framework: UK SORA (April 2025) + EASA SORA 2.5 |
| Recommendations | Prioritised remediation actions with deadlines and TRL impact |
| TRL Assessment | Technology Readiness Level evaluation against EU definitions |
| White Paper Contribution | Key findings and regulatory implications for policy output |
| Export | Structured JSON for CAA submission and consortium reporting |

---

## KPIs Evaluated

| KPI | Threshold | Regulatory Basis |
|---|---|---|
| GPS Positioning Accuracy | HDOP < 2.0 | EASA SORA OSO #01 |
| GPS Satellite Coverage | >= 8 satellites | UK CAA CAP 722 |
| C2 Link Signal Integrity | > -75 dBm | EASA SORA OSO #10, CAP 3008 |
| Battery Reserve Margin | >= 30% | EASA UAS.SPEC.050 |
| Altitude Holding Accuracy | < 5m deviation | EASA SORA OSO #06 |
| Speed Envelope Compliance | <= 25 m/s | EASA ConOps Envelope |
| Wind Envelope Compliance | <= 10 m/s | Manufacturer limits, OSO #04 |

---

## Regulatory Frameworks Covered

- **UK SORA** (in force April 2025) — GRC, ARC, SAIL derivation, OSO compliance, CAP 3008 pathways, CAP 3182 roadmap
- **EASA SORA 2.5** (adopted September 2025) — M1A/M1B/M1C mitigations, transferable evidence, jurisdiction gaps
- **CAP 3008** — UK BVLOS operational pathways including Atypical Air Environment
- **CAP 3182** — UK CAA BVLOS Roadmap targeting routine operations by 2027
- **EASA IR 2021/664** — U-space integration requirements for European operations

---

## Tech Stack

- **App:** Streamlit
- **Visualisation:** Plotly (KPI radar, bar charts, TRL scale)
- **Data:** JSON assessment data, Pandas
- **Report Engine:** Custom SORA-aligned evaluation and reporting logic
- **Language:** Python 3.10+

---

## Quickstart

### 1. Clone the repo
```bash
git clone https://github.com/Lakshan-D/bvlos-evaluation-report.git
cd bvlos-evaluation-report
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate   # Windows
source venv/bin/activate  # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Generate sample trial assessment data
```bash
python generate_trial_data.py
```

Creates a realistic EARHEART-style trial assessment — Network Rail BVLOS rail corridor inspection, with two C2 link anomalies, a wind exceedance event, and a CONDITIONAL PASS overall result.

### 5. Run the app
```bash
streamlit run app.py
```

Opens at `http://localhost:8501`

---

## Project Structure

```
bvlos-evaluation-report/
├── app.py                      # Main Streamlit application
├── generate_trial_data.py      # Sample trial assessment generator
├── requirements.txt
├── utils/
│   └── report_engine.py        # Evaluation report generation engine
└── data/
    └── trial_assessment.json   # Generated assessment (after running generator)
```

---

## Relevance to EARHEART Project

The [EARHEART](https://earheart-project.eu) EU project trials cloud-based BVLOS drone operations. BCU's role is **independent evaluation** — not building the platform but assessing it. This tool demonstrates the evaluation reporting methodology:

1. **KPI Scorecard** — systematic assessment against SORA Operational Safety Objectives
2. **Anomaly Log** — safety event documentation with regulatory traceability
3. **Dual-Framework Assessment** — UK SORA and EASA SORA 2.5 for consortium-wide applicability
4. **TRL Assessment** — technology readiness evaluation against EU definitions
5. **White Paper Contribution** — structured findings for the EARHEART BVLOS White Paper and CAA BVLOS Roadmap submission

---

## Author

**Lakshan Divakar**
MSc Electronics & Electrical Engineering, Brunel University London
Research Lab Assistant — LiDAR, Drones, Sensor Fusion
Co-author: *Environment Sensing and Landmarks Detection for Accurate Self-Localisation*, IEEE FNWF 2024

[GitHub](https://github.com/Lakshan-D) | [LinkedIn](https://linkedin.com/in/lakshan-d) | [Email](mailto:lakshan.d.2108@gmail.com)

---

## License

MIT License — free to use, modify, and share with attribution.
