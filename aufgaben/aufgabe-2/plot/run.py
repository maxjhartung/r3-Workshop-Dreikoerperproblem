"""Abbildung: Energiefehler über die Zeit, ein Lauf pro Kurve. Rechnet nichts neu."""
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

NAMES = {"euler": "Euler", "verlet": "Verlet", "rk4": "RK4"}
rows = list(csv.DictReader(open("energy/summary.csv")))
rows.sort(key=lambda r: -float(r["error_max"]))

fig, ax = plt.subplots(figsize=(7, 4))
for r in rows:
    d = np.load(f"energy/{r['job']}.npz")
    name = NAMES.get(r["integrator"], r["integrator"])
    label = f"{name} · dt {float(r['dt']):g}".replace(".", ",")
    worst_so_far = np.maximum.accumulate(d["rel_error"])   # größter Fehler bis t
    ax.semilogy(d["t"][1:], worst_so_far[1:], lw=2, label=label)
if ax.get_xlim()[1] > 100:                                # bis hier reicht ein kurzer Test
    ax.axvline(100, color="#999999", ls="--", lw=1)
    ax.text(100, ax.get_ylim()[1], " t = 100", va="top", fontsize=9, color="#666666")
ax.set_xlabel("Zeit")
ax.set_ylabel("Energiefehler")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, loc="lower right")
fig.savefig("output/energy_error.png", dpi=150, bbox_inches="tight")
print("-> output/energy_error.png")
