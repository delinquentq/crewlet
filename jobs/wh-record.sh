set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go test -race -count=1 -timeout 10m ./internal/coord ./internal/coord/memory > /tmp/memory.log 2>&1; show memory $? 200
go test -race -count=1 -timeout 14m -v -run '^(TestFleetContract|TestEveryFleetRecordsWidestFitsItsClass|TestWhatAPutAsksIsOneSmallEntry|TestWhetherTheRecordStandsIsWhatMostOfTheMembersSay)$' ./internal/coord/kv > /tmp/kv.log 2>&1; show kv $? 200
go test -race -count=1 -timeout 14m -v -run '^(TestEveryNodeIsToldTheStoreThatTheFirstOneRecorded|TestTheRecordIsPointedAtAnotherStoreOnlyFromTheOneItNames|TestANodeThatCantFollowWhereTheFilesAreDoesntStart)$' ./internal/engine > /tmp/engine.log 2>&1; show engine $? 200
grep -hE "^ *--- (PASS|FAIL)" /tmp/kv.log /tmp/engine.log | grep -iE 'files|record|store|put|FAIL' | cut -c1-170
exit $RED
