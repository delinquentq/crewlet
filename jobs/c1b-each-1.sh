set -u
RED=0; I=0
for c in $(git rev-list --reverse 854dadfe119cdf94e94ea24e4b82000f7c7d2f81..HEAD); do
  I=$((I+1)); [ $((I % 2)) = 1 ] || continue
  git checkout -q --force "$c"; echo "== $(git log -1 --format=%s | cut -c1-90)"
  go build ./... > /tmp/each.log 2>&1; B=$?
  go vet ./... >> /tmp/each.log 2>&1; V=$?
  P="./internal/objstore ./internal/objstore/collect ./internal/objstore/move ./internal/artifactupload"; [ -d internal/objstore/whereabouts ] && P="$P ./internal/objstore/whereabouts"
  go test -count=1 $P >> /tmp/each.log 2>&1; T=$?
  echo "build $B, vet $V, tests $T, unformatted: $(git show --name-only --diff-filter=d --format= "$c" | grep '\.go$' | xargs -r gofmt -l | tr '\n' ' ')"
  grep -E '^(ok|FAIL)' /tmp/each.log | cut -c1-120
  [ $B = 0 ] && [ $V = 0 ] && [ $T = 0 ] || { RED=1; grep -v '^#' /tmp/each.log | grep -vE '^20[0-9-]+ [0-9:.]+ +(DEBUG|INFO|WARN|ERROR)' | sed -n '1,60p' | cut -c1-300; }
done
exit $RED
