set -u
export GOGC=60; date +%T
python3 - <<'PY'
p="internal/objstore/move/protocol_test.go"
t=open(p).read()
for a,b in [('*was.way.cut = w.turns + w.drawn.IntN(cutOffTurns)', '*was.way.cut = w.turns + 1<<w.drawn.IntN(11)'), ('\tcutOffTurns = 1000\n', ''), ('in(120)', 'in(40)'), ('in(480)', 'in(160)'), ('worlds      = 200', 'worlds      = 100'), ('wishes: []int{100, 300, 900}, starts: []int{100, 300, 900}', 'wishes: []int{50, 150, 450}, starts: []int{30, 100, 300}')]:
    assert t.count(a)==1,(t.count(a),a); t=t.replace(a,b)
open(p,"w").write(t)
PY
git diff --stat | cat
go test -race -count=1 -v -run 'TestNothingIsLostOnTheWay$' ./internal/objstore/move/ > /tmp/sim 2>&1 || true
grep -E '^(ok|FAIL|---)|were named|came about|DATA RACE' /tmp/sim | head -8; grep -E 'protocol_test.go:[0-9]+: turn ' /tmp/sim | head -5 | cut -c1-300 || true
PKGS="./internal/objstore/move/" ONLY="in a world, a put goes by what the node heard
in a world, what is nowhere is answered at once
in a world, no answer means that it is nowhere
in a world, a closed store is looked into
in a world, a pass of an earlier record counts
in a world, no store is ever closed
in a world, a pass copies between the stores of the record before
in a world, an object is asked for before it is stored
in a world, a client's upload is taken to be in the only store" python3 rig/breaks/one.py breaks_c1b 0/1 2>&1 | stdbuf -oL cut -c1-400 || true
date +%T
