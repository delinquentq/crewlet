set -u
P=./internal/queue/jetstream/jetstreamtest/; T=TestAMemberIsReadyOnceItKnowsWhatChangedWhileItWasAway; date +%T
SHOW='^(--- |ok|FAIL|panic)|join_test\.go:'
go test -count=10 -v -timeout 900s -run "^($T|TestAServerAsksWhetherItMayJoin|TestAMemberThatHearsOfItsRemovalStartsOver)\$" $P > /tmp/sound.log 2>&1; WAS=$?
grep -E "$SHOW" /tmp/sound.log | cut -c1-260; echo "unbroken: $WAS, $(grep -c '^--- PASS' /tmp/sound.log) pass, $(grep -c '^--- FAIL' /tmp/sound.log) fail"; date +%T
python3 - <<'PY'
p = "internal/queue/jetstream/embedded.go"; t = open(p).read(); old = 'JSMetaOnly: true}); health.Error != "" {'
assert t.count(old) == 1; open(p, "w").write(t.replace(old, 'JSMetaOnly: true}); health.Error != "" && e.ns == nil {'))
PY
go test -count=10 -v -timeout 900s -run "^($T|TestAMemberThatHearsOfItsRemovalStartsOver)\$" $P > /tmp/broken.log 2>&1
grep -E "$SHOW" /tmp/broken.log | cut -c1-200; echo "broken: $(grep -c '^--- PASS' /tmp/broken.log) pass, $(grep -c '^--- FAIL' /tmp/broken.log) fail"; date +%T
exit $WAS
