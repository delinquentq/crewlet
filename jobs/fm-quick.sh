set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go build ./... > /tmp/build.log 2>&1; show build $? 120
go vet ./... > /tmp/vet.log 2>&1; show vet $? 200
go test -count=1 -race -timeout 14m ./internal/coord ./internal/coord/memory ./internal/shellword ./internal/statelog ./internal/objstore/... ./internal/fleettime > /tmp/quick.log 2>&1; show quick $? 260
go test -count=1 -race -timeout 14m -run "FleetContract|Widest|Class|Files|Storage" ./internal/coord/kv > /tmp/kv.log 2>&1; show kv $? 200
exit $RED
