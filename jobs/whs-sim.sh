set -u
date +%T; RED=0
go vet ./internal/objstore/... || RED=1
for r in 1 2; do go test -race -count=1 -v -run 'TestNothingIsLostOnTheWay$|TestAWorldIsTheSame|TestNeighbours' ./internal/objstore/move/ > /tmp/sim$r 2>&1 || RED=1; grep -E '^(ok|FAIL|---)|were named|came about|DATA RACE' /tmp/sim$r | head -8; grep -cE '^ +--- FAIL: .*/[0-9]+ ' /tmp/sim$r; grep -E 'protocol_test.go:[0-9]+: turn ' /tmp/sim$r | head -12 | cut -c1-300; done
date +%T
go test -count=1 -v -run 'TestNothingIsLostOnTheWay$' ./internal/objstore/move/ 2>&1 | grep -E '^(ok|FAIL|---)|were named|came about' | head
go test -race -count=1 ./internal/objstore/whereabouts/ ./internal/objstore/ 2>&1 | grep -vE '^\s*$' | tail -30 || RED=1
date +%T
exit $RED
