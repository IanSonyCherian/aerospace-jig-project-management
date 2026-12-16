"""
Runs Steps 2 to 8 in order and refreshes the results table in README.md.

    python run_all_steps.py

Every output is rebuilt from 00_project_data/project_data.yaml.
GitHub Actions runs this file on every push (.github/workflows/run_all_steps.yml).
"""

from pathlib import Path
import subprocess
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parent

STEPS = [
    "02_jig_design_cad/jig_design.py",
    "03_tolerance_analysis/tolerance_stackup.py",
    "04_schedule_critical_path/schedule.py",
    "05_cost_control_evm/earned_value.py",
    "06_risk_management/risk_analysis.py",
    "07_quality_first_article_inspection/fai_characteristics.py",
    "08_status_reports/status_report.py",
]

for step in STEPS:
    print(f"\n=== {step} ===", flush=True)
    subprocess.run([sys.executable, str(ROOT / step)], check=True)


# ---------------------------------------------------------------- README results table
def out(folder, name):
    return pd.read_csv(ROOT / folder / "output" / name)


evm = out("05_cost_control_evm", "earned_value_month5.csv").set_index("metric")["value"]
opts = out("05_cost_control_evm", "recovery_options.csv")
rec = opts[opts["recommended"]].iloc[0]
stack = out("03_tolerance_analysis", "tolerance_stackup.csv")
reserve = out("06_risk_management", "risk_reserve.csv").set_index("point_in_time")
sched = out("04_schedule_critical_path", "schedule_dates.csv")
fai = out("07_quality_first_article_inspection", "fai_form3_characteristics.csv")

bac = float(evm["Budget at completion (BAC)"])
eac = float(evm["Estimate at completion (EAC = BAC / CPI)"])
gap = rec["eac_with_action_eur"] + reserve.loc["Month 5", "p80_eur"] - (bac + reserve.loc["Baseline", "p80_eur"])

rows = [
    ("Budget at completion", f"€{bac:,.0f}"),
    ("Baseline duration", f"{int(sched['early_finish_week'].max())} weeks "
                          f"({sched['start_date'].min()} to {sched['finish_date'].max()})"),
    ("Tolerance stack-up, hole position ±0.10 mm",
     f"Worst case {stack['worst_case_mm'].iloc[0]:.3f} mm (fails) · "
     f"Cpk {stack['cpk'].iloc[0]:.2f} → {stack['cpk'].iloc[1]:.2f} after corrective action"),
    ("Month 5: CPI / SPI", f"{float(evm['Cost performance index (CPI)']):.2f} / "
                           f"{float(evm['Schedule performance index (SPI)']):.2f}"),
    ("Month 5: estimate at completion", f"€{eac:,.0f} (€{eac - bac:,.0f} over budget)"),
    ("Supplier delay on critical path", f"{int(evm['Forecast machining delay (supplier)'])} weeks → "
                                        f"{int(rec['remaining_delay_weeks'])} weeks with option {rec['option']} "
                                        f"(+€{rec['extra_cost_eur']:,.0f})"),
    ("Risk reserve (P80)", f"€{reserve.loc['Baseline', 'p80_eur']:,.0f} at baseline → "
                           f"€{reserve.loc['Month 5', 'p80_eur']:,.0f} at month 5"),
    ("Decision escalated to steering committee", f"Additional budget €{gap:,.0f}"),
    ("First article inspection scope", f"{len(fai)} characteristics, "
                                       f"{(fai['key_characteristic'] == 'KC').sum()} key characteristics"),
]
table = "| Result | Value |\n|---|---|\n" + "\n".join(f"| {a} | {b} |" for a, b in rows)

readme = ROOT / "README.md"
text = readme.read_text()
start, end = "<!-- RESULTS:START -->", "<!-- RESULTS:END -->"
if start in text and end in text:
    before, rest = text.split(start, 1)
    _, after = rest.split(end, 1)
    readme.write_text(f"{before}{start}\n{table}\n{end}{after}")
    print("\nREADME results table updated.")
print("All steps completed.")
