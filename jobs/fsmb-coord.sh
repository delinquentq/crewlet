set -u
export GOGC=60; date +%T; RED=0
PKGS="./internal/coord/kv/ ./internal/coord/memory/" ONLY="a copy is whatever is held
the copied aren't counted
a report names them all
a damaged file is left behind
the twin tells no watch
the names of the last window come again" python3 rig/breaks/one.py breaks_fsm 0/1 2>&1 | stdbuf -oL cut -c1-700; [ ${PIPESTATUS[0]} = 0 ] || RED=1; date +%T
git status --short | grep -v '^??' | head -5
exit $RED
