set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go vet ./internal/coord/... ./internal/engine ./internal/objstore/... > /tmp/vet.log 2>&1; show vet $? 200
go test -count=1 -race -timeout 14m ./internal/coord ./internal/coord/memory > /tmp/coord.log 2>&1; show coord $? 200
go test -count=1 -race -timeout 14m -run "TestFleetContract|Status|Widest" ./internal/coord/kv > /tmp/kv.log 2>&1; show kv $? 200
exit $RED
