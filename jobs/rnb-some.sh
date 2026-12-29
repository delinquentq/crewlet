set -u
export GOGC=60; date +%T; RED=0
PKGS="./internal/engine/" ONLY="what else keeps a node from the next store is left out
its memory keeps no node from the next store
its backups keep no node from the next store
the memory is judged without the stores that it has" python3 rig/breaks/one.py breaks_rn 0/1 2>&1 | stdbuf -oL cut -c1-700; [ ${PIPESTATUS[0]} = 0 ] || RED=1; date +%T
exit $RED
