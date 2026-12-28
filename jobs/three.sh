set -u
export GOGC=60; date +%T
export ONLY=$'either loss is the other\none that went is judged as one that didn\'t\none that went before it has the data'
python3 rig/breaks/one.py breaks_rep 0/1 2>&1 | stdbuf -oL cut -c1-700; S=${PIPESTATUS[0]}; date +%T; exit $S
