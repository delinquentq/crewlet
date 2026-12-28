set -u
export CI=1; RED=0; date +%T
(cd dashboard && npm ci --no-audit --no-fund > /tmp/ci.log 2>&1) || { tail -5 /tmp/ci.log; exit 1; }
(cd dashboard && npm run -s typecheck > /tmp/types.log 2>&1); s=$?; echo "types $s"; [ $s = 0 ] || RED=1; sed -n '1,60p' /tmp/types.log | cut -c1-400
(cd dashboard && npx --no-install prettier --check src > /tmp/fmt.log 2>&1); s=$?; echo "format $s"; [ $s = 0 ] || { RED=1; tail -12 /tmp/fmt.log | cut -c1-200; (cd dashboard && npx --no-install prettier --write src > /dev/null 2>&1); echo "BEGIN DIFF"; git diff -- dashboard/src; echo "END DIFF"; }
(cd dashboard && DEBUG_PRINT_LIMIT=0 npx --no-install vitest run src/lib src/app src/routes/settings src/routes/advisor src/routes/org > /tmp/unit.log 2>&1); s=$?; echo "unit $s"; [ $s = 0 ] || RED=1
sed 's/\x1b\[[0-9;]*m//g' /tmp/unit.log | grep -E '^ *(FAIL|×|[A-Za-z]*Error:|Tests|Test Files|❯ src)|expected|received|Unable to find' | cut -c1-400 | sed -n '1,140p'; date +%T
(cd dashboard && npm run -s build > /tmp/web.log 2>&1); s=$?; echo "web $s"; [ $s = 0 ] || { tail -20 /tmp/web.log | cut -c1-300; exit 1; }; date +%T
sed -i 's/initialBudget = 460 << 10/initialBudget = 1 << 10/' internal/api/dashboardjs_test.go
go test -count=1 -timeout 12m -run 'TestTheDashboardFitsItsBudget' ./internal/api > /tmp/size.log 2>&1
grep -E 'initial load|KiB  /static' /tmp/size.log | cut -c1-120; date +%T
exit $RED
