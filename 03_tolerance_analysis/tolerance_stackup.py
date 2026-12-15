"""
Step 3: Tolerance stack-up for the drilled hole position.

Question: Will every drilled hole land within the required position
tolerance (+/-0.10 mm, from project_data.yaml) relative to the part datums?

Chain (Y direction, worst hole = farthest from the end stop, datum C):
    locating pin position -> pin diameter -> pickup / drill plate alignment
    -> bushing bore position -> bushing concentricity -> drill clearance in bushing
    -> drill wander -> laser tracker uncertainty -> thermal mismatch jig/part

Three methods, compared:
    Worst case   : sum of all tolerances (every part at its limit at once)
    RSS          : root sum of squares (statistical, independent contributors)
    Monte Carlo  : 200,000 simulated jigs and holes

Two cases:
    Baseline     : 1.0 K temperature difference between jig and frame
    After action : 0.3 K, frame and jig acclimatised together for 4 h

Capability target: Cpk >= 1.33.

Jig tolerances come from Step 2 (jig_features.csv).
Process tolerances are stated assumptions, marked as such below.

Outputs (in ./output):
    tolerance_stackup.png       distribution + contributor ranking
    tolerance_stackup.csv       results per case (worst case, RSS, Monte Carlo, Cpk)
    tolerance_contributors.csv  contributor list with variance share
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
LIMIT = data["requirements"]["hole_position_tolerance_mm"]          # +/-0.10 mm

features = pd.read_csv(ROOT / "02_jig_design_cad" / "output" / "jig_features.csv")


def jig_tol(type_prefix):
    """Position tolerance of a jig feature type, taken from Step 2."""
    return features.loc[features["type"].str.startswith(type_prefix),
                        "position_tolerance_mm"].max()


# Distance of the worst hole from the end stop (datum C), for thermal effect
bushings = features[features["type"].str.startswith("drill bushing")]
stop_x = features.loc[features["type"].str.startswith("end stop"), "x_mm"].iloc[0]
worst_distance = (bushings["x_mm"] - stop_x).abs().max()

ALU_CTE = 23e-6          # 1/K, aluminium (jig and part)

# Two cases: baseline, and after corrective action
# (jig and frame acclimatised together for 4 h before drilling).
CASES = {"Baseline (1.0 K jig/part difference)": 1.0,
         "After action (0.3 K, 4 h acclimatisation)": 0.3}


def contributor_table(delta_t):
    # name, +/- tolerance (mm), distribution, source
    rows = [
        ("Locating pin position in base plate",  jig_tol("locating pin"),      "normal",  "Step 2 jig design"),
        # h6 for 12 mm: 0.011 mm diameter range -> 0.0055 radius range -> +/-0.00275 about the mean
        ("Pin radius variation, 12 h6",          0.011 / 4,                    "uniform", "ISO 286 h6"),
        ("Pickup / drill plate alignment",       jig_tol("adjustable pickup"), "normal",  "Step 2 jig design"),
        ("Bushing bore position in drill plate", jig_tol("drill bushing"),     "normal",  "Step 2 jig design"),
        ("Bushing concentricity bore to OD",     0.005,                        "normal",  "assumption"),
        ("Drill clearance in bushing bore F7",   0.020,                        "uniform", "assumption"),
        ("Drill wander at hole exit",            0.030,                        "normal",  "assumption"),
        ("Laser tracker measurement uncertainty", 0.015,                       "normal",  "assumption"),
        (f"Thermal mismatch jig/part at {worst_distance:.0f} mm",
         ALU_CTE * delta_t * worst_distance,                                    "uniform", "assumption"),
    ]
    df = pd.DataFrame(rows, columns=["contributor", "tol_mm", "distribution", "source"])
    var = np.where(df["distribution"] == "normal", (df["tol_mm"] / 3) ** 2, df["tol_mm"] ** 2 / 3)
    df["variance_share_pct"] = 100 * var / var.sum()
    return df


def simulate(df, n=200_000, seed=42):
    rng = np.random.default_rng(seed)
    s = np.zeros(n)
    for _, c in df.iterrows():
        if c["distribution"] == "normal":        # tolerance = 3 sigma
            s += rng.normal(0, c["tol_mm"] / 3, n)
        else:                                     # uniform over +/- tolerance
            s += rng.uniform(-c["tol_mm"], c["tol_mm"], n)
    return s


rows, sims, tables = [], {}, {}
for case, dt in CASES.items():
    df = contributor_table(dt)
    s = simulate(df)
    wc, rss = df["tol_mm"].sum(), np.sqrt((df["tol_mm"] ** 2).sum())
    mc = np.percentile(np.abs(s), 99.73)
    cpk = LIMIT / (3 * s.std())
    ppm = (np.abs(s) > LIMIT).mean() * 1e6
    rows.append({"case": case, "worst_case_mm": wc, "rss_mm": rss, "monte_carlo_99.73_mm": mc,
                 "cpk": cpk, "out_of_tolerance_ppm": ppm, "limit_mm": LIMIT,
                 "worst_case_pass": wc <= LIMIT, "statistical_pass": mc <= LIMIT,
                 "cpk_target_met": cpk >= 1.33})
    sims[case], tables[case] = s, df.sort_values("variance_share_pct", ascending=False)

results = pd.DataFrame(rows)
results.round(4).to_csv(OUT / "tolerance_stackup.csv", index=False)
tables[list(CASES)[0]].round(4).to_csv(OUT / "tolerance_contributors.csv", index=False)

# ---------------------------------------------------------------- figure
base_case, after_case = list(CASES)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6), gridspec_kw={"width_ratios": [1.1, 1]})

bins = np.linspace(-0.16, 0.16, 140)
for case, col in [(base_case, "#9aa9bd"), (after_case, "#2e6db4")]:
    r = results.set_index("case").loc[case]
    ax1.hist(sims[case], bins=bins, color=col, alpha=0.75,
             label=f"{case}: Cpk {r['cpk']:.2f}, {max(r['out_of_tolerance_ppm'], 0):.0f} ppm out of tolerance")
r0 = results.iloc[0]
for x, label, col in [(LIMIT, f"Requirement +/-{LIMIT} mm", "#c0392b"),
                      (r0["worst_case_mm"], f"Worst case +/-{r0['worst_case_mm']:.3f} (baseline)", "#555555")]:
    ax1.axvline(x, color=col, lw=1.8, ls="--", label=label)
    ax1.axvline(-x, color=col, lw=1.8, ls="--")
ax1.set_title("Drilled hole position deviation, Monte Carlo n=200,000")
ax1.set_xlabel("Deviation from nominal (mm)")
ax1.set_ylabel("Count")
ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, fontsize=8, frameon=False)

t = tables[base_case]
ax2.barh(t["contributor"], t["variance_share_pct"], color="#2e6db4")
ax2.invert_yaxis()
ax2.set_xlabel("Share of total variation, baseline (%)")
ax2.set_title("What drives the hole position")
for y, v in enumerate(t["variance_share_pct"]):
    ax2.text(v + 0.5, y, f"{v:.0f}%", va="center", fontsize=8)
ax2.tick_params(axis="y", labelsize=8)

fig.tight_layout()
fig.savefig(OUT / "tolerance_stackup.png", dpi=130)

# ---------------------------------------------------------------- report
print(f"Requirement: +/-{LIMIT} mm, capability target Cpk >= 1.33")
cols = ["case", "worst_case_mm", "rss_mm", "monte_carlo_99.73_mm", "cpk", "out_of_tolerance_ppm"]
print(results[cols].round(3).to_string(index=False))
top = tables[base_case].iloc[0]
print(f"Largest contributor (baseline): {top['contributor']} ({top['variance_share_pct']:.0f}%)")
b, a = results.iloc[0], results.iloc[1]
print(f"Decision: worst case fails ({b['worst_case_mm']:.3f} mm), so jig tolerances alone cannot "
      f"guarantee the hole. Baseline Cpk {b['cpk']:.2f} misses 1.33. "
      f"Acclimatising jig and frame for 4 h raises Cpk to {a['cpk']:.2f}"
      f" -> {'target met' if a['cpk_target_met'] else 'target still missed'}. "
      "Rule added to the jig user manual and to risk R03.")
