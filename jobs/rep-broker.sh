set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go test -race -count=1 -timeout 10m ./internal/queue/jetstream > /tmp/js.log 2>&1; show js $? 160
go test -race -count=1 -v -timeout 14m -run "^(TestAServerAsksWhetherItMayJoin|TestAMemberThatHearsOfItsRemovalStartsOver|TestAMemberIsReadyOnceItKnowsWhatChangedWhileItWasAway|TestAPeerThatIsAwayIsSaidOnceAndIsNoError|TestAServersCopiesMoveWhileTheyAreWritten|TestACopyThatNobodyElseCanTakeStays|TestAServerThatPromisedTooMuchCanBeEmptied)$" ./internal/queue/jetstream/jetstreamtest > /tmp/jt.log 2>&1; show jt $? 200
grep -E "^ *--- (PASS|FAIL)|starts_over" /tmp/jt.log | cut -c1-400 | sed -n '1,60p'
exit $RED
