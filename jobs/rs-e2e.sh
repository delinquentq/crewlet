set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go test -count=1 -race -timeout 14m -v -run "TestARestoredNodeServesEveryRefWhole" ./internal/e2e > /tmp/e2e.log 2>&1; R=$?
grep -E '^ *(--- |ok|FAIL|panic)' /tmp/e2e.log | head -40; show e2e $R 200
exit $RED
