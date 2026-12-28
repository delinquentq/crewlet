set -u
RED=0; date +%T
go build ./... > /tmp/build.log 2>&1; s=$?; echo "build $s"; [ $s = 0 ] || { RED=1; head -40 /tmp/build.log; }
go vet $(go list ./... | grep -vE "/internal/(providers|integrations)") > /tmp/vet.log 2>&1; s=$?; echo "vet $s"; [ $s = 0 ] || { RED=1; head -60 /tmp/vet.log; }
date +%T; exit $RED
