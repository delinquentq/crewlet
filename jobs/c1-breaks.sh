set -u
export GOGC=60; date +%T; RED=0
python3 rig/breaks/one.py breaks_next 0/1 2>&1 | stdbuf -oL cut -c1-700; [ ${PIPESTATUS[0]} = 0 ] || RED=1; date +%T
exit $RED
