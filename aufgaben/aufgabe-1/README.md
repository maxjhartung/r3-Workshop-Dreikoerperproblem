# Aufgabe 1: Die Simulation als Job (Folie 30, ca. 5 Min.)

Der Ordner `simulation/` ist ein fertiger r3-Job:

| Datei | Inhalt |
|---|---|
| `metadata.yaml` | `path: threebody/simulation`, Tags `[figure8, verlet, dt-0.05]` |
| `r3.yaml` | braucht das Paket `threebody-sim` von GitHub (`branch: main`), eingebunden als `sim/` |
| `config.yaml` | Startwerte, Integrator, dt, t_end, save_every |
| `run.py` | hängt `sim/` an den Python-Pfad, ruft die Kommandozeile des Pakets mit den Werten aus `config.yaml` auf → `output/trajectory.npz` |
| `report.qmd` | Quarto-Bericht: oben in Stichpunkten, was der Job gemacht hat (Startpunkt, Integrator, Zeit, Ergebnis), dann Startzustand und Bahnen am Anfang und Ende, Prüfungen, Herkunft und Parameter |
| `run.sh` | holt eine Arbeitskopie (`r3 checkout`), startet `run.py`, rendert `report.qmd` → `output/report.html` |

## Schritte (im Ordner `aufgaben/`)

```bash
r3 commit aufgabe-1/simulation                 # → ID
bash $R3_REPOSITORY/jobs/<ID>/run.sh           # rechnet ein paar Sekunden, dann der Bericht
cat $R3_REPOSITORY/jobs/<ID>/r3.yaml           # aus "branch: main" wurde ein exakter Commit
r3 find -l
```

## Worauf achten

- In der eingefrorenen `r3.yaml` steht statt `branch: main` jetzt der Git-Commit des Pakets.
  Der Job weiß für immer, mit welcher Code-Version er gerechnet hat.
- Ergebnis: `$R3_REPOSITORY/jobs/<ID>/output/trajectory.npz` und `output/report.html`.
- foreman starten (`foreman --port 8080`, zweites Terminal), http://localhost:8080 öffnen,
  beim Job auf **Report** klicken. Der Bericht nennt den Paket-Commit, ohne dass ihn jemand abgetippt hat.
