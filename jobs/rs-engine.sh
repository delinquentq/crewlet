set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go test -count=1 -race -timeout 20m -v -run "Restor|Backup|Copy|Copied|Copies|Object|Files|Bucket|Record|Room" ./internal/engine > /tmp/engine.log 2>&1; R=$?
grep -E '^(--- FAIL|ok|FAIL|panic)' /tmp/engine.log | head -60; grep -c '^--- PASS' /tmp/engine.log; show engine $R 260
exit $RED
