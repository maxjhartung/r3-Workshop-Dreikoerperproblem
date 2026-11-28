# Hands-on: Dein erster r3-Job

Material zu den Hands-on-Folien (Aufgaben 1–3 plus Bonus). Jeder Ordner enthält fertige
Job-Ordner. Ihr müsst nichts abtippen: Ordner ansehen, verstehen, committen, ausführen,
Bericht in foreman ansehen.

## So ist jeder Job gebaut

```
<job>/
├── metadata.yaml   # path und Tags (bleibt nach dem Commit veränderbar)
├── r3.yaml         # Abhängigkeiten: Paket von GitHub, andere Jobs
├── config.yaml     # nur bei Simulationen: die Parameter
├── run.py          # 1. rechnet und schreibt Daten nach output/
├── report.qmd      # 2. Quarto-Bericht über genau diese Daten
└── run.sh          # holt eine Arbeitskopie, startet run.py, rendert report.qmd
```

`run.sh` macht immer dasselbe: `r3 checkout` → `python3 run.py` → `quarto render report.qmd`
→ `output/report.html`. foreman zeigt bei jedem Job mit `output/report.html` einen Link **Report**.

| Job | Daten in `output/` | Bericht zeigt |
|---|---|---|
| Simulation | `trajectory.npz` | was der Job gemacht hat (Startpunkt, Integrator, Zeit), Startzustand und Bahnen, Prüfungen (vollständig gerechnet?), Herkunft, Parameter |
| Energie | `<job-id>.npz` je Lauf, `summary.csv` | welche Läufe `find_all` gefunden hat, Tabelle der Energiefehler |
| Plot | `energy_error.png` | die Abbildung und die Daten dahinter |

Ohne Quarto laufen die Jobs trotzdem: `run.sh` überspringt dann nur den Bericht.

| Ordner | Folie | Inhalt |
|---|---|---|
| `aufgabe-1/` | 30 | `simulation/`: Dreikörper-Simulation (Acht, Verlet, dt 0,05) als Job |
| `aufgabe-2/` | 31 | `energy/` (find_all über alle Simulationen) und `plot/` (find_latest auf die Energie) |
| `aufgabe-3/` | 32 | `sim-rk4/`: dieselbe Simulation mit RK4, genau ein Parameter anders |
| `bonus/` | 32 | `sweep.py`, pythagoreisches Problem, `mark_bug.py` |

## Vorher (Folie 29)

```bash
curl -fsSL https://raw.githubusercontent.com/matthias-k/r3-tooling/builder-camp/bootstrap.sh | bash
python3 -m pip install --user numpy matplotlib pyyaml pandas jupyter
r3 --help && echo $R3_REPOSITORY       # beides muss etwas ausgeben
quarto --version                       # Quarto: https://quarto.org/docs/get-started/
```

Quarto gibt es als Installer auf quarto.org oder per `python3 -m pip install --user quarto-cli`.

macOS (zsh): die r3-Zeilen aus `~/.bashrc` nach `~/.zshrc` kopieren, Terminal neu öffnen.
Die Jobs holen das Paket `threebody-sim` beim Ausführen von GitHub, es braucht also Netz.

## Wichtig

- Alle Befehle im Ordner `aufgaben/` ausführen, also z. B. `r3 commit aufgabe-1/simulation`.
- `<ID>` ist jeweils die Ausgabe von `r3 commit`.
- r3 führt nichts aus. Gerechnet wird mit `bash $R3_REPOSITORY/jobs/<ID>/run.sh`.
- Nach dem Commit ist ein Job eingefroren. Wer etwas ändern will, ändert den Ordner und committet neu.

## foreman: alles im Browser ansehen

```bash
foreman --port 8080                   # in einem zweiten Terminal laufen lassen
```

Dann http://localhost:8080 öffnen. **Jobs** listet alle Jobs mit ID, path und Tags,
**Browse** zeigt den path-Baum (mit allen Revisionen), **Report** öffnet den Quarto-Bericht,
**Dependencies** zeigt, worauf ein Job aufbaut und was auf ihm aufbaut.

## Spickzettel

| Befehl | Wozu |
|---|---|
| `r3 commit <ordner>` | Job einfrieren → eindeutige ID |
| `r3 checkout <id> <ziel>` | Arbeitskopie mit Abhängigkeiten |
| `r3 find -l [-p PFAD] [-t TAG]` | Jobs suchen |
| `r3 ls -l` | den path-Baum ansehen |
| `r3 edit <id>` | Metadaten (path, Tags) ändern |
| `r3 remove <id>` | löschen, nur wenn nichts darauf aufbaut |
| `foreman --port 8080` | Web-Oberfläche |
