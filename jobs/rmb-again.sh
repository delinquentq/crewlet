set -u
export GOGC=60; date +%T; RED=0
PKGS="" python3 rig/breaks/run.py breaks_rmr 0/1 2>&1 | stdbuf -oL cut -c1-900; [ ${PIPESTATUS[0]} = 0 ] || RED=1; date +%T
exit $RED
