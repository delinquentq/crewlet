"""The breaks to run on the newest head: those whose tests were repaired since, and the newest ones."""
from breaks_rm import BREAKS as ALL
AGAIN = {"one that comes back holds the others' alarm up", "a person without a seat is a machine", "an order for a removed node fails",
         "the fleet's answer passes over what can't be read",
         "nobody hears of an agent that is bound to it", "its labels are passed over", "its id is passed over once it is down",
         "one that another node may run is named", "one that nobody may run is named", "one is told that nobody hears",
         "the copies of one that is silent stay", "nobody hears that one is silent", "one that was stopped hangs", "nobody gives a copy up",
         "everybody does while nobody is picked"}
BREAKS = [b for b in ALL if b[0] in AGAIN]
assert len(BREAKS) == len(AGAIN), AGAIN - {b[0] for b in BREAKS}
