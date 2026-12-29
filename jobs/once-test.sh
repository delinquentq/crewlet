set -u
go test -count=1 -race ./internal/config > /tmp/config.log 2>&1; echo "unbroken: $?"; tail -3 /tmp/config.log | cut -c1-200
python3 - <<'PY'
f = "internal/config/objects.go"
t = open(f).read()
old = "	if len(p) > 0 {\n		return p.err()\n	}\n	recorded, err"
assert t.count(old) == 1
open(f, "w").write(t.replace(old, "	recorded, err"))
PY
go test -count=1 -run TestAnObjectStoreFitsTheFleetsRecordOfIt ./internal/config > /tmp/broken.log 2>&1; echo "broken: $?"; grep -E '^ *--- FAIL|_test\.go:[0-9]+' /tmp/broken.log | cut -c1-300
