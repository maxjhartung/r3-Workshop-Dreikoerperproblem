"""Erzeugt aus der Vorlage jobs/simulation einen Job pro Parameter-Kombination und
committet ihn. Schon vorhandene Kombinationen werden übersprungen (eindeutiger Tag
pro Zelle), man kann das Skript also beliebig oft starten.

    python3 sweep.py
"""
import shutil
import subprocess
from pathlib import Path

import yaml

TEMPLATE = Path(__file__).parent.parent / "aufgabe-1" / "simulation"
TARGET = Path(__file__).parent / "generated"

# Welcher Integrator taugt für Langzeitsimulationen?
# rk4 mit dt = 0.1 braucht pro Zeiteinheit genauso viele Kraftauswertungen wie verlet mit 0.05.
CELLS = [("euler", 0.05), ("verlet", 0.05), ("rk4", 0.05), ("rk4", 0.1)]

for integrator, dt in CELLS:
    name = f"figure8-{integrator}-dt{dt:g}"
    cell_tag = f"cell/{name}"
    existing = subprocess.run(["r3", "find", "-t", cell_tag],
                              capture_output=True, text=True, check=True).stdout.split()
    if existing:
        print(f"{name:28s} schon committet: {existing[0]}")
        continue
    job = TARGET / name
    shutil.rmtree(job, ignore_errors=True)
    shutil.copytree(TEMPLATE, job, ignore=shutil.ignore_patterns("output", "sim", "__pycache__"))
    config = yaml.safe_load(open(TEMPLATE / "config.yaml"))
    config.update(integrator=integrator, dt=dt)
    yaml.safe_dump(config, open(job / "config.yaml", "w"), sort_keys=False)
    yaml.safe_dump({"path": "threebody/simulation",
                    "tags": ["figure8", integrator, f"dt-{dt:g}", cell_tag],
                    "versions": [{"version": "1.0.0",
                                  "comment": f"Sweep-Zelle: {integrator}, dt {dt:g}"}]},
                   open(job / "metadata.yaml", "w"), sort_keys=False)
    result = subprocess.run(["r3", "commit", str(job)], capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit(f"r3 commit {job} ist fehlgeschlagen:\n{result.stderr}")
    job_id = result.stdout.strip().split()[-1]
    print(f"{name:28s} committet:      {job_id}")
