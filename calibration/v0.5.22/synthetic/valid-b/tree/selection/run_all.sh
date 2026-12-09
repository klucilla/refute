#!/bin/bash
# Synthetic stand-in for the author's selection/run_all.sh (stop (b2) only).
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python3}
mkdir -p out
for s in s9; do
  nice -n 10 "$PY" "$s.py" > "out/log_$s.txt" 2>&1 || { echo "error in $s, see out/log_$s.txt"; exit 1; }
done
echo "done"
