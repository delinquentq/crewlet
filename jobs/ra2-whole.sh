set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go test -race -count=1 -timeout 14m ./internal/queue/jetstream > /tmp/jetstream.log 2>&1; show jetstream $? 200
go test -race -count=1 -timeout 14m ./internal/queue/jetstream/jetstreamtest > /tmp/members.log 2>&1; show members $? 200
go test -race -count=1 -timeout 14m ./internal/events/... ./internal/api/queries ./internal/statelog ./internal/coord/kv > /tmp/light.log 2>&1; show light $? 200
exit $RED
