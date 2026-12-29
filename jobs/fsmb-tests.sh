set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go vet ./internal/objstore/move/ > /tmp/vet.log 2>&1; show vet $? 60
go test -race -count=1 -v -timeout 10m ./internal/objstore/move/ > /tmp/move.log 2>&1; show move $? 300
grep -E "^--- (PASS|FAIL)" /tmp/move.log | cut -c1-160
go test -run "^$" -bench BenchmarkWindow -benchtime 3x ./internal/objstore/move/ 2>&1 | grep -E "bytes/name|FAIL|panic" | cut -c1-200
exit $RED
