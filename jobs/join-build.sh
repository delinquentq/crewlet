set -u
RED=0
go build ./... > /tmp/build.log 2>&1; R=$?; echo "build: $R"; [ $R = 0 ] || { RED=1; head -40 /tmp/build.log; }
go vet ./... > /tmp/vet.log 2>&1; R=$?; echo "vet: $R"; [ $R = 0 ] || { RED=1; head -40 /tmp/vet.log; }
exit $RED
