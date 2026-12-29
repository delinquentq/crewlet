set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go test -count=1 -timeout 14m ./internal/docsgate ./internal/clientsource ./internal/docslinks ./internal/wordsgate ./internal/wiregate ./internal/commentgate ./internal/fixedwait ./schema/... > /tmp/rest.log 2>&1; show rest $? 200
go test -count=1 -timeout 14m -run "Setting|Fleet|Config|IAM|Page|WhereTheFiles|Person|WhoGets" ./internal/api ./cmd/crewlet > /tmp/api.log 2>&1; show api $? 200
go test -count=1 -timeout 14m ./internal/authz ./internal/config > /tmp/authz.log 2>&1; show authz $? 200
exit $RED
