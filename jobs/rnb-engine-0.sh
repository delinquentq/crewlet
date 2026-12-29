set -u
export GOGC=60; date +%T; RED=0
PKGS="./internal/engine/" ONLY="an address is stamped at each look
an address that is no good any more is said
why a store doesn't open is left out" python3 rig/breaks/one.py breaks_rn 0/1 2>&1 | stdbuf -oL cut -c1-700; [ ${PIPESTATUS[0]} = 0 ] || RED=1; date +%T
exit $RED
