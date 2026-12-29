set -u
F=internal/objstore/move/protocol_test.go
python3 - <<'PY'
p="internal/objstore/move/protocol_test.go"
t=open(p).read()
def once(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a); t=t.replace(a,b)
once("	w.order = append(w.order, c.what)\n","	w.order = append(w.order, fmt.Sprintf(\"%d: %s\", w.turns, c.what))\n")
once("w.order[max(0, len(w.order)-150):]","w.order")
open(p,"w").write(t)
PY
go test -count=1 -run 'TestNothingIsLostOnTheWay$' ./internal/objstore/move/ > /tmp/why 2>&1
grep -E '^ +--- FAIL' /tmp/why
grep -E 'turn [0-9]+: ' /tmp/why | head -5
awk '/the last of|the turns before/{on=1} on' /tmp/why | grep -E '^ +[0-9]+: ' | awk -F: '{gsub(/ /,"",$1); if ($1+0 <= 720) print}' | cut -c1-150
