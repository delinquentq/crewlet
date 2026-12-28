set -u
RED=0; date +%T
go build ./... > /tmp/build.log 2>&1; s=$?; echo "build $s"; [ $s = 0 ] || { head -30 /tmp/build.log; exit 1; }
go vet ./internal/api/... ./internal/clientsource ./internal/statelog ./internal/engine ./internal/assistant/... ./cmd/crewlet > /tmp/vet.log 2>&1; s=$?; echo "vet $s"; [ $s = 0 ] || { RED=1; head -30 /tmp/vet.log; }
go test -count=1 -timeout 25m ./internal/api/... ./internal/clientsource ./internal/statelog ./internal/assistant/catalog ./internal/docsgate ./internal/docslinks ./internal/wordsgate ./cmd/crewlet > /tmp/t.log 2>&1; s=$?; echo "tests $s"; [ $s = 0 ] || RED=1
grep -vE '^(ok|\?)|^time=|^\{|^20[0-9-]+ [0-9:.]+ +(DEBUG|INFO|WARN|ERROR)' /tmp/t.log | cut -c1-500 | sed -n '1,160p'; grep -cE '^ok' /tmp/t.log; date +%T
go test -count=1 -timeout 10m -run '^TestTheReportListsPresenceOnce$|^TestNobodyIsJudgedByAPart$' -v ./internal/engine > /tmp/e.log 2>&1; s=$?; echo "engine $s"; [ $s = 0 ] || RED=1
grep -E '^(---|ok|FAIL)|_test\.go:[0-9]+' /tmp/e.log | cut -c1-400 | head -20; date +%T
exit $RED
