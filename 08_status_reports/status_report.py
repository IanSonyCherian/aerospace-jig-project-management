"""
Step 8: Monthly status report, month 5, in English and German.

Every number is read from the outputs of Steps 4 to 7. Nothing is typed by hand.
One template per language; the traffic lights are calculated from fixed thresholds.

Inputs:
    04 schedule_dates.csv            baseline milestones
    05 earned_value_month5.csv       EVM figures
    05 recovery_options.csv          priced corrective actions
    06 risk_register.csv, risk_reserve.csv
    03 tolerance_stackup.csv         Cpk before and after corrective action
    07 fai_form3_characteristics.csv FAI scope

Outputs (in ./output):
    status_report_month5_EN.md
    status_report_month5_DE.md
"""

from pathlib import Path
import datetime as dt

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def read(step_folder, name):
    return pd.read_csv(ROOT / step_folder / "output" / name)


data = yaml.safe_load(open(ROOT / "00_project_data" / "project_data.yaml"))
P = data["project"]
status = data["status_month5"]
sched = read("04_schedule_critical_path", "schedule_dates.csv")
evm = read("05_cost_control_evm", "earned_value_month5.csv").set_index("metric")["value"]
opts = read("05_cost_control_evm", "recovery_options.csv")
reg = read("06_risk_management", "risk_register.csv")
reserve = read("06_risk_management", "risk_reserve.csv").set_index("point_in_time")
stack = read("03_tolerance_analysis", "tolerance_stackup.csv")
fai = read("07_quality_first_article_inspection", "fai_form3_characteristics.csv")

num = lambda key: float(evm[key])                                     # noqa: E731
BAC = P["budget_at_completion_eur"]
CPI, SPI = num("Cost performance index (CPI)"), num("Schedule performance index (SPI)")
PV, EV, AC = num("Planned value (PV)"), num("Earned value (EV)"), num("Actual cost (AC)")
EAC, VAC = num("Estimate at completion (EAC = BAC / CPI)"), num("Variance at completion (VAC)")
TCPI = num("To-complete performance index (TCPI)")
SW = status["status_week"]
DELAY = status["forecast_delay_weeks"]

rec = opts[opts["recommended"]].iloc[0]
remaining_delay = int(rec["remaining_delay_weeks"])
approved = BAC + reserve.loc["Baseline", "p80_eur"]
needed = rec["eac_with_action_eur"] + reserve.loc["Month 5", "p80_eur"]
gap = needed - approved
cpk_before, cpk_after = stack["cpk"].iloc[0], stack["cpk"].iloc[1]
n_kc = int((fai["key_characteristic"] == "KC").sum())

# ---------------------------------------------------------------- traffic lights
light_cost = "red" if CPI < 0.95 else "amber" if CPI < 0.98 else "green"
light_schedule = "red" if DELAY > 2 else "amber" if DELAY > 0 else "green"
light_quality = "green" if cpk_after >= 1.33 else "red"
light_risk = "green" if gap <= 0 else "amber" if gap < 0.10 * BAC else "red"
ICON = {"red": "🔴", "amber": "🟡", "green": "🟢"}

# ---------------------------------------------------------------- milestones
ms = sched[sched["milestone"]].copy()
ms["forecast"] = [
    (dt.date.fromisoformat(d) + dt.timedelta(weeks=remaining_delay)).isoformat()
    if w > SW else d for d, w in zip(ms["finish_date"], ms["early_finish_week"])]
ms["done"] = ms["early_finish_week"] <= SW

open_risks = reg[reg["probability_month5"] > 0].sort_values(
    "expected_value_month5_eur", ascending=False).head(3)

# ---------------------------------------------------------------- German terms
DE_MILESTONE = {
    "M01": "Kick-off", "M02": "Preliminary Design Review (PDR)",
    "M03": "Critical Design Review (CDR)", "M04": "Freigabe zur Fertigung",
    "M05": "Erstmusterprüfung (FAI) bestanden", "M06": "Kundenabnahme", "M07": "Projektabschluss",
}
DE_RISK = {
    "R01": "Kapazitätskonflikt beim Fertigungslieferanten verzögert Lieferung",
    "R02": "Kunde ändert die Spantschnittstelle nach dem CDR",
    "R03": "Toleranzkette überschreitet die Bohrungspositionstoleranz",
    "R04": "Lasertracker oder Messteam für FAI nicht verfügbar",
    "R05": "Lange Lieferzeit für Aluminiumplatten",
    "R06": "Kommunikationslücken DE/FR führen zu Konstruktionsnacharbeit",
    "R07": "Durchbiegung der Vorrichtung unter Bohrlast über Grenzwert",
    "R08": "Abweichung bei der Erstmusterprüfung",
    "R09": "Schlüsselkonstrukteur verlässt das Projekt",
    "R10": "Versuchsslot an der Montagelinie nicht verfügbar",
}
DE_OPTION = {
    "A": "Fertigung beschleunigen (Überstunden und zweite Schicht beim Lieferanten)",
    "B": "Zwei Aufnahmeteile an den zweiten qualifizierten Lieferanten verlagern",
    "C": "Verzug akzeptieren und Kundenabnahme neu planen",
}
DE_LIGHT = {"red": "Rot", "amber": "Gelb", "green": "Grün"}


# ---------------------------------------------------------------- number formats
def eur(x, lang):
    s = f"{x:,.0f}"
    return f"€{s}" if lang == "EN" else s.replace(",", ".") + " €"


def dec(x, lang, n=2):
    s = f"{x:.{n}f}"
    return s if lang == "EN" else s.replace(".", ",")


def date(iso, lang):
    d = iso if isinstance(iso, dt.date) else dt.date.fromisoformat(str(iso))
    return f"{d:%d %b %Y}" if lang == "EN" else f"{d:%d.%m.%Y}"


# ---------------------------------------------------------------- report builder
def report(lang):
    EN = lang == "EN"
    T = (lambda en, de: en if EN else de)                             # noqa: E731
    L = []
    a = L.append

    a(T(f"# Status Report Month 5: {P['id']}", f"# Statusbericht Monat 5: {P['id']}"))
    a("")
    a(T(f"**Project:** {P['name']}  ", "**Projekt:** Montage- und Bohrvorrichtung für ein Rumpfspantsegment  "))
    a(T(f"**Status date:** project week {SW}, {date(status['status_date'], lang)}  ",
        f"**Stichtag:** Projektwoche {SW}, {date(status['status_date'], lang)}  "))
    a(T(f"**Project manager:** {P['project_manager']}  ", f"**Projektleiter:** {P['project_manager']}  "))
    a(T("**Distribution:** client tooling manager, consultancy management",
        "**Verteiler:** Werkzeugverantwortlicher des Kunden, Geschäftsleitung Beratung"))
    a("")
    a(T("> All data is fictional. Generated by `status_report.py` from Steps 4 to 7.",
        "> Alle Daten sind fiktiv. Erzeugt mit `status_report.py` aus den Schritten 4 bis 7."))
    a("")

    # 1 summary
    a(T("## 1. Summary", "## 1. Zusammenfassung"))
    a("")
    a(T(f"The design phase is complete. The machining supplier will start {DELAY} weeks late "
        f"(risk R01 occurred), which delays the critical path by {DELAY} weeks. "
        f"Cost efficiency is below plan (CPI {dec(CPI, lang)}); the forecast at completion is "
        f"{eur(EAC, lang)} against a budget of {eur(BAC, lang)}. "
        f"Recommended: option {rec['option']} (+{eur(rec['extra_cost_eur'], lang)}, recovers "
        f"{int(rec['weeks_recovered'])} weeks). The steering committee is asked to approve "
        f"{eur(gap, lang)} additional budget.",
        f"Die Konstruktionsphase ist abgeschlossen. Der Fertigungslieferant beginnt {DELAY} Wochen "
        f"später (Risiko R01 ist eingetreten); der kritische Pfad verschiebt sich um {DELAY} Wochen. "
        f"Die Kosteneffizienz liegt unter Plan (CPI {dec(CPI, lang)}); die Prognose bei Abschluss "
        f"beträgt {eur(EAC, lang)} bei einem Budget von {eur(BAC, lang)}. "
        f"Empfehlung: Option {rec['option']} (+{eur(rec['extra_cost_eur'], lang)}, holt "
        f"{int(rec['weeks_recovered'])} Wochen auf). Der Lenkungsausschuss wird gebeten, "
        f"{eur(gap, lang)} zusätzliches Budget freizugeben."))
    a("")

    # 2 traffic lights
    a(T("## 2. Status overview", "## 2. Ampelstatus"))
    a("")
    a(T("| Area | Status | Indicator | Comment |", "| Bereich | Status | Kennzahl | Kommentar |"))
    a("|---|---|---|---|")
    lt = (lambda c: f"{ICON[c]} {c.capitalize() if EN else DE_LIGHT[c]}")  # noqa: E731
    a(T(f"| Cost | {lt(light_cost)} | CPI {dec(CPI, lang)} | EAC {eur(EAC, lang)} vs. BAC {eur(BAC, lang)} |",
        f"| Kosten | {lt(light_cost)} | CPI {dec(CPI, lang)} | EAC {eur(EAC, lang)} ggü. Budget {eur(BAC, lang)} |"))
    a(T(f"| Schedule | {lt(light_schedule)} | SPI {dec(SPI, lang)} | {DELAY} weeks delay on critical path; "
        f"{remaining_delay} weeks with option {rec['option']} |",
        f"| Termine | {lt(light_schedule)} | SPI {dec(SPI, lang)} | {DELAY} Wochen Verzug auf dem kritischen Pfad; "
        f"{remaining_delay} Wochen mit Option {rec['option']} |"))
    a(T(f"| Quality | {lt(light_quality)} | Cpk {dec(cpk_after, lang)} | Target 1.33 met with 4 h acclimatisation "
        f"(without: {dec(cpk_before, lang)}); FAI plan ready, {len(fai)} characteristics, {n_kc} key |",
        f"| Qualität | {lt(light_quality)} | Cpk {dec(cpk_after, lang)} | Ziel 1,33 erreicht mit 4 h Akklimatisierung "
        f"(ohne: {dec(cpk_before, lang)}); FAI-Plan fertig, {len(fai)} Merkmale, davon {n_kc} Schlüsselmerkmale |"))
    a(T(f"| Risk | {lt(light_risk)} | P80 {eur(reserve.loc['Month 5', 'p80_eur'], lang)} | "
        f"{int(reserve.loc['Month 5', 'open_risks'])} open risks; funding gap {eur(gap, lang)} |",
        f"| Risiko | {lt(light_risk)} | P80 {eur(reserve.loc['Month 5', 'p80_eur'], lang)} | "
        f"{int(reserve.loc['Month 5', 'open_risks'])} offene Risiken; Finanzierungslücke {eur(gap, lang)} |"))
    a("")

    # 3 EVM
    a(T("## 3. Earned value", "## 3. Earned-Value-Kennzahlen"))
    a("")
    a(T("| Metric | Value |", "| Kennzahl | Wert |"))
    a("|---|---|")
    for en, de, v in [("Planned value (PV)", "Planwert (PV)", eur(PV, lang)),
                      ("Earned value (EV)", "Fertigstellungswert (EV)", eur(EV, lang)),
                      ("Actual cost (AC)", "Istkosten (AC)", eur(AC, lang)),
                      ("CPI / SPI", "CPI / SPI", f"{dec(CPI, lang)} / {dec(SPI, lang)}"),
                      ("Estimate at completion (EAC)", "Prognose bei Abschluss (EAC)", eur(EAC, lang)),
                      ("Variance at completion (VAC)", "Abweichung bei Abschluss (VAC)", eur(VAC, lang)),
                      ("TCPI (needed to meet BAC)", "TCPI (nötig für Budgeteinhaltung)", dec(TCPI, lang))]:
        a(f"| {T(en, de)} | {v} |")
    a("")
    a(T(f"TCPI {dec(TCPI, lang)} means the remaining work would have to be "
        f"{(TCPI - 1) * 100:.0f}% more cost-efficient than planned. This is not realistic, "
        "so the budget is re-forecast instead of promised.",
        f"Ein TCPI von {dec(TCPI, lang)} bedeutet, dass die Restarbeit {(TCPI - 1) * 100:.0f} % "
        "kosteneffizienter als geplant sein müsste. Das ist nicht realistisch; deshalb wird das "
        "Budget neu prognostiziert statt zugesagt."))
    a("")

    # 4 milestones
    a(T("## 4. Milestones", "## 4. Meilensteine"))
    a("")
    a(T(f"| Milestone | Baseline | Forecast (option {rec['option']}) | Status |",
        f"| Meilenstein | Basisplan | Prognose (Option {rec['option']}) | Status |"))
    a("|---|---|---|---|")
    for m in ms.itertuples():
        name = m.name if EN else DE_MILESTONE[m.id]
        st = T("Achieved", "Erreicht") if m.done else \
            (T(f"+{remaining_delay} weeks", f"+{remaining_delay} Wochen") if m.forecast != m.finish_date
             else T("On plan", "Im Plan"))
        a(f"| {m.id} {name} | {date(m.finish_date, lang)} | {date(m.forecast, lang)} | {st} |")
    a("")

    # 5 risks
    a(T("## 5. Top 3 open risks", "## 5. Top-3 offene Risiken"))
    a("")
    a(T("| ID | Risk | Probability | Impact | Expected value | Owner | Mitigation |",
        "| ID | Risiko | Wahrscheinlichkeit | Auswirkung | Erwartungswert | Verantwortlich | Maßnahme |"))
    a("|---|---|---|---|---|---|---|")
    DE_OWNER = {"Project Manager": "Projektleiter", "Design Lead": "Konstruktionsleiter",
                "Procurement Lead": "Einkaufsleiter", "Metrology Lead": "Messtechnikleiter",
                "Quality Lead": "Qualitätsleiter"}
    DE_MIT = {"R02": "Schnittstelle beim PDR einfrieren; jede Änderung über das Change Control Board",
              "R03": "Monte-Carlo-Toleranzanalyse; 4 h Akklimatisierung vor dem Bohren",
              "R04": "Tracker beim CDR buchen; externer Messdienstleister als Rückfallebene",
              "R06": "Wöchentliches Abstimmungsmeeting auf Englisch; ein gemeinsames Schnittstellendokument",
              "R08": "Vorabprüfung beim Lieferanten vor Auslieferung",
              "R10": "Versuchsslot 8 Wochen im Voraus buchen"}
    for r in open_risks.itertuples():
        a(f"| {r.id} | {r.title if EN else DE_RISK[r.id]} | "
          f"{r.probability_month5:.0%}".replace("%", " %" if not EN else "%") +
          f" | {eur(r.cost_impact_eur, lang)} | {eur(r.expected_value_month5_eur, lang)} | "
          f"{r.owner if EN else DE_OWNER[r.owner]} | {r.mitigation if EN else DE_MIT.get(r.id, r.mitigation)} |")
    a("")

    # 6 options
    a(T("## 6. Corrective action options", "## 6. Gegenmaßnahmen"))
    a("")
    a(T("| Option | Action | Extra cost | Weeks recovered | Cost per week | New end date |",
        "| Option | Maßnahme | Mehrkosten | Aufgeholte Wochen | Kosten pro Woche | Neues Projektende |"))
    a("|---|---|---|---|---|---|")
    for o in opts.itertuples():
        cpw = eur(o.cost_per_week_recovered_eur, lang) if pd.notna(o.cost_per_week_recovered_eur) else "–"
        label = f"**{o.option}**" if o.recommended else o.option
        a(f"| {label} | {o.action if EN else DE_OPTION[o.option]} | {eur(o.extra_cost_eur, lang)} | "
          f"{o.weeks_recovered} | {cpw} | {date(o.new_end_date, lang)} |")
    a("")
    a(T(f"**Recommendation: option {rec['option']}.** Lowest cost per week recovered, and it removes "
        "the dependency on a single machining supplier (risk R01).",
        f"**Empfehlung: Option {rec['option']}.** Geringste Kosten pro aufgeholter Woche; zugleich "
        "entfällt die Abhängigkeit von einem einzigen Fertigungslieferanten (Risiko R01)."))
    a("")

    # 7 decisions
    a(T("## 7. Decisions needed from the steering committee",
        "## 7. Entscheidungsbedarf im Lenkungsausschuss"))
    a("")
    a(T(f"1. Approve option {rec['option']} (+{eur(rec['extra_cost_eur'], lang)}).",
        f"1. Freigabe von Option {rec['option']} (+{eur(rec['extra_cost_eur'], lang)})."))
    a(T(f"2. Approve {eur(gap, lang)} additional budget: forecast plus remaining risk reserve "
        f"({eur(needed, lang)}) exceeds budget plus approved reserve ({eur(approved, lang)}). "
        "Alternative: reduce scope (for example, the documentation package).",
        f"2. Freigabe von {eur(gap, lang)} Zusatzbudget: Prognose plus verbleibende Risikoreserve "
        f"({eur(needed, lang)}) übersteigt Budget plus genehmigte Reserve ({eur(approved, lang)}). "
        "Alternative: Leistungsumfang reduzieren (zum Beispiel beim Dokumentationspaket)."))
    m06 = ms.set_index("id").loc["M06"]
    a(T(f"3. Confirm the new customer acceptance date: {date(m06['forecast'], lang)}.",
        f"3. Bestätigung des neuen Abnahmetermins: {date(m06['forecast'], lang)}."))
    a("")

    # 8 next steps
    a(T("## 8. Next steps (next 4 weeks)", "## 8. Nächste Schritte (nächste 4 Wochen)"))
    a("")
    for en, de in [
        ("Order the 2 pickup parts from the second supplier (after decision 1).",
         "Bestellung der 2 Aufnahmeteile beim zweiten Lieferanten (nach Entscheidung 1)."),
        ("Weekly progress call with both machining suppliers.",
         "Wöchentlicher Fortschrittstermin mit beiden Fertigungslieferanten."),
        ("Re-book laser tracker and metrology team for the new FAI date.",
         "Lasertracker und Messteam für den neuen FAI-Termin umbuchen."),
        ("Re-baseline schedule and cost after the steering committee decision.",
         "Termin- und Kostenbasis nach der Entscheidung des Lenkungsausschusses neu festlegen."),
    ]:
        a(f"- {T(en, de)}")
    a("")
    return "\n".join(L)


for lang in ("EN", "DE"):
    (OUT / f"status_report_month5_{lang}.md").write_text(report(lang))

print(f"Traffic lights: cost {light_cost}, schedule {light_schedule}, "
      f"quality {light_quality}, risk {light_risk}")
print(f"Decisions requested: option {rec['option']} (+EUR {rec['extra_cost_eur']:,.0f}), "
      f"budget +EUR {gap:,.0f}, new acceptance date {ms.set_index('id').loc['M06', 'forecast']}")
print("Outputs:", ", ".join(p.name for p in sorted(OUT.iterdir())))
