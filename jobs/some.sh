set -u
export ONLY="a removed one is asked for though it stays down
one whose entry says no roles has every one
one that somebody stopped is said to hang
nobody hears why it is tried no more
that its removal can't be read is said at each beat
no server's own word counts"

export GOGC=60; date +%T; RED=0
PKGS="" python3 rig/breaks/one.py breaks_all 0/1 2>&1 | stdbuf -oL cut -c1-700; [ ${PIPESTATUS[0]} = 0 ] || RED=1; date +%T
git status --short | grep -v '^??' | head -5
exit $RED
