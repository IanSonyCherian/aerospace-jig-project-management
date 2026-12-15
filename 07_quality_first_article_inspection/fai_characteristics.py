"""
Step 7: Quality plan and first article inspection (FAI) characteristic list.

1. Reads every jig feature from Step 2 (jig_features.csv).
2. Builds the characteristic accountability list in the structure of
   AS9102 Form 3: one numbered line per characteristic, with requirement,
   tolerance, measuring method, key characteristic flag and an empty result column
   (to be filled at FAI in week 34).
3. Adds the product characteristics: the 48 drilled holes on the first frame.
4. Writes the quality plan, pulling the Cpk result from Step 3.

Outputs (in ./output):
    fai_form3_characteristics.csv   numbered characteristic list (AS9102 Form 3 structure)
    quality_plan.md                 quality plan for the jig
"""

from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

data = yaml.safe_load(open(ROOT / "00_project_data" / "project_data.yaml"))
req = data["requirements"]
feat = pd.read_csv(ROOT / "02_jig_design_cad" / "output" / "jig_features.csv")
stack = pd.read_csv(ROOT / "03_tolerance_analysis" / "output" / "tolerance_stackup.csv")
sched = pd.read_csv(ROOT / "04_schedule_critical_path" / "output" / "schedule_dates.csv")

# Measurement strategy: the measuring uncertainty must be small against the tolerance.
# Laser tracker over the full jig length: about +/-0.015 mm (Step 3 assumption), too large
# for jig details with +/-0.01 to 0.02 mm. Those are measured on a CMM at component level.
CMM = "CMM (component, before assembly)"
TRACKER_SHORT = "Laser tracker, short range (U <= 0.010 mm)"
TRACKER = "Laser tracker / CMM"
rows = []


def add(ref, characteristic, nominal, tol, method, key=False):
    rows.append({
        "char_no": len(rows) + 1,
        "reference_location": ref,
        "characteristic": characteristic,
        "nominal": nominal,
        "tolerance_mm": tol,
        "measuring_method": method,
        "key_characteristic": "KC" if key else "",
        "result": "",                     # filled at FAI
        "conforming": "",                 # yes / no at FAI
        "nonconformance_no": "",
    })


# ---------------------------------------------------------------- jig characteristics
for f in feat.itertuples():
    xyz = f"X{f.x_mm:.1f} Y{f.y_mm:.1f} Z{f.z_mm:.1f}"
    t = f.type
    if t.startswith("rest pad"):
        add(f.feature_id, "Rest pad height (datum A)", f"Z{f.z_mm:.2f}",
            f.position_tolerance_mm, CMM, key=True)
    elif t.startswith("locating pin"):
        add(f.feature_id, "Locating pin position (datum B)", xyz, f.position_tolerance_mm, CMM, key=True)
        add(f.feature_id, "Locating pin diameter 12 h6", "12.000", "0/-0.011", "Outside micrometer")
    elif t.startswith("end stop"):
        add(f.feature_id, "End stop face position (datum C)", xyz, f.position_tolerance_mm, CMM, key=True)
    elif t.startswith("adjustable pickup"):
        add(f.feature_id, "Pickup alignment after setting", xyz, f.position_tolerance_mm, TRACKER_SHORT)
    elif t.startswith("drill bushing"):
        add(f.feature_id, "Drill bushing bore position (DIN 179)", xyz, f.position_tolerance_mm,
            CMM, key=True)
        add(f.feature_id, "Drill bushing bore diameter 4.8 F7", "4.800", "+0.010/+0.022", "Bore gauge")

n_jig = len(rows)

# ---------------------------------------------------------------- product: first frame
bushings = feat[feat["type"].str.startswith("drill bushing")]
for f in bushings.itertuples():
    add(f"Frame hole {f.feature_id[1:]}", "Drilled hole position on first frame",
        f"X{f.x_mm:.1f} Y{f.y_mm:.1f}", req["hole_position_tolerance_mm"], TRACKER, key=True)

form3 = pd.DataFrame(rows)
form3.to_csv(OUT / "fai_form3_characteristics.csv", index=False)

# ---------------------------------------------------------------- quality plan
fai_date = sched.loc[sched["id"] == "M05", "finish_date"].iloc[0]
base = stack.iloc[0]
after = stack.iloc[1]
n_kc = (form3["key_characteristic"] == "KC").sum()
methods = form3["measuring_method"].value_counts()

plan = f"""# Quality Plan: {data['project']['name']}

Project {data['project']['id']}. Generated from project data by `fai_characteristics.py`.
All data fictional.

## 1. Standards applied

| Standard | Use in this project |
|---|---|
| EN 9100 clause 8.5.1 (control of production) | Jig is production equipment: validated before use, controlled during use |
| EN 9100 clause 8.5.1.3 (production process verification) | First article inspection of jig and first frame |
| AS9102 | FAI documentation: characteristic accountability (Form 3 structure) |
| DIN 179 | Drill bushings (headless, press-fit) |
| ISO 286 | Fits: locating pins 12 h6, bushing bores 4.8 F7 |

## 2. First article inspection

- **Planned FAI date:** {fai_date} (milestone M05)
- **Characteristics:** {len(form3)} in total: {n_jig} on the jig, {len(form3) - n_jig} on the first frame
- **Key characteristics (KC):** {n_kc}. Every KC must conform; no deviation permits on KCs
- **Measuring methods:** {", ".join(f"{m} ({c})" for m, c in methods.items())}
- **Characteristic list:** [`fai_form3_characteristics.csv`](fai_form3_characteristics.csv)

**Acceptance:** all characteristics conforming, zero major non-conformances (project goal G4).
Any non-conformance gets a number in the list and is dispositioned before customer trial.

## 3. Measurement strategy

| Characteristic group | Tolerance | Method | Reason |
|---|---|---|---|
| Rest pads, pins, end stop, bushing bores | +/-0.01 to 0.02 mm | CMM at component level, before assembly | Laser tracker uncertainty over the full jig (about +/-0.015 mm) is too large for these tolerances |
| Pickup alignment | +/-0.02 mm | Laser tracker, short range | Can only be measured after assembly; short range keeps uncertainty at or below 0.010 mm |
| Drilled holes on first frame | +/-{req['hole_position_tolerance_mm']} mm | Laser tracker or CMM | Uncertainty well below the tolerance |

## 4. Process capability (from Step 3 tolerance analysis)

| Case | Cpk | Target |
|---|---|---|
| {base['case']} | {base['cpk']:.2f} | 1.33 |
| {after['case']} | {after['cpk']:.2f} | 1.33 |

**Rule for the user manual:** jig and frame are acclimatised together for 4 h before drilling.
Without this rule the hole position process misses the capability target.

## 5. Jig control during use

| Control | Rule |
|---|---|
| Periodic re-inspection | Every 12 months with laser tracker, all KC characteristics |
| Event re-inspection | After any collision, repair or relocation of the jig |
| Identification | Jig ID plate with project ID, serial number and next inspection date |
| Configuration control | STEP model and characteristic list under revision control (this repository) |
| Changes | Every change via the change control board, then partial re-inspection |
"""
(OUT / "quality_plan.md").write_text(plan)

# ---------------------------------------------------------------- report
print(f"FAI characteristic list: {len(form3)} characteristics "
      f"({n_jig} jig, {len(form3) - n_jig} first frame), {n_kc} key characteristics")
print("Measuring methods:", {m: int(c) for m, c in methods.items()})
print(f"FAI planned: {fai_date} (M05)")
print("Outputs:", ", ".join(p.name for p in sorted(OUT.iterdir())))
