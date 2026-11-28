# CLAUDE.md: r3-Jobs anlegen, committen, (auf Anweisung) ausführen

Dieses Repository enthält Rechen-Jobs für **r3** (https://github.com/matthias-k/r3, CLI-Version 0.5).
Deine Aufgabe als Agent ist, auf Anweisung **Simulations-, Auswertungs- und Plot-Jobs** als
Job-Ordner anzulegen und mit r3 zu committen. Vorlage für Aufbau und Stil sind die Ordner unter
`aufgaben/` (`aufgabe-1/simulation`, `aufgabe-2/energy`, `aufgabe-2/plot`, `aufgabe-3/sim-rk4`, `bonus/`).

## Die drei Grundregeln

1. **Standard ist: anlegen und committen, nicht ausführen.**
   Du legst den Job-Ordner an, prüfst ihn (siehe „Vor dem Commit“), führst `r3 commit <ordner>` aus
   und meldest die Job-ID. Danach hörst du auf.
2. **Ausführen nur, wenn die Anweisung es ausdrücklich verlangt**, z. B. „ausführen“, „laufen lassen“,
   „rechnen“, „run“. „Leg einen Job an“ oder „bereite vor“ heißt **nicht** ausführen. Im Zweifel
   nicht ausführen und am Ende fragen.
3. **Jeder Job hat einen Quarto-Bericht `report.qmd`**, der die Ergebnisse zeigt und Sanity-Checks
   mit ✅/❌ auflistet. Kein Job ohne Bericht.

„Committen“ heißt hier immer `r3 commit`. Einen `git commit` der Quellordner machst du nur, wenn die
Anweisung das ausdrücklich sagt.

## Was r3 ist (kurz, damit du nichts falsch machst)

- `r3 commit <ordner>` friert einen Job ein: Dateien werden nach `$R3_REPOSITORY/jobs/<ID>/` kopiert
  und schreibgeschützt, lockere Abhängigkeiten (`branch`, `find_latest`, `find_all`) werden zu exakten
  Git-Commits bzw. Job-IDs aufgelöst. Ausgabe: die Job-ID (UUID) als letzte Zeile.
- **r3 führt nichts aus.** Gerechnet wird mit `bash $R3_REPOSITORY/jobs/<ID>/run.sh`.
- Ein committeter Job ist unveränderlich. Änderungen = Ordner ändern (oder kopieren) und **neu committen**
  → neue ID. Die alte bleibt, wie sie war.
- `output/` wird beim Commit immer ignoriert und ist der einzige Ort, in den ein Job schreiben darf.
- `metadata.yaml` (path, Tags) bleibt nach dem Commit änderbar, alles andere nicht.

### Erlaubte r3-Befehle

| Befehl | Wozu | Wann |
|---|---|---|
| `r3 commit <ordner>` | Job einfrieren → ID | immer nach dem Anlegen |
| `r3 find -l [-p PFAD] [-t TAG] [--latest]` | Jobs suchen (`-p` ist ein SQLite-GLOB, z. B. `-p 'threebody/*'`; mehrere `-t` = UND) | jederzeit |
| `r3 ls [PREFIX] -l` | path-Baum ansehen | jederzeit |
| `r3 checkout <ID> <ziel>` | Arbeitskopie mit Abhängigkeiten | macht `run.sh` selbst |
| `bash $R3_REPOSITORY/jobs/<ID>/run.sh` | Job ausführen | **nur auf ausdrückliche Anweisung** |
| `r3 edit <ID>`, `r3 rebuild-index` | Metadaten ändern / Index neu bauen | nur auf Anweisung |
| `r3 remove <ID>` | Job löschen | **nie ohne ausdrückliche Anweisung** (nicht rückgängig zu machen) |

Nie direkt in `$R3_REPOSITORY/jobs/<ID>/` Dateien ändern, `chmod` darauf anwenden oder etwas
außer `output/` und `metadata.yaml` anfassen. `r3 init` nur, wenn es noch kein Repository gibt und
die Anweisung das sagt.

Prüfe am Anfang einmal: `r3 --version && echo $R3_REPOSITORY`. Wenn eins davon fehlt, brich ab
und melde es, statt etwas zu raten.

## Aufbau eines Job-Ordners

Neue Jobs liegen unter `jobs/<kurzer-name>/` (z. B. `jobs/sim-figure8-rk4/`, `jobs/energy/`, `jobs/plot-energy/`),
außer die Anweisung nennt einen anderen Ort.

```
<job>/
├── metadata.yaml   # path und Tags
├── r3.yaml         # Abhängigkeiten: Paket von GitHub, andere Jobs
├── config.yaml     # nur bei Simulationen: alle Parameter
├── run.py          # 1. rechnet und schreibt Daten nach output/
├── report.qmd      # 2. Quarto-Bericht über genau diese Daten (Ergebnisse + Prüfungen)
└── run.sh          # r3 checkout → python3 run.py → quarto render report.qmd → output/report.html
```

Nicht in den Ordner gehören: `output/`, `__pycache__/`, `.ipynb_checkpoints/`, Daten anderer Jobs,
eingecheckte Kopien des Pakets. Wenn sich etwas davon nicht vermeiden lässt, in `r3.yaml` unter
`ignore:` eintragen (absolute Pfade ab Job-Wurzel, exakt, ohne Globs: `ignore: [/__pycache__]`).

### metadata.yaml

```yaml
path: threebody/simulation        # Kategorie im path-Baum: threebody/simulation | threebody/energy | threebody/plot
tags: [figure8, verlet, dt-0.05]  # Startwert, Integrator, dt-<wert>; bei Auswertungen z. B. [analysis], bei Plots [figure]
```

- Gleiche Art von Job → gleicher `path`. Varianten unterscheiden sich über **Tags**, nicht über den path.
- Tags so wählen, dass `find_all`/`find_latest` der Auswertung sie eindeutig finden.
- Bei generierten Sweeps zusätzlich ein eindeutiger Tag pro Zelle (`cell/<name>`), damit das Skript
  idempotent ist (Vorbild: `aufgaben/bonus/sweep.py`).

### r3.yaml: Abhängigkeiten

Simulation (Paket von GitHub, `branch` wird beim Commit zum exakten Commit):

```yaml
dependencies:
  - repository: https://github.com/maxjhartung/jDPG-r3-Workshop.git
    branch: main
    destination: sim
```

Auswertung über **alle** passenden Simulationen (jeder Lauf erscheint als `runs/<job-id>/`):

```yaml
dependencies:
  - find_all: {path: threebody/simulation, tags: figure8}
    destination: runs
    recursive_checkout: false     # Abhängigkeiten der Simulationen nicht mitholen
  - repository: https://github.com/maxjhartung/jDPG-r3-Workshop.git
    branch: main
    destination: sim
```

Plot auf die **neueste** Auswertung (nur deren `output/`):

```yaml
dependencies:
  - find_latest: {path: threebody/energy}
    source: output
    destination: energy
```

Feste Abhängigkeit auf genau einen Job: `- job: <ID>` mit `destination` (und optional `source`).

Regeln:
- Vor dem Commit mit `r3 find -l -p <path> -t <tag>` prüfen, dass `find_latest`/`find_all` das
  Gewünschte finden. Findet die Abfrage nichts (oder das Falsche), **nicht committen**, sondern melden.
- `find_all` und `find_latest` werden **beim Commit** aufgelöst. Kommen später neue Simulationen dazu,
  muss die Auswertung (und danach der Plot) **neu committet** werden. Nicht kopieren, denselben Ordner
  noch einmal committen.
- Reihenfolge einhalten: erst Simulation, dann Auswertung, dann Plot. Wenn eine Auswertung Daten
  braucht, die noch nicht gerechnet sind, sag das im Abschluss (siehe unten), statt sie selbst zu rechnen.

### config.yaml (nur Simulationen)

Alle Parameter des Laufs, jede Zeile mit Kommentar. Keine Parameter fest in `run.py`.

```yaml
start: figure8        # figure8 | lagrange | pythagorean
integrator: verlet    # euler | verlet | rk4
dt: 0.05
t_end: 2000
save_every: 4
```

### run.py

- Liest Eingaben nur aus `config.yaml`, aus den Abhängigkeiten (`sim/`, `runs/`, `energy/` …) und
  schreibt **nur** nach `output/` (`Path("output").mkdir(exist_ok=True)`).
- Paket über `sys.path.insert(0, "sim")` einbinden, nicht installieren.
- Plots mit `matplotlib.use("Agg")`.
- Auswertungen schreiben eine kleine Tabelle (`output/summary.csv`) plus Daten je Lauf
  (`output/<job-id>.npz`). Plot-Jobs rechnen nichts neu, sie lesen nur die Auswertung.
- Am Ende eine kurze Zeile ausgeben, was geschrieben wurde.

### run.sh

Immer genau diese Vorlage verwenden (identisch mit `aufgaben/aufgabe-1/simulation/run.sh`), nur ein
zusätzlicher Schritt (z. B. `test_*.py` vor `run.py`) ist erlaubt:

```bash
#!/usr/bin/env bash
# Startet diesen Job:  bash $R3_REPOSITORY/jobs/<job-id>/run.sh
# r3 führt nichts aus. Dieses Skript holt eine Arbeitskopie, rechnet darin (run.py)
# und rendert danach den Bericht (report.qmd) nach output/report.html.
set -euo pipefail
cd "$(dirname "$0")"
job_id=$(basename "$(pwd)")                     # der Ordner heißt wie die Job-ID
export R3_JOB_ID="$job_id" R3_JOB_DIR="$(pwd)"  # damit der Bericht seine ID, Tags und Commits kennt
wd=$(mktemp -d)
trap 'chmod -R u+w "$wd"; rm -rf "$wd"' EXIT
r3 checkout "$job_id" "$wd/job"                 # Abhängigkeiten werden eingebunden
cd "$wd/job"
export QUARTO_PYTHON="$(command -v "${PYTHON:-python3}")"

"$QUARTO_PYTHON" run.py                         # 1. Daten nach output/ (zeigt in den Store)

if command -v quarto >/dev/null; then           # 2. Bericht aus den Daten in output/
  quarto render report.qmd --quiet
  mv report.html output/report.html
  echo "-> output/report.html  (in foreman: Job anklicken)"
else
  echo "quarto nicht gefunden: Bericht übersprungen, die Daten liegen trotzdem in output/"
fi
```

## report.qmd: Pflicht in jedem Job

Vorbild: `aufgaben/aufgabe-1/simulation/report.qmd` (Simulation), `aufgaben/aufgabe-2/energy/report.qmd`
(Auswertung), `aufgaben/aufgabe-2/plot/report.qmd` (Plot). Neue Berichte nach diesem Muster bauen.

Kopf (immer so):

```yaml
---
title: "<Simulation | Energie-Auswertung | Abbildung …>"
format:
  html:
    embed-resources: true
    code-fold: true
    toc: false
execute:
  warning: false
lang: de
jupyter: python3
---
```

Inhalt, in dieser Reihenfolge:

1. **Kasten „Was in diesem Job passiert“** (`::: {.callout-note}`): in Stichpunkten, was gerechnet
   wurde, mit welchen Parametern, wie viele Schritte/Läufe, und als letzter Punkt das **Ergebnis der
   Prüfungen** in einem Satz („alle 5 Prüfungen bestanden“ bzw. „nur 3 von 5 bestanden, bitte nicht auswerten!“).
2. **Ergebnisse**: Abbildung(en) und/oder Tabelle. Bei Plot-Jobs die Abbildung aus `output/` plus die
   Daten dahinter.
3. **Prüfungen (Sanity-Checks)** als Tabelle `| ✅/❌ | Prüfung | Was geprüft wurde |`.
4. **Herkunft (von r3 festgehalten)**: Job-ID, path, Tags, Paket-Commit bzw. IDs der eingebundenen Jobs,
   gelesen aus `$R3_JOB_DIR/metadata.yaml` und der eingefrorenen `$R3_JOB_DIR/r3.yaml`.
5. **Parameter**: `config.yaml` als Tabelle mit Bedeutung (bei Simulationen).

Regeln:
- Der Bericht **liest nur** Dateien aus `output/` (und die Abhängigkeiten). Er rechnet nichts Schweres
  neu und tippt keine Zahlen ab: jede Zahl im Text wird aus den Daten berechnet.
- Job-ID und Herkunft über `os.environ.get("R3_JOB_ID", "(Entwurf, nicht committet)")` und
  `Path(os.environ.get("R3_JOB_DIR", "."))`, damit der Bericht auch als Entwurf rendert.
- Sprache Deutsch, Dezimalkomma in Beschriftungen wo es die Vorlagen tun.

Mindest-Prüfungen je Job-Art:

| Job | Prüfungen |
|---|---|
| Simulation | Ausgabedatei existiert und ist nicht leer · bis `t_end` gerechnet · Anzahl gespeicherter Zeitpunkte = Schritte ÷ `save_every` + 1 · keine NaN/Inf · Parameter in der Datei = `config.yaml` · physikalisch: relativer Energiefehler am Ende unter einer im Bericht genannten Schwelle (als Warnung, nicht als Abbruch) |
| Auswertung | mindestens ein Lauf gefunden · jeder gefundene Lauf hat eine Zeile in `summary.csv` und eine Datei in `output/` · Läufe sind vergleichbar (gleicher Startwert, gleiches `t_end`) · keine NaN in der Tabelle |
| Plot | Abbildung existiert · jede Zeile der Auswertung ist als Kurve im Plot · die Auswertung, auf der der Plot beruht, ist in der Herkunft genannt |

## Ablauf für eine Anweisung

1. **Verstehen**: Welche Job-Art(en)? Neu oder Variante eines bestehenden? Soll ausgeführt werden
   (nur wenn ausdrücklich gesagt)?
2. **Bestand prüfen**: `r3 find -l -p '<path>'`. Gibt es die Variante schon (gleiche Tags), nicht
   doppelt anlegen, sondern die vorhandene ID melden.
3. **Ordner anlegen**: bei einer Variante den Vorlagen-Ordner kopieren
   (`cp -r <vorlage> jobs/<neu>` ohne `output/`, `sim/`, `runs/`, `__pycache__/`) und **nur** das
   Verlangte ändern, meist genau ein Parameter in `config.yaml` plus passende Tags in `metadata.yaml`.
   Sonst alle sechs Dateien nach den Vorlagen oben.
4. **Vor dem Commit prüfen** (ohne zu rechnen):
   - Syntax aller `.py` prüfen, ohne `__pycache__` zu erzeugen:
     `python3 -c "import ast,sys; [ast.parse(open(f).read(), f) for f in sys.argv[1:]]" *.py`
   - alle YAML-Dateien parsen: `python3 -c "import yaml,sys; [yaml.safe_load(open(f)) for f in sys.argv[1:]]" *.yaml`
   - `bash -n run.sh`
   - `report.qmd` vorhanden und mit Prüfungen-Abschnitt
   - kein `output/` oder `__pycache__/` im Ordner
   - Abfragen in `r3.yaml` mit `r3 find` gegengeprüft
5. **Committen**: `r3 commit <ordner>` → ID merken. Wenn der Commit fehlschlägt, Fehlermeldung lesen,
   Ursache im Ordner beheben, erneut committen. Nicht an r3 oder am Store herumbasteln.
6. **Nur wenn ausdrücklich verlangt: ausführen**
   - `bash $R3_REPOSITORY/jobs/<ID>/run.sh 2>&1 | tee /tmp/r3-<ID>.log`
   - Lange Läufe (mehr als ein paar Minuten) im Hintergrund starten und das Log beobachten.
   - Danach prüfen, dass `$R3_REPOSITORY/jobs/<ID>/output/report.html` existiert, und die
     Prüfungen-Tabelle aus dem Bericht bzw. die Ausgabe zusammenfassen.
   - Bei mehreren Jobs in Abhängigkeitsreihenfolge ausführen. Wenn eine Auswertung neue Läufe
     einbeziehen soll: Läufe ausführen, **dann** Auswertung neu committen und ausführen, dann Plot.
   - Schlägt ein Lauf fehl: nicht noch einmal blind starten. Log lesen, Ursache melden; wenn es ein
     Fehler im Job ist, Ordner korrigieren und **neu committen** (neue ID), alten Job nicht löschen.
7. **Abschluss melden** (siehe unten).

## Abschluss-Meldung

Am Ende immer eine kurze Tabelle:

| Ordner | Job-ID | path | Tags | ausgeführt? | Prüfungen |
|---|---|---|---|---|---|
| `jobs/sim-figure8-rk4` | `1a2b…` | `threebody/simulation` | `figure8 rk4 dt-0.05` | nein | – |

Dazu, falls nicht ausgeführt, die fertigen Befehle zum Ausführen in der richtigen Reihenfolge:

```bash
bash $R3_REPOSITORY/jobs/<ID>/run.sh
```

und ein Hinweis, wenn danach Auswertung/Plot neu committet werden müssen, damit sie die neuen Läufe
sehen. Ergebnisse ansehen: `foreman --port 8080`, dann http://localhost:8080 → Job → **Report**.

## Verboten ohne ausdrückliche Anweisung

- Jobs ausführen (`run.sh`, `run.py` direkt, `quarto render` auf echten Daten)
- `r3 remove`, `r3 edit`, Änderungen im Store `$R3_REPOSITORY/`
- bestehende Job-Ordner überschreiben, die als Vorlage oder in Aufgaben dienen (`aufgaben/`); stattdessen kopieren
- Pakete installieren, `git push`, `git commit`
- Parameter „verbessern“, die nicht verlangt waren (z. B. dt oder t_end ändern)
