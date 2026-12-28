set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go test -race -count=1 -timeout 20m -v -run 'TestAServersCopiesMoveWhileTheyAreWritten|TestACopyThatNobodyElseCanTakeStays|TestAServerThatPromisedTooMuchCanBeEmptied|TestAServerAsksWhetherItMayJoin' ./internal/queue/jetstream/jetstreamtest > /tmp/brokers.log 2>&1; s=$?
grep -E '^ *--- |removal_test.go' /tmp/brokers.log | cut -c1-300; show brokers $s 220
go test -race -count=1 -timeout 9m -v -run 'Guest|AsksOnlyWhere' ./internal/queue/jetstream ./internal/queue/jetstream/jetstreamtest > /tmp/guests.log 2>&1; s=$?
grep -E '^ *--- ' /tmp/guests.log; show guests $s 160
exit $RED
