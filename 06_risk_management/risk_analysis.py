"""
Step 6: Risk management: register, heat map and Monte Carlo risk reserve.

Two points in time:
    Baseline   all 10 risks from project_data.yaml (project start)
    Month 5    risks re-assessed at the status date:
               - R01 occurred (supplier delay) -> now an issue, handled by recovery option B
               - R05, R07, R09 closed: their project phase is finished
               - R03 probability lowered: Step 3 showed the acclimatisation rule meets Cpk 1.33

Risk reserve = 80th percentile (P80) of simulated risk cost:
each risk either occurs (with its probability) or not, 20,000 simulated projects.

Decision check at month 5:
    forecast cost (EAC with option B, Step 5) + remaining risk reserve
    vs. approved budget + baseline risk reserve

Outputs (in ./output):
    risk_register.csv    register with expected value, score, rating, status
    risk_reserve.csv     P50 / P80 reserve, baseline and month 5
    risk_heatmap.png     5x5 heat map + Monte Carlo distribution
"""

from pathlib import Path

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
BAC = data["project"]["budget_at_completion_eur"]
reg = pd.DataFrame(data["risks"])

# ---------------------------------------------------------------- month-5 re-assessment
MONTH5 = {
    "R01": {"status": "Occurred: now issue, handled by recovery option B", "probability": 0.0},
    "R03": {"status": "Open: reduced by acclimatisation rule (Step 3)",   "probability": 0.05},
    "R05": {"status": "Closed: raw material delivered",                   "probability": 0.0},
    "R07": {"status": "Closed: stiffness verified before CDR",            "probability": 0.0},
    "R09": {"status": "Closed: design phase finished",                    "probability": 0.0},
}
reg["status_month5"] = [MONTH5.get(r, {}).get("status", "Open") for r in reg["id"]]
reg["probability_month5"] = [MONTH5.get(r, {}).get("probability", p)
                             for r, p in zip(reg["id"], reg["probability"])]

# ---------------------------------------------------------------- scoring (5 x 5)
P_BINS = [0.10, 0.20, 0.30, 0.40]           # probability -> 1..5
I_BINS = [5000, 10000, 20000, 30000]        # cost impact EUR -> 1..5
reg["p_score"] = np.digitize(reg["probability"], P_BINS, right=True) + 1
reg["i_score"] = np.digitize(reg["cost_impact_eur"], I_BINS, right=True) + 1
reg["risk_score"] = reg["p_score"] * reg["i_score"]
reg["rating"] = pd.cut(reg["risk_score"], [0, 5, 11, 25], labels=["Low", "Medium", "High"])
reg["expected_value_eur"] = reg["probability"] * reg["cost_impact_eur"]
reg["expected_value_month5_eur"] = reg["probability_month5"] * reg["cost_impact_eur"]
reg.sort_values("expected_value_eur", ascending=False).to_csv(OUT / "risk_register.csv", index=False)


# ---------------------------------------------------------------- Monte Carlo
def simulate(prob, impact, n=20_000, seed=7):
    rng = np.random.default_rng(seed)
    occurs = rng.random((n, len(prob))) < np.asarray(prob)
    return occurs @ np.asarray(impact, dtype=float)


sim_base = simulate(reg["probability"], reg["cost_impact_eur"])
sim_m5 = simulate(reg["probability_month5"], reg["cost_impact_eur"])

reserve = pd.DataFrame([
    {"point_in_time": "Baseline", "open_risks": int((reg["probability"] > 0).sum()),
     "expected_value_eur": reg["expected_value_eur"].sum(),
     "p50_eur": np.percentile(sim_base, 50), "p80_eur": np.percentile(sim_base, 80)},
    {"point_in_time": "Month 5", "open_risks": int((reg["probability_month5"] > 0).sum()),
     "expected_value_eur": reg["expected_value_month5_eur"].sum(),
     "p50_eur": np.percentile(sim_m5, 50), "p80_eur": np.percentile(sim_m5, 80)},
]).round(0)
reserve.to_csv(OUT / "risk_reserve.csv", index=False)
base_p80, m5_p80 = reserve["p80_eur"]

# Decision check with Step 5 forecast
opts = pd.read_csv(ROOT / "05_cost_control_evm" / "output" / "recovery_options.csv")
eac_rec = opts.loc[opts["recommended"], "eac_with_action_eur"].iloc[0]
approved = BAC + base_p80
needed = eac_rec + m5_p80

# ---------------------------------------------------------------- figure
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6), gridspec_kw={"width_ratios": [1, 1.15]})

colors = np.empty((5, 5, 3))
for p in range(1, 6):
    for i in range(1, 6):
        s = p * i
        colors[p - 1, i - 1] = (0.80, 0.27, 0.22) if s >= 12 else \
                               (0.96, 0.72, 0.26) if s >= 6 else (0.46, 0.73, 0.45)
ax1.imshow(colors, origin="lower", extent=(0.5, 5.5, 0.5, 5.5))
for k in np.arange(1.5, 5.5):                                 # white cell borders
    ax1.axhline(k, color="white", lw=2)
    ax1.axvline(k, color="white", lw=2)
for (p, i), grp in reg.groupby(["p_score", "i_score"]):
    ax1.text(i, p, "\n".join(grp["id"]), ha="center", va="center", fontsize=9, fontweight="bold")
ax1.set_xticks(range(1, 6))
ax1.set_xticklabels(["<=5k", "<=10k", "<=20k", "<=30k", ">30k"])
ax1.set_yticks(range(1, 6))
ax1.set_yticklabels(["<=10%", "<=20%", "<=30%", "<=40%", ">40%"])
ax1.set_xlabel("Cost impact (EUR)")
ax1.set_ylabel("Probability")
ax1.set_title("Risk heat map at baseline (10 risks)")

bins = np.arange(0, max(sim_base.max(), sim_m5.max()) + 5000, 5000)
ax2.hist(sim_base / 1000, bins=bins / 1000, color="#555555", histtype="step", lw=2,
         label=f"Baseline: P80 reserve EUR {base_p80/1000:,.0f}k")
ax2.hist(sim_m5 / 1000, bins=bins / 1000, color="#2e6db4", alpha=0.6,
         label=f"Month 5 (re-assessed): P80 reserve EUR {m5_p80/1000:,.0f}k")
for v, c in [(base_p80, "#555555"), (m5_p80, "#2e6db4")]:
    ax2.axvline(v / 1000, color=c, ls="--", lw=1.5)
ax2.set_xlabel("Total risk cost in one simulated project (EUR thousand)")
ax2.set_ylabel("Simulated projects (of 20,000)")
ax2.set_title("Monte Carlo risk cost: reserve needed")
ax2.legend(fontsize=9, frameon=False)

fig.tight_layout()
fig.savefig(OUT / "risk_heatmap.png", dpi=130)

# ---------------------------------------------------------------- report
print("Top 3 risks by expected value (baseline):")
for r in reg.sort_values("expected_value_eur", ascending=False).head(3).itertuples():
    print(f"  {r.id} {r.title}: {r.probability:.0%} x EUR {r.cost_impact_eur:,.0f} "
          f"= EUR {r.expected_value_eur:,.0f} ({r.rating})")
print(reserve.to_string(index=False))
print(f"Baseline P80 reserve = {base_p80 / BAC:.1%} of BAC (limit 15%)")
print(f"Month 5: approved budget + reserve EUR {approved:,.0f} | "
      f"forecast (EAC option B) + remaining reserve EUR {needed:,.0f} -> "
      f"{'covered' if needed <= approved else 'NOT covered, escalate to steering committee'} "
      f"(margin EUR {approved - needed:,.0f})")
