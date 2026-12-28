"""The breaks that take servers of their own: the brokers', and the claim on the fleet of three, run by itself."""
from breaks_rm import BROKER, CLAIM
ALONE = "TestAFleetOfThree)$/^(ANodeIsTakenOutAndHadBack"
# The order's own condition was reshaped by the repairs.
NOW = {"a node without a parent can't be removed": ("internal/engine/nodeorder.go", "case order.Op == NodeStop && !e.hasParent && !order.Removes:",
                                                   "case order.Op == NodeStop && !e.hasParent:")}
BREAKS = BROKER + [(b[0], *NOW.get(b[0], b[1:4]), b[4], ALONE) for b in CLAIM]
