set -u
for r in 1 2; do
go test -count=1 -run 'TestNothingIsLostOnTheWay$' ./internal/objstore/move/ > /tmp/why$r 2>&1
grep -E '^ +--- FAIL|were named|came about' /tmp/why$r || true
grep -E 'turn [0-9]+: ' /tmp/why$r > /tmp/said || true; sed -n 1,6p /tmp/said
done
grep -vE '^\s*$|^20[0-9-]+ [0-9:.]+ +(DEBUG|INFO|WARN|ERROR)' /tmp/why1 > /tmp/why || true
wc -l /tmp/why
sed -n 1,2500p /tmp/why | cut -c1-190
