set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go build -gcflags=-e ./... > /tmp/build.log 2>&1; show build $? 160
go vet ./internal/objstore/... ./internal/artifactupload/... > /tmp/vet.log 2>&1; show vet $? 200
go test -race -count=1 -timeout 18m ./internal/objstore/... ./internal/artifactupload/... > /tmp/tests.log 2>&1; s=$?
grep -vE '^20[0-9-]+ [0-9:.]+ +(DEBUG|INFO|WARN|ERROR)' /tmp/tests.log > /tmp/told.log; show told $s 300
go test -count=1 -timeout 12m ./internal/commentgate ./internal/wordsgate ./internal/docsgate ./internal/docslinks ./internal/adr ./internal/fixedwait > /tmp/gates.log 2>&1; show gates $? 160
exit $RED
