set -u
RED=0; I=0
for c in $(git rev-list --reverse 66bb2901e34ab4b1cf786c84140739e5feac4b44..HEAD); do
  I=$((I+1)); [ $((I % 3)) = 0 ] || continue
  git checkout -q --force "$c"; echo "== $(git log -1 --format=%s | cut -c1-90)"
  go build ./... > /tmp/each.log 2>&1; B=$?
  go vet ./internal/... ./cmd/... >> /tmp/each.log 2>&1; V=$?
  go test -count=1 ./internal/coord ./internal/coord/memory ./internal/objstore ./internal/objstore/collect ./internal/objstore/move ./internal/objstore/whereabouts \
    ./internal/fleetsecrets ./internal/config ./internal/nodebudget/... ./internal/gitlet/cache ./internal/backupschedule >> /tmp/each.log 2>&1; T=$?
  go test -count=1 -run "Status|Object|Widest|Record|Class" ./internal/coord/kv ./internal/api >> /tmp/each.log 2>&1; A=$?
  go test -count=1 -timeout 20m -run "Object|File|Backup|Copy|Copies|Bucket|Store|Status|Maintenance|Memory|Floor|Migrat|Tier|Warn" ./internal/engine >> /tmp/each.log 2>&1; E=$?
  echo "build $B, vet $V, tests $T $A $E, unformatted: $(git show --name-only --diff-filter=d --format= "$c" | grep '\.go$' | xargs -r gofmt -l | tr '\n' ' ')"
  grep -E '^(ok|FAIL)' /tmp/each.log | cut -c1-120
  [ $B$V$T$A$E = 00000 ] || { RED=1; grep -v '^#' /tmp/each.log | grep -vE '^20[0-9-]+ [0-9:.]+ +(DEBUG|INFO|WARN|ERROR)' | grep -E -- '--- FAIL|_test\.go:[0-9]+: |\.go:[0-9]+:[0-9]+: |^panic|DATA RACE' | sed -n '1,60p' | cut -c1-300; }
done
exit $RED
