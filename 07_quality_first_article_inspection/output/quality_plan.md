# Quality Plan: Assembly and drilling jig for a fuselage frame segment

Project JIG-2027-001. Generated from project data by `fai_characteristics.py`.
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

- **Planned FAI date:** 2027-09-03 (milestone M05)
- **Characteristics:** 154 in total: 106 on the jig, 48 on the first frame
- **Key characteristics (KC):** 102. Every KC must conform; no deviation permits on KCs
- **Measuring methods:** CMM (component, before assembly) (54), Bore gauge (48), Laser tracker / CMM (48), Outside micrometer (2), Laser tracker, short range (U <= 0.010 mm) (2)
- **Characteristic list:** [`fai_form3_characteristics.csv`](fai_form3_characteristics.csv)

**Acceptance:** all characteristics conforming, zero major non-conformances (project goal G4).
Any non-conformance gets a number in the list and is dispositioned before customer trial.

## 3. Measurement strategy

| Characteristic group | Tolerance | Method | Reason |
|---|---|---|---|
| Rest pads, pins, end stop, bushing bores | +/-0.01 to 0.02 mm | CMM at component level, before assembly | Laser tracker uncertainty over the full jig (about +/-0.015 mm) is too large for these tolerances |
| Pickup alignment | +/-0.02 mm | Laser tracker, short range | Can only be measured after assembly; short range keeps uncertainty at or below 0.010 mm |
| Drilled holes on first frame | +/-0.1 mm | Laser tracker or CMM | Uncertainty well below the tolerance |

## 4. Process capability (from Step 3 tolerance analysis)

| Case | Cpk | Target |
|---|---|---|
| Baseline (1.0 K jig/part difference) | 1.13 | 1.33 |
| After action (0.3 K, 4 h acclimatisation) | 1.65 | 1.33 |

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
