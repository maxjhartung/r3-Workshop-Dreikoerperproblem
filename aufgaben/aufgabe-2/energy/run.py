"""Berechnet für jede Simulation den relativen Energiefehler |E(t) - E(0)| / |E(0)|."""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "sim")
from threebody import energy, load_trajectory

Path("output").mkdir(exist_ok=True)
rows = []
for run in sorted(Path("runs").iterdir()):              # runs/<job-id>/
    d = load_trajectory(run / "output" / "trajectory.npz")
    E = energy(d["x"], d["v"], d["m"], d["G"])
    rel = np.abs((E - E[0]) / E[0])
    np.savez(f"output/{run.name}.npz", t=d["t"], rel_error=rel)
    info = d["info"]
    steps_per_time = 1 / info["dt"]
    evals = {"euler": 1, "verlet": 2, "rk4": 4}.get(info["integrator"], float("nan"))
    rows.append({"job": run.name, "integrator": info["integrator"], "dt": info["dt"],
                 "t_end": info["t_end"], "force_evals_per_time": evals * steps_per_time,
                 "error_t100": float(rel[d["t"] <= 100].max()),
                 "error_max": float(rel.max())})

with open("output/summary.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
for r in rows:
    print(f"{r['integrator']:7s} dt={r['dt']:<5g} Fehler bis t=100: {r['error_t100']:.1e}  "
          f"bis Ende: {r['error_max']:.1e}")
