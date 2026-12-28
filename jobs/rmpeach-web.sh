set -u
export CI=1; RED=0; date +%T
(cd dashboard && npm ci --no-audit --no-fund > /tmp/ci.log 2>&1) || { tail -5 /tmp/ci.log; exit 1; }
HEAD=$(git rev-parse HEAD)
for c in $(git rev-list --reverse 0580e8f23f0d70f2844956cec3539ac5f3fa6c2c..$HEAD); do
  git checkout -q --force "$c"; echo "== $(git log -1 --format=%s | cut -c1-90)"
  if git diff --quiet "$c^" "$c" -- dashboard; then echo "types 0, unit 0: nothing of the dashboard in it"; continue; fi
  (cd dashboard && npm run -s typecheck > /tmp/types.log 2>&1); T=$?
  (cd dashboard && DEBUG_PRINT_LIMIT=0 npx --no-install vitest run src/lib src/routes/settings > /tmp/unit.log 2>&1); U=$?
  echo "types $T, unit $U"; [ $T = 0 ] && [ $U = 0 ] || RED=1
  sed -n '1,30p' /tmp/types.log | cut -c1-300
  sed 's/\x1b\[[0-9;]*m//g' /tmp/unit.log | grep -E '^ *(FAIL|×|[A-Za-z]*Error:|Tests|Test Files)|Unable to find' | cut -c1-300 | sed -n '1,40p'; date +%T
done
exit $RED
