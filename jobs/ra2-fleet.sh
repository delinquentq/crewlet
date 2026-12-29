set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go vet ./internal/e2e > /tmp/vet.log 2>&1 || { sed -n '1,60p' /tmp/vet.log; exit 1; }
for i in 1 2; do
  go test -race -count=1 -timeout 14m -v -run 'TestAFleetOfThree' ./internal/e2e > /tmp/fleet.log 2>&1; show fleet $? 160; grep -E "^ *--- (PASS|FAIL)" /tmp/fleet.log
  grep -E "fleet_copies_remembered|fleet_stream_fitted|awaiting_peers|insufficient|err_code=100(05|23)|fleet_setting" /tmp/fleet.log | cut -c1-420 | sed -n '1,50p'
done
exit $RED
