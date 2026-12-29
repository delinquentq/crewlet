set -u
for r in 1 2; do
go test -count=1 -run 'TestNothingIsLostOnTheWay$' ./internal/objstore/move/ > /tmp/why$r 2>&1
grep -E '^ +--- FAIL|were named|came about' /tmp/why$r
grep -E 'turn [0-9]+: ' /tmp/why$r | head -6
done
grep -vE '^\s*$' /tmp/why1 | cut -c1-170 | head -1500
