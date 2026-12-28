set -u
export GOGC=60; date +%T; RED=0
PKGS="./internal/engine/" python3 rig/breaks/one.py breaks_all 3/4 2>&1 | stdbuf -oL cut -c1-700; [ ${PIPESTATUS[0]} = 0 ] || RED=1; date +%T
git status --short | grep -v '^??' | head -5
exit $RED
