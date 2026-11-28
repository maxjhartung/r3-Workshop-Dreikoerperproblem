# Aufgabe 3: Eine Variante statt Überschreiben (Folie 32, ca. 5 Min.)

`sim-rk4/` ist eine Kopie von `aufgabe-1/simulation`, bei der genau ein Parameter anders ist:

| Datei | Änderung |
|---|---|
| `config.yaml` | `integrator: rk4` statt `verlet` |
| `metadata.yaml` | Tags `[figure8, rk4, dt-0.05]` |

Alles andere ist identisch. So hättet ihr den Ordner auch selbst erstellt:
`cp -r aufgabe-1/simulation sim-rk4`, dann die zwei Dateien anpassen.

## Schritte (im Ordner `aufgaben/`)

```bash
r3 commit aufgabe-3/sim-rk4 && bash $R3_REPOSITORY/jobs/<ID>/run.sh
r3 commit aufgabe-2/energy  && bash $R3_REPOSITORY/jobs/<ID>/run.sh   # findet jetzt beide Läufe
r3 commit aufgabe-2/plot    && bash $R3_REPOSITORY/jobs/<ID>/run.sh
r3 find -p threebody/energy -l                 # zwei Auswertungen, die alte unverändert
```

In foreman unter **Browse → threebody → plot → 2 revisions** liegen jetzt zwei Plot-Jobs.
Der alte Bericht zeigt eine Kurve, der neue zwei.

Energie und Plot werden **nicht kopiert**, sondern derselbe Ordner wird noch einmal committet.
Das ergibt neue Jobs mit neuen IDs, die beide Simulationen kennen. Die alten bleiben, wie sie waren.

## Fragen

- Welcher Integrator hält die Energie über lange Zeit?
- Wo kreuzen sich die Kurven? (RK4 ist anfangs genauer, liegt aber ab t ≈ 1250 über Verlet.)
- Wer nur bis t = 100 rechnet, zieht welchen Schluss?
