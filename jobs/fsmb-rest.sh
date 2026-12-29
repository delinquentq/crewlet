set -u
export GOGC=60; date +%T; RED=0
PKGS="!./internal/engine/ !./internal/config/ !./internal/coord/kv/ !./internal/coord/memory/ !./internal/objstore/move/" ONLY="" python3 rig/breaks/one.py breaks_fsm 0/1 2>&1 | stdbuf -oL cut -c1-700; [ ${PIPESTATUS[0]} = 0 ] || RED=1; date +%T
git status --short | grep -v '^??' | head -5
exit $RED
