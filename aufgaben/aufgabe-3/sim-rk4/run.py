"""Startet die Simulation mit den Parametern aus config.yaml."""
import sys

import yaml

sys.path.insert(0, "sim")          # das Paket threebody aus der Git-Abhängigkeit
from threebody.cli import main

config = yaml.safe_load(open("config.yaml"))
args = [f"--{key.replace('_', '-')}={value}" for key, value in config.items()]
main(args + ["--output", "output/trajectory.npz"])
