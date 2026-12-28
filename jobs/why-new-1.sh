set -u
export GOGC=60; date +%T; RED=0
show() { echo "$1: $2"; [ "$2" = 0 ] || RED=1; grep -E "^(ok|FAIL|---|panic)|_test.go:[0-9]+:|^# |^(vet: )?\S+\.go:[0-9]+:[0-9]+: |^\s+--- FAIL|DATA RACE|too many errors" /tmp/$1.log | grep -v "^--- PASS" | stdbuf -oL cut -c1-900 | sed -n "1,${3:-90}p"; date +%T; }

go test -race -c -o /tmp/e2e.test ./internal/e2e > /tmp/build.log 2>&1; show build $? 60
cd internal/e2e
for i in 1 2 3 4 5 6 7 8; do
  timeout 300 /tmp/e2e.test -test.v -test.timeout 5m -test.run '^(TestAFleetOfThree)$/^(ANodeIsTakenOutAndHadBack)$' > /tmp/fleet.log 2>&1; echo "round $i: $?"
  grep -E "^ *--- (PASS|FAIL)" /tmp/fleet.log
  grep -E "DISABLED|switched its streams off|starts_over|node_removal_asked" /tmp/fleet.log | cut -c1-520 | sed -n '1,14p'
  grep -E "_test.go:[0-9]+:" /tmp/fleet.log | grep -v logsink_test | cut -c1-700 | sed -n '1,8p'
done
