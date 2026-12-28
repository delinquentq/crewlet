set -u
export ONLY="one that gave its copies up is told that none is
one that is removed again counts as gone
it lapses at once
one whose engine can't run is heard
whoever does without its roles does without its copies
nobody hears that it stays out
nobody writes that it lapsed
what was given up of a dead node stays so"

export GOGC=60; date +%T; RED=0
PKGS="" python3 rig/breaks/one.py breaks_all 0/1 2>&1 | stdbuf -oL cut -c1-700; [ ${PIPESTATUS[0]} = 0 ] || RED=1; date +%T
git status --short | grep -v '^??' | head -5
exit $RED
