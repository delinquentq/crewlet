set -u
cd dashboard && npm ci --no-audit --no-fund > /tmp/ci.log 2>&1 || { tail -5 /tmp/ci.log; exit 1; }
RED=0
npx --no-install prettier --check src/lib/backups.ts src/lib/backups.test.ts || RED=1
npm run typecheck > /tmp/types.log 2>&1 || RED=1; grep -E "error TS|: error" /tmp/types.log | head -20
npx --no-install vitest run src/lib/backups.test.ts > /tmp/unit.log 2>&1 || RED=1; sed 's/\x1b\[[0-9;]*m//g' /tmp/unit.log | grep -E '^ *(FAIL|×|AssertionError|TypeError|Error|Tests|Test Files)|expected' | cut -c1-260 | head -60
exit $RED
