set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go test -count=1 -race -timeout 14m ./internal/objstore/... ./internal/fleetsecrets ./internal/config ./internal/coord ./internal/coord/memory ./internal/nodebudget/... ./internal/backupschedule > /tmp/rest.log 2>&1; show rest $? 260
go test -count=1 -v -run TestEveryNodeStatusRowsWidestRecordFitsItsBound ./internal/coord 2>&1 | grep 'widest rows' | cut -c1-1800
go test -count=1 -race -timeout 14m -v -run "Status|Widest|Position|Object" ./internal/coord/kv > /tmp/kv.log 2>&1; R=$?; grep -E 'widest rows|^--- FAIL|^ok|^FAIL' /tmp/kv.log | cut -c1-300 | head; show kv $R 260
exit $RED
