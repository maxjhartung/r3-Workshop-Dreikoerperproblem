# Aufgabe 2: Energie und Plot als eigene Jobs (Folie 31, ca. 5 Min.)

Voraussetzung: Aufgabe 1 ist committet **und ausgeführt** (sonst fehlt `trajectory.npz`).

| Job | path | Abhängigkeit | Ergebnis |
|---|---|---|---|
| `energy/` | `threebody/energy` | `find_all` über alle Simulationen mit Tag `figure8`, dazu das Paket | `output/<job-id>.npz` je Lauf, `output/summary.csv`, `output/report.html` (Tabelle) |
| `plot/` | `threebody/plot` | `find_latest` auf die neueste Energie-Auswertung | `output/energy_error.png`, `output/report.html` (Abbildung + Daten) |

In beiden Jobs schreibt `run.py` die Daten, `report.qmd` liest nur diese Daten und rechnet nichts neu.

## Schritte (im Ordner `aufgaben/`)

```bash
r3 commit aufgabe-2/energy && bash $R3_REPOSITORY/jobs/<ID>/run.sh
r3 commit aufgabe-2/plot   && bash $R3_REPOSITORY/jobs/<ID>/run.sh
r3 find -l                                     # drei Jobs, alle mit ID
```

Ansehen in foreman (http://localhost:8080): beim Plot-Job auf **Report** klicken, dort steht die
Abbildung. Unter **Dependencies** sieht man, aus welcher Energie-Auswertung und welchen Läufen sie stammt.

## Worauf achten

- `find_all` ist locker deklariert. Beim Commit legt r3 daraus die exakten Job-IDs fest:
  `cat $R3_REPOSITORY/jobs/<ID>/r3.yaml` beim Energie-Job zeigt sie.
- Jeder gefundene Lauf erscheint in der Arbeitskopie als `runs/<job-id>/`.
- `recursive_checkout: false` verhindert, dass die Abhängigkeiten der Simulationen mitkommen.
