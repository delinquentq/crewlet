set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go build ./... > /tmp/build.log 2>&1; show build $? 80
go vet ./internal/objstore/... ./internal/artifactupload ./internal/engine ./internal/coord/... > /tmp/vet.log 2>&1; show vet $? 120
go test -race -count=1 -timeout 10m -v ./internal/objstore/whereabouts > /tmp/where.log 2>&1; show where $? 200
go test -race -count=1 -timeout 10m -v ./internal/objstore/move > /tmp/move.log 2>&1; show move $? 400
go test -race -count=1 -timeout 14m ./internal/objstore ./internal/objstore/collect ./internal/artifactupload > /tmp/users.log 2>&1; show users $? 200
grep -n -m1 -A60 "WARNING: DATA RACE" /tmp/where.log | cut -c1-200
grep -n -m1 -A60 "WARNING: DATA RACE" /tmp/move.log | cut -c1-200
grep -E "^ *--- (PASS|FAIL)" /tmp/where.log /tmp/move.log | cut -d: -f2- | cut -c1-160
grep -E "files were named" /tmp/move.log | cut -c1-200
exit $RED
