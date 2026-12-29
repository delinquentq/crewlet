set -u
RED=0
for c in $(git rev-list --reverse 1b34d4adab93b4f0900ae6dfc90716a980928712..HEAD); do
  git checkout -q --force "$c"; echo "== $(git log -1 --format=%s | cut -c1-90)"
  go build ./... > /tmp/each.log 2>&1; B=$?
  go vet ./internal/objstore/... ./internal/artifactupload/... ./internal/engine ./internal/backup >> /tmp/each.log 2>&1; V=$?
  go test -count=1 ./internal/objstore ./internal/objstore/collect ./internal/objstore/move ./internal/objstore/whereabouts ./internal/objstore/s3obj ./internal/artifactupload >> /tmp/each.log 2>&1; T=$?
  echo "build $B, vet $V, tests $T, unformatted: $(git show --name-only --diff-filter=d --format= "$c" | grep '\.go$' | xargs -r gofmt -l | tr '\n' ' ')"
  grep -E '^(ok|FAIL)' /tmp/each.log | cut -c1-120
  [ $B = 0 ] && [ $V = 0 ] && [ $T = 0 ] || { RED=1; grep -v '^#' /tmp/each.log | grep -vE '^20[0-9-]+ [0-9:.]+ +(DEBUG|INFO|WARN|ERROR)' | sed -n '1,80p' | cut -c1-300; }
done
exit $RED
