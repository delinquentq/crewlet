set -u
go test ./internal/engine -count=1 -run 'TestTheMediaGatesReadsFitItsRoomAtTheFloor$' > /tmp/c5.log 2>&1; echo "media: $?"
tail -20 /tmp/c5.log | cut -c1-900
