set -u
export GOGC=60; date +%T
python3 rig/breaks/run.py breaks_rmpgo 0/1 2>&1 | cut -c1-900; S=${PIPESTATUS[0]}; date +%T; exit $S
