set -u
RED=0
go test -count=1 -timeout 30m ./internal/engine -run "Object|Files|Backup|Restore|Pointed|NodeStatus|Bucket" > /tmp/engine.log 2>&1; R=$?; echo "engine: $R"
grep -E '^(ok|FAIL|--- FAIL)|_test\.go:[0-9]+: ' /tmp/engine.log | cut -c1-300 | head -30; [ $R = 0 ] || RED=1
go test -count=1 -timeout 20m ./internal/docsgate ./internal/docslinks ./internal/adr ./internal/wiregate ./internal/commentgate ./internal/fleettime ./internal/coord/... ./internal/config > /tmp/rest.log 2>&1; R=$?; echo "rest: $R"
grep -E '^(ok|FAIL|--- FAIL)|_test\.go:[0-9]+: ' /tmp/rest.log | cut -c1-300 | head -40; [ $R = 0 ] || RED=1
exit $RED
