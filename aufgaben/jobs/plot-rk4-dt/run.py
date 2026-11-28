"""Abbildung zur Zeitschritt-Studie. Links: Energiefehler über die Zeit, ein Lauf pro Kurve.
Rechts: größter Fehler über dt (log-log) mit der beobachteten Ordnung. Rechnet nichts neu."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

Path("output").mkdir(exist_ok=True)
rows = sorted(csv.DictReader(open("energy/summary.csv")), key=lambda r: float(r["dt"]))
conv = list(csv.DictReader(open("energy/convergence.csv")))
de = lambda n: f"{n:g}".replace(".", ",")
EXPECTED_ORDER = {"euler": 1, "verlet": 2, "rk4": 4}
integrators = {r["integrator"] for r in rows}
p_expected = EXPECTED_ORDER.get(integrators.pop()) if len(integrators) == 1 else None

# eine Farbe (blau), hell = kleiner Zeitschritt, dunkel = großer Zeitschritt
RAMP = ["#86b6ef", "#3987e5", "#256abf", "#184f95", "#0d366b"]
if len(rows) <= len(RAMP):
    colors = [RAMP[i] for i in np.linspace(0, len(RAMP) - 1, len(rows)).round().astype(int)]
else:
    colors = list(plt.cm.Blues(np.linspace(0.4, 0.95, len(rows))))
INK, MUTED = "#333333", "#777777"

fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.2))
drawn, floor = [], []
for r, color in zip(rows, colors):
    d = np.load(f"energy/{r['job']}.npz")
    worst_so_far = np.maximum.accumulate(d["rel_error"])   # größter Fehler bis t
    left.semilogy(d["t"][1:], worst_so_far[1:], lw=2, color=color, label=f"dt {de(float(r['dt']))}")
    drawn.append(r["job"])
    later = worst_so_far[(d["t"] >= 1) & (worst_so_far > 0)]
    floor += list(later[:1])                                # Fehler ab t = 1 (davor nur Rundungsrauschen)
if floor:
    left.set_ylim(bottom=min(floor) / 10)
left.set_xlabel("Zeit")
left.set_ylabel("größter Energiefehler bis t")
left.set_title("Fehler über die Zeit", fontsize=10, color=INK)
left.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=min(len(rows), 5),
            fontsize=9)

dt = np.array([float(r["dt"]) for r in rows])
err_max = np.array([float(r["error_max"]) for r in rows])
err_100 = np.array([float(r["error_t100"]) for r in rows])
right.loglog(dt, err_max, "o-", lw=2, ms=7, color="#184f95", label="ganze Laufzeit")
right.loglog(dt, err_100, "o-", lw=2, ms=7, color="#86b6ef", label="bis t = 100")
values = np.concatenate([err_max, err_100])
values = values[np.isfinite(values) & (values > 0)]
if p_expected:                                              # Hilfslinie durch den kleinsten Zeitschritt
    guide = np.geomspace(dt.min(), dt.max(), 50)
    right.loglog(guide, err_max[0] * (guide / dt[0]) ** p_expected, ls="--", lw=1, color=MUTED,
                 label=f"∝ dt^{p_expected} (erwartet)")
for c in conv:                                               # beobachtete Ordnung an jedes Teilstück
    a, b = float(c["dt_small"]), float(c["dt_large"])
    ea, eb = (err_max[np.isclose(dt, a)][0], err_max[np.isclose(dt, b)][0])
    right.annotate(f"p = {float(c['order_max']):.1f}".replace(".", ","), (np.sqrt(a * b), np.sqrt(ea * eb)),
                   xytext=(6, -12), textcoords="offset points", fontsize=8, color=MUTED)
if len(values):                                              # Hilfslinie darf die Achse nicht strecken
    right.set_ylim(values.min() / 5, values.max() * 5)
right.set_xlabel("Zeitschritt dt")
right.set_ylabel("größter Energiefehler")
right.set_title("Fehler über den Zeitschritt", fontsize=10, color=INK)
right.legend(frameon=False, loc="upper left", fontsize=9)

for ax in (left, right):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(True, which="major", color="#eeeeee", lw=0.8)
    ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig("output/energy_error_dt.png", dpi=150, bbox_inches="tight")
json.dump({"curves": drawn, "points": [r["job"] for r in rows]}, open("output/curves.json", "w"), indent=1)
print(f"-> output/energy_error_dt.png ({len(drawn)} Kurven), output/curves.json")
