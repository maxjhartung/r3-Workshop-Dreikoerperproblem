"""Zeitschritt-Studie: relativer Energiefehler |E(t) - E(0)| / |E(0)| je Lauf und die
beobachtete Konvergenzordnung p (Fehler ∝ dt^p) zwischen benachbarten Zeitschritten."""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "sim")
from threebody import energy, load_trajectory

Path("output").mkdir(exist_ok=True)
runs = sorted(Path("runs").iterdir())                    # runs/<job-id>/
missing = [r.name for r in runs if not (r / "output" / "trajectory.npz").exists()]
if missing:
    sys.exit("Diese Simulationen sind noch nicht gerechnet, bitte zuerst ausführen:\n"
             + "\n".join(f"  bash $R3_REPOSITORY/jobs/{job}/run.sh" for job in missing))

rows = []
for run in runs:
    d = load_trajectory(run / "output" / "trajectory.npz")
    E = energy(d["x"], d["v"], d["m"], d["G"])
    rel = np.abs((E - E[0]) / E[0])
    np.savez(f"output/{run.name}.npz", t=d["t"], rel_error=rel)
    info = d["info"]
    evals = {"euler": 1, "verlet": 2, "rk4": 4}.get(info["integrator"], float("nan"))
    rows.append({"job": run.name, "start": info.get("start", "?"), "integrator": info["integrator"],
                 "dt": info["dt"], "t_end": info["t_end"], "save_every": info.get("save_every", 1),
                 "force_evals_per_time": evals / info["dt"],
                 "error_t100": float(rel[d["t"] <= 100].max()),
                 "error_max": float(rel.max()),
                 "error_end": float(rel[-1])})
rows.sort(key=lambda r: r["dt"])


def observed_order(small, large, key):
    """p aus F(dt_large) / F(dt_small) = (dt_large / dt_small)^p"""
    with np.errstate(all="ignore"):
        return float(np.log(np.float64(large[key]) / small[key]) / np.log(large["dt"] / small["dt"]))


CONV_FIELDS = ["dt_small", "dt_large", "job_small", "job_large", "order_t100", "order_max"]
conv = [{"dt_small": a["dt"], "dt_large": b["dt"], "job_small": a["job"], "job_large": b["job"],
         "order_t100": observed_order(a, b, "error_t100"), "order_max": observed_order(a, b, "error_max")}
        for a, b in zip(rows, rows[1:]) if b["dt"] != a["dt"]]

for path, table, fields in [("output/summary.csv", rows, list(rows[0])),
                            ("output/convergence.csv", conv, CONV_FIELDS)]:
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(table)

for r in rows:
    print(f"{r['integrator']:7s} dt={r['dt']:<6g} Fehler bis t=100: {r['error_t100']:.1e}  "
          f"bis Ende: {r['error_max']:.1e}")
for c in conv:
    print(f"dt {c['dt_small']:g} -> {c['dt_large']:g}: Ordnung p = {c['order_max']:.2f} (gesamt), "
          f"{c['order_t100']:.2f} (bis t=100)")
print(f"-> output/summary.csv, output/convergence.csv und {len(rows)} x output/<job-id>.npz")
