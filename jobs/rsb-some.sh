set -u
export GOGC=60; date +%T; RED=0
PKGS="./internal/engine/" ONLY="nothing on another's broker counts
the room is asked for once the broker runs alone
files go into no bucket on the broker
the room is never asked for once the broker runs
the bucket is made with any ceiling
a bucket that just fits is refused
a bucket that doesn't fit is tried
streams that don't fit are tried
a record of several stores stays" python3 rig/breaks/one.py breaks_rs 0/1 2>&1 | stdbuf -oL cut -c1-700; [ ${PIPESTATUS[0]} = 0 ] || RED=1; date +%T
exit $RED
