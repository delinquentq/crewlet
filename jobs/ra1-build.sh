set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go build ./... > /tmp/build.log 2>&1; show build $? 120
go vet ./internal/jsprovision/... ./internal/queue/jetstream/... ./internal/engine/... ./internal/statelog/... ./internal/api/... ./internal/e2e/... ./cmd/... > /tmp/vet.log 2>&1; show vet $? 200
go test -race -count=1 -timeout 12m ./internal/jsprovision > /tmp/prov.log 2>&1; show prov $? 200
go test -race -count=1 -timeout 12m -run "Fleet|Setting|Remov|Copies|Copy|Stream|Room|Server|Node" ./internal/engine > /tmp/engine.log 2>&1; show engine $? 400
exit $RED
