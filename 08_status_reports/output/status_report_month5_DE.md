# Statusbericht Monat 5: JIG-2027-001

**Projekt:** Montage- und Bohrvorrichtung für ein Rumpfspantsegment  
**Stichtag:** Projektwoche 21, 04.06.2027  
**Projektleiter:** Ian Sony Cherian  
**Verteiler:** Werkzeugverantwortlicher des Kunden, Geschäftsleitung Beratung

> Alle Daten sind fiktiv. Erzeugt mit `status_report.py` aus den Schritten 4 bis 7.

## 1. Zusammenfassung

Die Konstruktionsphase ist abgeschlossen. Der Fertigungslieferant beginnt 4 Wochen später (Risiko R01 ist eingetreten); der kritische Pfad verschiebt sich um 4 Wochen. Die Kosteneffizienz liegt unter Plan (CPI 0,92); die Prognose bei Abschluss beträgt 490.810 € bei einem Budget von 450.000 €. Empfehlung: Option B (+9.000 €, holt 2 Wochen auf). Der Lenkungsausschuss wird gebeten, 24.810 € zusätzliches Budget freizugeben.

## 2. Ampelstatus

| Bereich | Status | Kennzahl | Kommentar |
|---|---|---|---|
| Kosten | 🔴 Rot | CPI 0,92 | EAC 490.810 € ggü. Budget 450.000 € |
| Termine | 🔴 Rot | SPI 0,94 | 4 Wochen Verzug auf dem kritischen Pfad; 2 Wochen mit Option B |
| Qualität | 🟢 Grün | Cpk 1,65 | Ziel 1,33 erreicht mit 4 h Akklimatisierung (ohne: 1,13); FAI-Plan fertig, 154 Merkmale, davon 102 Schlüsselmerkmale |
| Risiko | 🟡 Gelb | P80 38.000 € | 6 offene Risiken; Finanzierungslücke 24.810 € |

## 3. Earned-Value-Kennzahlen

| Kennzahl | Wert |
|---|---|
| Planwert (PV) | 226.543 € |
| Fertigstellungswert (EV) | 212.709 € |
| Istkosten (AC) | 232.000 € |
| CPI / SPI | 0,92 / 0,94 |
| Prognose bei Abschluss (EAC) | 490.810 € |
| Abweichung bei Abschluss (VAC) | -40.810 € |
| TCPI (nötig für Budgeteinhaltung) | 1,09 |

Ein TCPI von 1,09 bedeutet, dass die Restarbeit 9 % kosteneffizienter als geplant sein müsste. Das ist nicht realistisch; deshalb wird das Budget neu prognostiziert statt zugesagt.

## 4. Meilensteine

| Meilenstein | Basisplan | Prognose (Option B) | Status |
|---|---|---|---|
| M01 Kick-off | 11.01.2027 | 11.01.2027 | Erreicht |
| M02 Preliminary Design Review (PDR) | 12.03.2027 | 12.03.2027 | Erreicht |
| M03 Critical Design Review (CDR) | 14.05.2027 | 14.05.2027 | Erreicht |
| M04 Freigabe zur Fertigung | 14.05.2027 | 14.05.2027 | Erreicht |
| M05 Erstmusterprüfung (FAI) bestanden | 03.09.2027 | 17.09.2027 | +2 Wochen |
| M06 Kundenabnahme | 17.09.2027 | 01.10.2027 | +2 Wochen |
| M07 Projektabschluss | 24.09.2027 | 08.10.2027 | +2 Wochen |

## 5. Top-3 offene Risiken

| ID | Risiko | Wahrscheinlichkeit | Auswirkung | Erwartungswert | Verantwortlich | Maßnahme |
|---|---|---|---|---|---|---|
| R02 | Kunde ändert die Spantschnittstelle nach dem CDR | 30 % | 30.000 € | 9.000 € | Projektleiter | Schnittstelle beim PDR einfrieren; jede Änderung über das Change Control Board |
| R08 | Abweichung bei der Erstmusterprüfung | 25 % | 15.000 € | 3.750 € | Qualitätsleiter | Vorabprüfung beim Lieferanten vor Auslieferung |
| R06 | Kommunikationslücken DE/FR führen zu Konstruktionsnacharbeit | 30 % | 12.000 € | 3.600 € | Projektleiter | Wöchentliches Abstimmungsmeeting auf Englisch; ein gemeinsames Schnittstellendokument |

## 6. Gegenmaßnahmen

| Option | Maßnahme | Mehrkosten | Aufgeholte Wochen | Kosten pro Woche | Neues Projektende |
|---|---|---|---|---|---|
| A | Fertigung beschleunigen (Überstunden und zweite Schicht beim Lieferanten) | 18.000 € | 3 | 6.000 € | 01.10.2027 |
| **B** | Zwei Aufnahmeteile an den zweiten qualifizierten Lieferanten verlagern | 9.000 € | 2 | 4.500 € | 08.10.2027 |
| C | Verzug akzeptieren und Kundenabnahme neu planen | 0 € | 0 | – | 22.10.2027 |

**Empfehlung: Option B.** Geringste Kosten pro aufgeholter Woche; zugleich entfällt die Abhängigkeit von einem einzigen Fertigungslieferanten (Risiko R01).

## 7. Entscheidungsbedarf im Lenkungsausschuss

1. Freigabe von Option B (+9.000 €).
2. Freigabe von 24.810 € Zusatzbudget: Prognose plus verbleibende Risikoreserve (537.810 €) übersteigt Budget plus genehmigte Reserve (513.000 €). Alternative: Leistungsumfang reduzieren (zum Beispiel beim Dokumentationspaket).
3. Bestätigung des neuen Abnahmetermins: 01.10.2027.

## 8. Nächste Schritte (nächste 4 Wochen)

- Bestellung der 2 Aufnahmeteile beim zweiten Lieferanten (nach Entscheidung 1).
- Wöchentlicher Fortschrittstermin mit beiden Fertigungslieferanten.
- Lasertracker und Messteam für den neuen FAI-Termin umbuchen.
- Termin- und Kostenbasis nach der Entscheidung des Lenkungsausschusses neu festlegen.
