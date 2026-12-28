set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go build -gcflags=-e ./... > /tmp/build.log 2>&1; b=$?; show build $b 160
go vet ./cmd/crewlet ./internal/api/... ./internal/coord/... ./internal/engine ./internal/events/... ./internal/iam ./internal/queue/... ./internal/statelog/... ./internal/assistant/... ./internal/advisor/... ./internal/e2e > /tmp/vet.log 2>&1; v=$?; show vet $v 200
if [ $v != 0 ]; then
  go test -count=1 -gcflags=-e -run XXX ./cmd/crewlet ./internal/api/... ./internal/coord/... ./internal/engine ./internal/events/... ./internal/iam ./internal/queue/... ./internal/statelog/... ./internal/assistant/... ./internal/advisor/... ./internal/e2e > /tmp/tests.log 2>&1; s=$?
  grep -vE '^ok |no test files' /tmp/tests.log | sed -n '1,240p' | cut -c1-260 > /tmp/compile.log; show compile $s 240
  exit $RED
fi
go test -count=1 -timeout 14m -run 'Remov|Readmi|WhatComesNext|WhatRemoving|OnlyWhoHoldsTheDuty|NothingIsDone|OneThatWasOut|AnotherHolder|HadBack|StayOut|StaysDown|MayPublish|IsAlone|TakesAnOrder|WhoARecordNames|AsksOnlyWhere|Gate|NodeCondition|Teardown|Alarm|FleetSettings|BrokerRoom|Lowering|Copies|Order|Gone|Screen|Generic|Retire|Advis|Media|Silen|Stamp|Publishing|Word|Drain|TheFleetSays|EveryRefusal|FleetReference' ./internal/engine ./cmd/crewlet ./internal/iam ./internal/statelog/... ./internal/events/... ./internal/api/... ./internal/advisor ./internal/assistant/... ./internal/sandbox > /tmp/names.log 2>&1; show names $? 260
exit $RED
