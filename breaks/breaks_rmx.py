"""The breaks that take servers of their own: the brokers', and the claim on the fleet of three, run by itself."""
from breaks_rm import BROKER, CLAIM
ALONE = "TestAFleetOfThree)$/^(ANodeIsTakenOutAndHadBack"
BREAKS = BROKER + [(*b[:5], ALONE) for b in CLAIM]
