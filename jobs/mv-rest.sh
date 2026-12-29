set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go test -count=1 -race -timeout 14m ./internal/objstore/... ./internal/artifactupload ./internal/backup > /tmp/rest.log 2>&1; show rest $? 260
go test -count=1 -race -timeout 10m -run "Backup|Refus|Health|Object|Code" ./internal/api ./internal/api/httpjson > /tmp/api.log 2>&1; show api $? 160
exit $RED
