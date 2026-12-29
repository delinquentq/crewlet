set -u
export GOGC=60; date +%T; RED=0
PKGS="!./internal/engine/" ONLY="" python3 rig/breaks/one.py breaks_rnx 0/1 2>&1 | stdbuf -oL cut -c1-700; [ ${PIPESTATUS[0]} = 0 ] || RED=1; date +%T
exit $RED
