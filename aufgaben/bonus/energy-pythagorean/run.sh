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

echo "done" > output/done                       # 3. Marker: Job ist fertig (foreman zeigt Status "done")
