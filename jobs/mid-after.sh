set -u
RED=0; date +%T

go test -count=1 -timeout 12m -run '^TestTheMediaGatesReadsFitItsRoomAtTheFloor$' ./internal/engine > /tmp/media.log 2>&1; s=$?; echo "media: $s"; [ $s = 0 ] || RED=1
grep -E '_test\.go|^(---|ok|FAIL)' /tmp/media.log | cut -c1-700 | head -12
date +%T; exit $RED
