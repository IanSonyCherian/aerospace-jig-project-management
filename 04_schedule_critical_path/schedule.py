"""
Step 4: Project schedule with critical path.

1. Reads tasks, durations and dependencies from project_data.yaml.
2. Calculates the critical path itself (forward and backward pass, total float).
3. Writes a Microsoft Project file (MSPDI XML) with MPXJ.
   Opens in MS Project and ProjectLibre, with work packages as summary tasks.
4. Draws a Gantt chart: critical path in red, milestones as diamonds.

Outputs (in ./output):
    schedule_ms_project.xml   Microsoft Project file
    schedule_dates.csv        early/late dates, float, critical flag per task
    gantt_chart.png           Gantt chart for the README
"""

from pathlib import Path
import datetime as dt

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

data = yaml.safe_load(open(ROOT / "00_project_data" / "project_data.yaml"))
tasks = data["tasks"]
wps = {w["id"]: w["name"] for w in data["work_packages"]}
START = data["project"]["start_date"]                       # Monday of week 1
if isinstance(START, str):
    START = dt.date.fromisoformat(START)

# ---------------------------------------------------------------- critical path (CPM)
by_id = {t["id"]: t for t in tasks}
order = [t["id"] for t in tasks]          # YAML lists tasks in dependency order

es, ef = {}, {}                           # early start / finish (weeks from start)
for tid in order:
    t = by_id[tid]
    es[tid] = max((ef[p] for p in t["predecessors"]), default=0)
    ef[tid] = es[tid] + t["duration_weeks"]

project_end = max(ef.values())
successors = {tid: [s for s in order if tid in by_id[s]["predecessors"]] for tid in order}

ls, lf = {}, {}                           # late start / finish
for tid in reversed(order):
    lf[tid] = min((ls[s] for s in successors[tid]), default=project_end)
    ls[tid] = lf[tid] - by_id[tid]["duration_weeks"]


def week_to_date(week, end_of_week=False):
    """Week offset -> calendar date (Monday start, Friday finish)."""
    d = START + dt.timedelta(weeks=week)
    return d - dt.timedelta(days=3) if end_of_week else d


rows = []
for tid in order:
    t = by_id[tid]
    milestone = t["duration_weeks"] == 0
    total_float = ls[tid] - es[tid]
    start = week_to_date(es[tid], end_of_week=milestone and es[tid] > 0)
    finish = start if milestone else week_to_date(ef[tid], end_of_week=True)
    rows.append({
        "id": tid, "work_package": t["wp"], "name": t["name"], "owner": t["owner"],
        "duration_weeks": t["duration_weeks"], "milestone": milestone,
        "predecessors": ",".join(t["predecessors"]),
        "early_start_week": es[tid], "early_finish_week": ef[tid],
        "late_start_week": ls[tid], "late_finish_week": lf[tid],
        "total_float_weeks": total_float, "critical": total_float == 0,
        "start_date": start.isoformat(), "finish_date": finish.isoformat(),
        "cost_eur": t["cost_eur"],
    })
sched = pd.DataFrame(rows)
sched.to_csv(OUT / "schedule_dates.csv", index=False)

# ---------------------------------------------------------------- MS Project file (MPXJ)
import jpype
import mpxj  # noqa: F401  (adds the MPXJ jars to the Java classpath)

jpype.startJVM()
from java.time import LocalDateTime                         # noqa: E402
from org.mpxj import ProjectFile, Duration, TimeUnit, Relation, RelationType  # noqa: E402
from org.mpxj.writer import FileFormat, UniversalProjectWriter  # noqa: E402

project = ProjectFile()
project.addDefaultBaseCalendar()                            # Mon-Fri, 8 h days
props = project.getProjectProperties()
props.setName(data["project"]["name"])
props.setProjectTitle(f"{data['project']['id']} {data['project']['name']}")
props.setStartDate(LocalDateTime.of(START.year, START.month, START.day, 8, 0))
props.setCurrencySymbol("EUR ")
props.setCurrencyCode("EUR")


def ldt(iso, hour):
    d = dt.date.fromisoformat(iso)
    return LocalDateTime.of(d.year, d.month, d.day, hour, 0)


summary = {}
for wp_id, wp_name in wps.items():
    s = project.addTask()
    s.setName(f"{wp_id} {wp_name}")
    summary[wp_id] = s

mpp_task = {}
for r in rows:
    t = summary[r["work_package"]].addTask()
    t.setName(f"{r['id']} {r['name']}")
    t.setDuration(Duration.getInstance(r["duration_weeks"] * 5, TimeUnit.DAYS))
    t.setStart(ldt(r["start_date"], 8))
    t.setFinish(ldt(r["finish_date"], 8 if r["milestone"] else 17))
    t.setMilestone(r["milestone"])
    t.setCost(r["cost_eur"])
    t.setNotes(f"Owner: {r['owner']}. Total float: {r['total_float_weeks']} weeks.")
    mpp_task[r["id"]] = t

for r in rows:
    for p in by_id[r["id"]]["predecessors"]:
        mpp_task[r["id"]].addPredecessor(
            Relation.Builder().predecessorTask(mpp_task[p]).type(RelationType.FINISH_START))

for s in summary.values():                                   # roll up summary dates
    kids = list(s.getChildTasks())
    s.setStart(min(k.getStart() for k in kids))
    s.setFinish(max(k.getFinish() for k in kids))

UniversalProjectWriter(FileFormat.MSPDI).write(project, str(OUT / "schedule_ms_project.xml"))

# ---------------------------------------------------------------- Gantt chart
plot = sched.iloc[::-1].reset_index(drop=True)              # first task at the top
fig, ax = plt.subplots(figsize=(13, 8.5))
for y, r in plot.iterrows():
    col = "#c0392b" if r["critical"] else "#2e6db4"
    if r["milestone"]:
        ax.scatter(r["early_start_week"], y, marker="D", s=70, color=col, zorder=3)
    else:
        ax.barh(y, r["duration_weeks"], left=r["early_start_week"], color=col, height=0.6)
        if r["total_float_weeks"] > 0:                       # show float as a thin line
            ax.plot([r["early_finish_week"], r["late_finish_week"]], [y, y],
                    color="#7f8c8d", lw=1.2, ls=":")

ax.set_yticks(range(len(plot)))
ax.set_yticklabels([f"{r['id']}  {r['name']}" for _, r in plot.iterrows()], fontsize=8)
ticks = list(range(0, project_end + 1, 4))
ax.set_xticks(ticks)
ax.set_xticklabels([f"W{w}\n{week_to_date(w):%d %b}" for w in ticks], fontsize=8)
ax.set_xlim(-0.5, project_end + 1)
ax.grid(axis="x", color="#dddddd")
ax.set_axisbelow(True)
ax.set_title(f"{data['project']['id']}: schedule baseline, {project_end} weeks, "
             f"{START:%d %b %Y} to {week_to_date(project_end, True):%d %b %Y}")
from matplotlib.lines import Line2D                          # noqa: E402
from matplotlib.patches import Patch                         # noqa: E402
ax.legend(handles=[Patch(color="#c0392b", label="Critical path (zero float)"),
                   Patch(color="#2e6db4", label="Non-critical task"),
                   Line2D([], [], marker="D", color="#c0392b", ls="", label="Milestone"),
                   Line2D([], [], color="#7f8c8d", ls=":", label="Total float")],
          loc="upper right", fontsize=8, frameon=False)
fig.tight_layout()
fig.savefig(OUT / "gantt_chart.png", dpi=130)

# ---------------------------------------------------------------- report
crit = sched[sched["critical"] & ~sched["milestone"]]["id"].tolist()
print(f"Project duration: {project_end} weeks, "
      f"{START:%d %b %Y} to {week_to_date(project_end, True):%d %b %Y}")
print("Critical tasks (zero float):", ", ".join(crit))
print("Tasks with float:",
      ", ".join(f"{r.id} ({r.total_float_weeks} wk)" for r in sched.itertuples()
                if r.total_float_weeks > 0))
print("Milestones:")
for r in sched[sched["milestone"]].itertuples():
    print(f"  {r.id} {r.name}: {r.finish_date}")
# Check: read the written file back with MPXJ
from org.mpxj.reader import UniversalProjectReader          # noqa: E402
check = UniversalProjectReader().read(str(OUT / "schedule_ms_project.xml"))
print(f"MS Project file check: {check.getTasks().size()} tasks read back, "
      f"finish {check.getProjectProperties().getFinishDate()}")
print("Outputs:", ", ".join(p.name for p in sorted(OUT.iterdir())))
