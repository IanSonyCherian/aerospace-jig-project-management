"""
Step 5: Cost control with Earned Value Management (EVM) at the month-5 status date.

Inputs:
    project_data.yaml             budget, task costs, month-5 progress and actual costs
    schedule_dates.csv (Step 4)   planned start and finish week of every task

Method:
    PV  Planned value   budgeted cost of work scheduled up to the status date
    EV  Earned value    budgeted cost of work actually done (% complete x task budget)
    AC  Actual cost     what the work done really cost
    CPI = EV / AC       cost efficiency (< 1 = over budget)
    SPI = EV / PV       schedule efficiency (< 1 = behind schedule)
    EAC = BAC / CPI     forecast total cost if the current cost efficiency continues
    TCPI = (BAC - EV) / (BAC - AC)   cost efficiency needed on remaining work to hit BAC
    Earned schedule: the week in which PV equalled today's EV -> schedule delay in weeks

Level-of-effort cost (project management) is spread evenly; its EV equals its PV.
The PV curve is exact. EV and AC history before the status date is drawn by scaling
the PV curve to the status-date values (only the status-date values are measured).

Outputs (in ./output):
    earned_value_month5.csv     all EVM figures at the status date
    recovery_options.csv        corrective action options, priced
    cost_s_curve.png            PV / EV / AC S-curve with forecast
"""

from pathlib import Path
import datetime as dt

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

data = yaml.safe_load(open(ROOT / "00_project_data" / "project_data.yaml"))
sched = pd.read_csv(ROOT / "04_schedule_critical_path" / "output" / "schedule_dates.csv")
status = data["status_month5"]

BAC = data["project"]["budget_at_completion_eur"]
START = data["project"]["start_date"]
if isinstance(START, str):
    START = dt.date.fromisoformat(START)
END_WEEK = int(sched["early_finish_week"].max())
SW = status["status_week"]                                   # status week (21)
LOE = data["level_of_effort"]
LOE_BUDGET = sum(l["cost_eur"] for l in LOE)


def week_end_date(week):
    return START + dt.timedelta(weeks=week) - dt.timedelta(days=3)


# ---------------------------------------------------------------- planned value curve
weeks = np.arange(0, END_WEEK + 1)
pv_curve = np.zeros(len(weeks))
for t in sched.itertuples():
    if t.duration_weeks == 0:
        continue
    for w in range(1, END_WEEK + 1):                         # cost accrues evenly per week
        done = np.clip(w - t.early_start_week, 0, t.duration_weeks) / t.duration_weeks
        pv_curve[w] += t.cost_eur * done
pv_curve += LOE_BUDGET * weeks / END_WEEK
assert abs(pv_curve[-1] - BAC) < 1, "PV at completion must equal BAC"

# ---------------------------------------------------------------- values at status date
PV = pv_curve[SW]
task_budget = sched.set_index("id")["cost_eur"]
ev_tasks = sum(task_budget[tid] * pct / 100 for tid, pct in status["percent_complete"].items())
ev_loe = LOE_BUDGET * SW / END_WEEK
EV = ev_tasks + ev_loe
AC = sum(status["actual_cost_eur"].values())

CV, SV = EV - AC, EV - PV
CPI, SPI = EV / AC, EV / PV
EAC = BAC / CPI
ETC, VAC = EAC - AC, BAC - EAC
TCPI = (BAC - EV) / (BAC - AC)

# Earned schedule: the time at which the PV curve reached today's EV
ES = float(np.interp(EV, pv_curve, weeks))
schedule_delay_weeks = SW - ES

evm = pd.DataFrame([
    ("Status week", SW, ""),
    ("Status date", status["status_date"], ""),
    ("Budget at completion (BAC)", BAC, "EUR"),
    ("Planned value (PV)", PV, "EUR"),
    ("Earned value (EV)", EV, "EUR"),
    ("Actual cost (AC)", AC, "EUR"),
    ("Cost variance (CV = EV - AC)", CV, "EUR"),
    ("Schedule variance (SV = EV - PV)", SV, "EUR"),
    ("Cost performance index (CPI)", CPI, ""),
    ("Schedule performance index (SPI)", SPI, ""),
    ("Estimate at completion (EAC = BAC / CPI)", EAC, "EUR"),
    ("Estimate to complete (ETC)", ETC, "EUR"),
    ("Variance at completion (VAC)", VAC, "EUR"),
    ("To-complete performance index (TCPI)", TCPI, ""),
    ("Earned schedule (week)", ES, "week"),
    ("Schedule delay from EVM", schedule_delay_weeks, "weeks"),
    ("Forecast machining delay (supplier)", status["forecast_delay_weeks"], "weeks"),
], columns=["metric", "value", "unit"])
evm.to_csv(OUT / "earned_value_month5.csv", index=False)

# ---------------------------------------------------------------- recovery options
delay = status["forecast_delay_weeks"]
opts = []
for o in status["corrective_action_options"]:
    remaining_delay = delay - o["weeks_recovered"]
    opts.append({
        "option": o["id"], "action": o["name"],
        "extra_cost_eur": o["extra_cost_eur"],
        "weeks_recovered": o["weeks_recovered"],
        "remaining_delay_weeks": remaining_delay,
        "new_end_date": week_end_date(END_WEEK + remaining_delay).isoformat(),
        "eac_with_action_eur": round(EAC + o["extra_cost_eur"]),
        "cost_per_week_recovered_eur": (round(o["extra_cost_eur"] / o["weeks_recovered"])
                                        if o["weeks_recovered"] else None),
        "recommended": o["id"] == status["recommended_option"],
    })
options = pd.DataFrame(opts)
options.to_csv(OUT / "recovery_options.csv", index=False)
rec = options[options["recommended"]].iloc[0]

# ---------------------------------------------------------------- S-curve
k = 1000
hist = weeks[weeks <= SW]
ev_hist = pv_curve[: SW + 1] * EV / PV
ac_hist = pv_curve[: SW + 1] * AC / PV

new_end = END_WEEK + int(rec["remaining_delay_weeks"])
fc_weeks = np.array([SW, new_end])
fc_cost = np.array([AC, rec["eac_with_action_eur"]])

fig, ax = plt.subplots(figsize=(12, 6.5))
ax.plot(weeks, pv_curve / k, color="#2e6db4", lw=2.2, label="Planned value (PV), baseline")
ax.plot(hist, ev_hist / k, color="#27ae60", lw=2.2, label="Earned value (EV)")
ax.plot(hist, ac_hist / k, color="#c0392b", lw=2.2, label="Actual cost (AC)")
ax.plot(fc_weeks, fc_cost / k, color="#c0392b", lw=1.6, ls="--",
        label=f"Forecast with option {rec['option']} (EAC EUR {rec['eac_with_action_eur']/k:,.0f}k)")
ax.axhline(BAC / k, color="#555555", lw=1, ls=":", label=f"BAC EUR {BAC/k:,.0f}k")
ax.axvline(SW, color="#999999", lw=1)
ax.text(SW + 0.3, 20, f"Status: week {SW}\n{status['status_date']}", fontsize=9, color="#555555")

ax.annotate(f"CPI {CPI:.2f}\nSPI {SPI:.2f}", xy=(SW, AC / k), xytext=(SW - 9, AC / k + 70),
            fontsize=10, arrowprops=dict(arrowstyle="->", color="#555555"))
ax.set_xlabel("Project week")
ax.set_ylabel("Cumulative cost (EUR thousand)")
ax.set_xlim(0, new_end + 1)
ax.set_ylim(0, max(rec["eac_with_action_eur"], BAC) / k * 1.1)
ax.set_title(f"{data['project']['id']}: cost S-curve at month 5 "
             f"(EAC EUR {EAC/k:,.0f}k vs. BAC EUR {BAC/k:,.0f}k)")
ax.grid(color="#eeeeee")
ax.legend(loc="lower right", fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(OUT / "cost_s_curve.png", dpi=130)

# ---------------------------------------------------------------- report
print(f"Status week {SW} ({status['status_date']}), BAC EUR {BAC:,.0f}")
print(f"PV EUR {PV:,.0f} | EV EUR {EV:,.0f} | AC EUR {AC:,.0f}")
print(f"CV EUR {CV:,.0f} | SV EUR {SV:,.0f}")
print(f"CPI {CPI:.3f} | SPI {SPI:.3f} | TCPI {TCPI:.3f}")
print(f"EAC EUR {EAC:,.0f} | VAC EUR {VAC:,.0f}")
print(f"Earned schedule: week {ES:.1f} -> {schedule_delay_weeks:.1f} weeks behind; "
      f"supplier forecast adds {delay} weeks on the critical path")
print("Recovery options:")
for o in options.itertuples():
    cpw = f"EUR {o.cost_per_week_recovered_eur:,.0f}/week" if pd.notna(o.cost_per_week_recovered_eur) else "no recovery"
    flag = "  <- recommended" if o.recommended else ""
    print(f"  {o.option}: {o.action}: +EUR {o.extra_cost_eur:,.0f}, recovers {o.weeks_recovered} wk "
          f"({cpw}), end {o.new_end_date}{flag}")
