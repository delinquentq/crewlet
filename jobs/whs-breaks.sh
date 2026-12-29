set -u
export GOGC=60; date +%T; RED=0
PKGS="./internal/objstore/move/" ONLY="in a world, a put goes by what the node heard
in a world, what is nowhere is answered at once
in a world, no answer means that it is nowhere
in a world, a closed store is looked into
in a world, a pass of an earlier record counts
in a world, no store is ever closed
in a world, a pass copies between the stores of the record before
in a world, an object is asked for before it is stored
a pass copies in any order
what is held otherwise is copied in any order
in a world, a client's upload is taken to be in the only store
a turn is handed out while somebody goes on
two movers are called the same" python3 rig/breaks/one.py breaks_c1b 0/1 2>&1 | stdbuf -oL cut -c1-700; [ ${PIPESTATUS[0]} = 0 ] || RED=1; date +%T
exit $RED
