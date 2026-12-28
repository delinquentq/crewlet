set -u
export CI=1; date +%T
(cd dashboard && npm ci --no-audit --no-fund > /tmp/ci.log 2>&1) || { tail -5 /tmp/ci.log; exit 1; }
DEBUG_PRINT_LIMIT=0 python3 rig/breaks/web.py webbreaks_rmp 1/3 2>&1 | cut -c1-900; S=${PIPESTATUS[0]}; date +%T; exit $S
