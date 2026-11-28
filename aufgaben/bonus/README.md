# Bonus (für die Schnellen)

Alle Befehle im Ordner `aufgaben/`. Auch hier schreibt jeder Job einen Quarto-Bericht
(`output/report.html`), in foreman unter **Report** zu sehen.

## 1. Die ganze Forschungsfrage: `sweep.py`

Erzeugt aus `aufgabe-1/simulation` vier Simulationen (Euler 0,05 · Verlet 0,05 · RK4 0,05 · RK4 0,1)
unter `bonus/generated/` und committet sie. Schon vorhandene Kombinationen werden übersprungen.

```bash
python3 bonus/sweep.py
for id in $(r3 find -p threebody/simulation); do
  [ -e "$R3_REPOSITORY/jobs/$id/output/trajectory.npz" ] || bash "$R3_REPOSITORY/jobs/$id/run.sh"
done
r3 commit aufgabe-2/energy && bash $R3_REPOSITORY/jobs/<ID>/run.sh
r3 commit aufgabe-2/plot   && bash $R3_REPOSITORY/jobs/<ID>/run.sh
```

Bei gleichem Rechenaufwand (RK4 mit doppeltem dt) ist Verlet etwa hundertmal besser.

## 2. Andere Startwerte: das pythagoreische Problem

`sim-pythagorean/` (Massen 3, 4, 5 starten in Ruhe, enge Begegnungen) und
`energy-pythagorean/` (find_all mit Tag `pythagorean` statt `figure8`).

```bash
r3 commit bonus/sim-pythagorean    && bash $R3_REPOSITORY/jobs/<ID>/run.sh
r3 commit bonus/energy-pythagorean && bash $R3_REPOSITORY/jobs/<ID>/run.sh
r3 commit aufgabe-2/plot           && bash $R3_REPOSITORY/jobs/<ID>/run.sh   # find_latest nimmt die neueste Energie
```

Ein fester Zeitschritt versagt bei engen Begegnungen. Woran sieht man es? (Der Energiefehler
springt bei einer Begegnung auf ein Vielfaches der Gesamtenergie.)

Wer will: `start: lagrange` in einer weiteren Kopie ausprobieren (Tag `lagrange` nicht vergessen).

## 3. Ein Fehler im Code: was ist betroffen?

Den Paket-Commit aus der eingefrorenen `r3.yaml` einer Simulation nehmen:

```bash
python3 bonus/mark_bug.py <commit> bug/test
r3 rebuild-index && r3 find -t bug/test -l
r3 remove <ID einer Simulation>    # wird verweigert: Energie und Plot bauen darauf auf
```
