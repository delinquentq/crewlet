set -u
RED=0; date +%T
go build ./... > /tmp/build.log 2>&1; s=$?; echo "build: $s"; [ $s = 0 ] || { RED=1; head -40 /tmp/build.log; }
go vet ./internal/coord/... ./internal/engine/... ./internal/sandbox/ ./internal/statelog/ ./internal/api/... ./cmd/crewlet ./internal/e2e > /tmp/vet.log 2>&1; s=$?; echo "vet: $s"; [ $s = 0 ] || { RED=1; head -60 /tmp/vet.log; }

go test -count=1 -timeout 12m -run '^TestTheMediaGatesReadsFitItsRoomAtTheFloor$' ./internal/engine > /tmp/media.log 2>&1; s=$?; echo "media: $s"; [ $s = 0 ] || RED=1
grep -E '_test\.go|^(---|ok|FAIL)' /tmp/media.log | cut -c1-700 | head -12

go test -count=1 -timeout 20m ./internal/coord/... > /tmp/coord.log 2>&1; s=$?; echo "coord: $s"; [ $s = 0 ] || RED=1; grep -E '_test\.go|^(---|ok|FAIL)' /tmp/coord.log | cut -c1-300 | head -40
go test -count=1 -timeout 20m -run 'Media|CaptureStamp|Silen|Evict|Floor|Migrat|Publish' ./internal/engine > /tmp/engine.log 2>&1; s=$?; echo "engine: $s"; [ $s = 0 ] || RED=1; grep -E '_test\.go:[0-9]+: |^(---|ok|FAIL)' /tmp/engine.log | cut -c1-300 | head -40
date +%T; exit $RED
