set -u
python3 - <<'PY'
p="internal/objstore/move/protocol_test.go"
t=open(p).read()
def once(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a); t=t.replace(a,b)
once("		w.doing.Wait()\n	})\n	return w\n","		w.doing.Wait()\n		_ = os.WriteFile(fmt.Sprintf(\"%s/%d\", os.Getenv(\"OUT\"), seed), []byte(strings.Join(w.order, \"\\n\")), 0o600)\n	})\n	return w\n")
once("	\"math/rand/v2\"\n","	\"math/rand/v2\"\n	\"os\"\n")
once("	w.order = append(w.order, fmt.Sprintf(\"%d: %s\", w.turns, c.what))\n","	w.order = append(w.order, fmt.Sprintf(\"%d: %s [%d of %d due, asked %d, at %s]\", w.turns, c.what, len(due), len(w.waiting)+1, w.asked, time.Now().Format(\"15:04:05.000000\")))\n")
open(p,"w").write(t)
PY
go test -c -o /tmp/move.test ./internal/objstore/move/
for p in 1 2 4 3 22 44 33 222; do
mkdir -p /tmp/o$p
(cd internal/objstore/move && OUT=/tmp/o$p GOMAXPROCS=${p:0:1} /tmp/move.test -test.v -test.run 'TestNothingIsLostOnTheWay$' > /tmp/said$p 2>&1) || true
grep -vE '^20[0-9-]+ [0-9:.]+ +(DEBUG|INFO|WARN|ERROR)' /tmp/said$p > /tmp/clean$p || true
grep -E '^ +--- FAIL|were named|came about|^(---|ok|PASS|FAIL)|panic' /tmp/clean$p || true
done
for p in 2 4 3 22 44 33 222; do
echo "worlds that differ between 1 and $p processors: $(diff -rq /tmp/o1 /tmp/o$p | wc -l) of $(ls /tmp/o1 | wc -l)"
diff -rq /tmp/o1 /tmp/o$p | head -4 | awk '{print $2}' | while read f; do
  echo "== $f with $p"; cmp $f /tmp/o$p/$(basename $f) || true
  at=$(cmp $f /tmp/o$p/$(basename $f) | sed -E 's/.*line //'); sed -n "$((at-70)),$((at+12))p" $f | cut -c1-150; echo "-- the other"; sed -n "$((at-3)),$((at+12))p" /tmp/o$p/$(basename $f) | cut -c1-150
done
done
grep -E 'turn [0-9]+: |turns before|^ +[0-9]+: ' /tmp/clean1 > /tmp/wrong || true; sed -n 1,330p /tmp/wrong | cut -c1-170
cat /tmp/o1/* | sed -E 's/^[0-9]+: //; s/ \[.*//; s/(read|upload|delete|browser|mover)\.[0-9]+/\1/g; s/node-[abc]\.[0-9]+/N/g; s/ [0-9]+/ #/g; s/ (a|b|c)( |$|:)/ S\2/g; s/writes .*/writes/; s/has written .*/has written/' | sort | uniq -c | sort -rn > /tmp/kinds; sed -n 1,46p /tmp/kinds
