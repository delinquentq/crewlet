set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go test -race -count=1 -timeout 14m -v -run "TestAReaderIsMadeOnceItsLogFitsItsServers|TestAServerAsksWhetherItMayJoin" ./internal/queue/jetstream/jetstreamtest > /tmp/broker.log 2>&1; show broker $? 200
grep -E "^ *--- (PASS|FAIL)" /tmp/broker.log | cut -c1-200
go test -race -count=1 -timeout 14m -run "Consumer|Refus|Pinned|Code|Limit" ./internal/queue/jetstream > /tmp/queue.log 2>&1; show queue $? 260
exit $RED
