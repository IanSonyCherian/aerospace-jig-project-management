# Aerospace Jig Project Management

**A fictional €450,000 aerospace assembly and drilling jig project, managed end to end and structured to IPMA ICB4.**

[![Run all steps](https://github.com/IanSonyCherian/aerospace-jig-project-management/actions/workflows/run_all_steps.yml/badge.svg)](https://github.com/IanSonyCherian/aerospace-jig-project-management/actions/workflows/run_all_steps.yml)

<table>
<tr>
<td width="33%"><img src="02_jig_design_cad/output/jig_drawing.svg" alt="Parametric jig model"></td>
<td width="33%"><img src="04_schedule_critical_path/output/gantt_chart.png" alt="Gantt chart with critical path"></td>
<td width="33%"><img src="05_cost_control_evm/output/cost_s_curve.png" alt="Earned value S-curve"></td>
</tr>
<tr>
<td align="center">Parametric jig, 3-2-1 locating, 48 DIN 179 drill bushings</td>
<td align="center">Schedule baseline with critical path (red)</td>
<td align="center">Earned value at month 5: CPI and SPI below 1</td>
</tr>
</table>

## Results at a glance

<!-- RESULTS:START -->
| Result | Value |
|---|---|
| Budget at completion | €450,000 |
| Baseline duration | 37 weeks (2027-01-11 to 2027-09-24) |
| Tolerance stack-up, hole position ±0.10 mm | Worst case 0.162 mm (fails) · Cpk 1.13 → 1.65 after corrective action |
| Month 5: CPI / SPI | 0.92 / 0.94 |
| Month 5: estimate at completion | €490,810 (€40,810 over budget) |
| Supplier delay on critical path | 4 weeks → 2 weeks with option B (+€9,000) |
| Risk reserve (P80) | €63,000 at baseline → €38,000 at month 5 |
| Decision escalated to steering committee | Additional budget €24,810 |
| First article inspection scope | 154 characteristics, 102 key characteristics |
<!-- RESULTS:END -->

## The scenario

A client in Hamburg needs a jig that holds a 1,800 mm fuselage frame segment and guides 48 drilled holes to ±0.10 mm.
Design is done by an engineering team in Toulouse, machining by a supplier in Bremen.
At month 5 the machining supplier reports a 4-week capacity delay on the critical path and the design phase has overrun its cost.
This repository plans the project, analyses the jig, measures performance, prices the recovery options and reports to the steering committee in English and German.

## What each step proves

| Step | Folder | What it does | Tool | Key output |
|---|---|---|---|---|
| 1 | [`01_project_charter`](01_project_charter/project_charter.md) | Business case, SMART goals, goal conflict, stakeholders, RACI, DE/FR communication plan | — | Project charter |
| 2 | [`02_jig_design_cad`](02_jig_design_cad/jig_design.py) | Parametric jig: base plate, 3-2-1 locating scheme (datums A, B, C), adjustable pickups, drill plate with DIN 179 bushings | [CadQuery](https://github.com/CadQuery/cadquery) | STEP model, feature list with tolerances |
| 3 | [`03_tolerance_analysis`](03_tolerance_analysis/tolerance_stackup.py) | Hole position stack-up: worst case vs. RSS vs. Monte Carlo, Cpk before and after corrective action | numpy | [Chart](03_tolerance_analysis/output/tolerance_stackup.png) |
| 4 | [`04_schedule_critical_path`](04_schedule_critical_path/schedule.py) | Own critical path calculation (forward/backward pass, float), Microsoft Project export | [MPXJ](https://github.com/joniles/mpxj) | MS Project file, Gantt chart |
| 5 | [`05_cost_control_evm`](05_cost_control_evm/earned_value.py) | Earned value at month 5: CPI, SPI, EAC, TCPI, earned schedule; recovery options priced | pandas | S-curve, recovery options |
| 6 | [`06_risk_management`](06_risk_management/risk_analysis.py) | Risk register, 5×5 heat map, Monte Carlo P80 reserve, re-assessment at month 5 | numpy | [Heat map](06_risk_management/output/risk_heatmap.png) |
| 7 | [`07_quality_first_article_inspection`](07_quality_first_article_inspection/output/quality_plan.md) | AS9102 FAI characteristic list (Form 3 structure), measurement strategy, quality plan | — | 154 characteristics |
| 8 | [`08_status_reports`](08_status_reports/output) | Monthly status report with traffic lights and decisions, generated in [English](08_status_reports/output/status_report_month5_EN.md) and [German](08_status_reports/output/status_report_month5_DE.md) | — | Steering committee report |

All numbers come from one file: [`00_project_data/project_data.yaml`](00_project_data/project_data.yaml). Change a value, run the steps again, and every chart, file and report updates.

## IPMA ICB4 coverage

| Deliverable | Where | ICB4 competence element |
|---|---|---|
| Business case, goals, goal conflict | Step 1 | Strategy; Requirements and objectives |
| Project classification, scope in/out | Step 1 | Governance, structures and processes; Scope |
| Stakeholders, power/interest, RACI | Step 1 | Stakeholders; Power and interest; Organisation and information |
| DE/FR communication plan | Step 1 | Culture and values; Personal communication |
| Work breakdown, phases and gates | Steps 1, 4 | Scope; Project design |
| Critical path, Gantt, MS Project file | Step 4 | Time; Resources |
| Cost baseline, earned value | Step 5 | Finance; Plan and control |
| Supplier delay, priced recovery options | Steps 5, 8 | Procurement; Change and transformation |
| Risk register, Monte Carlo reserve | Step 6 | Risk and opportunity |
| FAI list, quality plan, standards | Steps 3, 7 | Quality; Compliance, standards and regulations |
| Status report with decisions | Step 8 | Plan and control; Results orientation |

## Run it yourself

Requires Python 3.12 and Java 17 (for MPXJ).

```bash
pip install -r requirements.txt
python run_all_steps.py
```

GitHub Actions runs the same command on every push; the badge above shows the result.

## Disclaimer

All companies, people (except the author), numbers and events are fictional. This is a self-directed portfolio project.
Standards (EN 9100, AS9102, DIN 179, ISO 286) are referenced by name; no standard text is reproduced.

**Author:** Ian Sony Cherian
