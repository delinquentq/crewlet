set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go test -race -count=1 -timeout 14m ./internal/coord/kv > /tmp/kv.log 2>&1; show kv $? 260
go test -race -count=1 -v -timeout 10m -run "TestWhetherTheRecordStands|TestWhatAPutAsks|TestFleetContract/object" ./internal/coord/kv ./internal/coord/memory > /tmp/named.log 2>&1; show named $? 120
grep -E "^ *--- (PASS|FAIL)" /tmp/named.log | cut -c1-200
exit $RED
