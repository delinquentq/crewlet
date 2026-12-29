set -u
export GOGC=60; date +%T; RED=0
PKGS="!./internal/engine/" ONLY="a backup asks nobody whether the files are still there
a bucket's last reading stays once the files left it" python3 rig/breaks/one.py breaks_mv 0/1 2>&1 | stdbuf -oL cut -c1-700; [ ${PIPESTATUS[0]} = 0 ] || RED=1; date +%T
exit $RED
