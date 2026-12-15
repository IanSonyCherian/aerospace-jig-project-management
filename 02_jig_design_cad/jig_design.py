"""
Step 2: Parametric assembly and drilling jig for a fuselage frame segment.

Tooling concept
---------------
- Base plate carries everything.
- 3-2-1 locating principle:
    3 rest pads     -> datum A (primary plane, 3 points)
    2 side locators -> datum B (secondary, 2 points: locating pins)
    1 end stop      -> datum C (tertiary, 1 point)
- 2 adjustable pickups (one at each end) carry the drill plate.
- Drill plate with drill bushings to DIN 179 (headless, press-fit).
- 4 lifting points for crane handling.

All dimensions in mm. Change any parameter below and rerun:
the STEP model, the SVG view and the feature list update automatically.

Outputs (in ./output):
    jig_model.step     3D model, neutral CAD exchange format (STEP)
    jig_drawing.svg    isometric view for the README
    jig_features.csv   locating and drilling features with tolerances
                       (read by Step 3 tolerance analysis and Step 7 FAI)
"""

from pathlib import Path
import csv

import cadquery as cq
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

data = yaml.safe_load(open(ROOT / "00_project_data" / "project_data.yaml"))
req = data["requirements"]

# ---------------------------------------------------------------- parameters
FRAME_LENGTH = req["frame_segment_length_mm"]      # 1800, from project data
HOLES = req["drilled_holes_per_frame"]             # 48, from project data
HOLE_TOL = req["hole_position_tolerance_mm"]       # +/-0.10, from project data

BASE_L, BASE_W, BASE_T = FRAME_LENGTH + 400, 600, 40   # base plate (aluminium tooling plate)

PAD_SIZE, PAD_H = 60, 20                  # rest pads, datum A
PIN_D, PIN_H = 12, 40                     # side locating pins, datum B (fit 12 h6)
STOP_L, STOP_W, STOP_H = 40, 80, 60       # end stop, datum C

PICKUP_L, PICKUP_W, PICKUP_H = 120, 160, 300   # adjustable pickups
DRILLPLATE_W, DRILLPLATE_T = 200, 25            # drill plate (length = frame length)

BUSH_OD, BUSH_ID = 8.0, 4.8               # DIN 179 drill bushing, bore for 4.8 mm holes
BUSH_ROWS = 2
BUSH_PITCH = 70

LIFT_D, LIFT_H = 30, 30                   # lifting points

# Positional tolerances of the jig features (used in Steps 3 and 7)
TOL_PIN_POS = 0.010        # locating pin position in base plate
TOL_PAD_HEIGHT = 0.010     # rest pad height (datum A flatness)
TOL_BUSH_POS = 0.020       # bushing bore position in drill plate
TOL_PICKUP_ALIGN = 0.020   # drill plate alignment after laser tracker setting

# ---------------------------------------------------------------- geometry
features = []   # rows for jig_features.csv


def add_feature(fid, ftype, x, y, z, size, tol, datum, standard=""):
    features.append({
        "feature_id": fid, "type": ftype,
        "x_mm": round(x, 2), "y_mm": round(y, 2), "z_mm": round(z, 2),
        "nominal_size_mm": size, "position_tolerance_mm": tol,
        "datum_reference": datum, "standard": standard,
    })


# Base plate, origin at its top-left corner of the top face
base = cq.Workplane("XY").box(BASE_L, BASE_W, BASE_T, centered=(False, False, False)) \
         .translate((0, 0, -BASE_T))
jig = base

# 3 rest pads (datum A): two near the left end, one near the right end
x0 = (BASE_L - FRAME_LENGTH) / 2
pad_xy = [(x0 + 150, 150), (x0 + 150, BASE_W - 150), (x0 + FRAME_LENGTH - 150, BASE_W / 2)]
for i, (x, y) in enumerate(pad_xy, 1):
    pad = cq.Workplane("XY").box(PAD_SIZE, PAD_SIZE, PAD_H).translate((x, y, PAD_H / 2))
    jig = jig.union(pad)
    add_feature(f"A{i}", "rest pad (datum A)", x, y, PAD_H, PAD_SIZE, TOL_PAD_HEIGHT, "-")

# 2 side locating pins (datum B), along the front edge of the frame
pin_y = 80
for i, x in enumerate([x0 + 300, x0 + FRAME_LENGTH - 300], 1):
    pin = cq.Workplane("XY").circle(PIN_D / 2).extrude(PIN_H).translate((x, pin_y, 0))
    jig = jig.union(pin)
    add_feature(f"B{i}", "locating pin 12 h6 (datum B)", x, pin_y, PIN_H, PIN_D, TOL_PIN_POS, "A")

# 1 end stop (datum C)
stop_x = x0 - STOP_L / 2
stop = cq.Workplane("XY").box(STOP_L, STOP_W, STOP_H).translate((stop_x, BASE_W / 2, STOP_H / 2))
jig = jig.union(stop)
add_feature("C1", "end stop (datum C)", stop_x + STOP_L / 2, BASE_W / 2, STOP_H / 2, STOP_W,
            TOL_PIN_POS, "A, B")

# 2 adjustable pickups at both ends, carrying the drill plate
pickup_x = [x0 - PICKUP_L / 2 - STOP_L - 10, x0 + FRAME_LENGTH + PICKUP_L / 2 + 10]
for i, x in enumerate(pickup_x, 1):
    pickup = cq.Workplane("XY").box(PICKUP_L, PICKUP_W, PICKUP_H) \
               .translate((x, BASE_W / 2, PICKUP_H / 2))
    jig = jig.union(pickup)
    add_feature(f"P{i}", "adjustable pickup", x, BASE_W / 2, PICKUP_H, PICKUP_W,
                TOL_PICKUP_ALIGN, "A, B, C")

# Drill plate spanning both pickups
dp_len = pickup_x[1] - pickup_x[0] + PICKUP_L
dp_x = (pickup_x[0] + pickup_x[1]) / 2
dp_z = PICKUP_H + DRILLPLATE_T / 2
drill_plate = cq.Workplane("XY").box(dp_len, DRILLPLATE_W, DRILLPLATE_T) \
                .translate((dp_x, BASE_W / 2, dp_z))

# Drill bushings: HOLES bores in BUSH_ROWS rows, centred over the frame
per_row = HOLES // BUSH_ROWS
row_len = (per_row - 1) * BUSH_PITCH
row_y = [BASE_W / 2 - 40, BASE_W / 2 + 40]
bush_pts = []
for r, y in enumerate(row_y):
    for k in range(per_row):
        x = x0 + (FRAME_LENGTH - row_len) / 2 + k * BUSH_PITCH
        bush_pts.append((x, y))
        add_feature(f"D{r * per_row + k + 1:02d}", "drill bushing DIN 179, bore 4.8 F7",
                    x, y, PICKUP_H + DRILLPLATE_T, BUSH_ID, TOL_BUSH_POS, "A, B, C",
                    "DIN 179")

# Bores through the drill plate (bushing bore diameter shown)
drill_plate = drill_plate.faces(">Z").workplane(origin=(0, 0, 0)) \
                .pushPoints(bush_pts).hole(BUSH_ID)
jig = jig.union(drill_plate)

# 4 lifting points on the base plate corners
for x, y in [(60, 60), (BASE_L - 60, 60), (60, BASE_W - 60), (BASE_L - 60, BASE_W - 60)]:
    lift = cq.Workplane("XY").circle(LIFT_D / 2).extrude(LIFT_H).translate((x, y, 0))
    jig = jig.union(lift)

# ---------------------------------------------------------------- export
cq.exporters.export(jig, str(OUT / "jig_model.step"))
# Isometric view: the model is turned 180 deg about the view axis so the
# base plate sits at the bottom of the picture (geometry itself is unchanged).
VIEW_DIR = (1, -1, 0.8)
cq.exporters.export(
    jig.rotate((0, 0, 0), VIEW_DIR, 180), str(OUT / "jig_drawing.svg"),
    opt={"width": 560, "height": 360, "marginLeft": 10, "marginTop": 10,
         "projectionDir": VIEW_DIR, "showAxes": False, "showHidden": False},
)

with open(OUT / "jig_features.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=features[0].keys())
    w.writeheader()
    w.writerows(features)

bb = jig.val().BoundingBox()
print(f"Jig envelope: {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm")
print(f"Features written: {len(features)} "
      f"({HOLES} drill bushings, 3 rest pads, 2 pins, 1 stop, 2 pickups)")
print(f"Required hole position tolerance: +/-{HOLE_TOL} mm")
print("Outputs:", ", ".join(p.name for p in sorted(OUT.iterdir())))
