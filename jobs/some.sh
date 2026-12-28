set -u
export ONLY="one that somebody stopped is unknown
one that the broker alone counts is unknown
one that only a record tells of is unknown
any id is known
a clock tells of nobody
a capture stamp tells of nobody
what was seen of a stream is forgotten once nobody can read it
one that wrote nothing yet keeps no data
one that is down kept no data
the node that looks does nothing for itself
the only copy isn't missed
a stream that chooses its leader is lost
one that never judged itself is trusted with what nobody can read
one that went by its own judgement is lost with what can't be told
what the broker counts no more has copies still
the data that a dead one alone has isn't missed
a copy that nobody compared isn't missed
one that goes too has the data
one that is down has the data
the node that looks has none of the data
data that nobody can judge is had by others
the data that only this one has isn't missed
what can't be told is taken for known
one that keeps no data waits for whoever does
what a dead one had is given up unasked
what a dead one had is never given up
whoever does without its roles does without its copies
which loss a dead one waits for isn't said
one log may still count it
what holds the others up holds one up that went by itself
what the others need is asked as it is asked for alone
nothing is said of one that hangs
it stops with a copy that can't leave yet
one that runs goes with data that only it has
whoever can't tell is told how others get the data
which loss a role is isn't said
what a holder before this one told it counts
it is told once and never again
a loss has no words
one under way is still to be confirmed
one under way is never confirmed
a loss isn't asked for
what a refusal can do without isn't said
what one waits for isn't listed
whom one comes after isn't listed
how to see what is lost isn't said
it isn't asked whether it may stay
it asks whether it may stay for as long as that takes
whom the group counts isn't told
the largest copy goes first
a stream that can't be read isn't the node's
a node whose broker runs on is down
one that runs seats alone is out while it runs
one that the broker counts is out
one that a log counts is out
any way down is one for good
the node that looks does nothing before its presence lands
one that is to go stays
a stream's only copy is given up
a copy that is on its way goes as if it weren't
a copy is given up that may be the last whole one
a copy moves that others have no room for
whoever looks first knows how a copy comes along
a copy that comes no nearer is waited for
the last that waits is told, not the first
a copy that every other has is moved
one that can't be read isn't missed
copies that nobody compared aren't missed
the broker still counts it
two copies go at once
no copy goes
what another one told it will do
it is told once and never again
it removes without a word
another node's name will do
a look ends well
one that is down finishes its work
no answer is a refusal
it follows a node that is down
one that somebody undid is done
each thing is said again and again
it gives up on a large copy
it never gives up
the copies of one that is silent stay
a node that looks isn't heard before its presence lands
one that runs loses what only it has
a role isn't missed
one that is to stay out is to start
one that only waits goes on staying out
one that was out stays so though it runs
its roles are given up unasked
its roles are never given up
whoever does without its copies does without its roles
one that went is judged as one that didn't
every node reads whom the logs count
one that is had back stays on its way down
one that is had back on its way down starts
one on its way down is done with
a check names some of the streams
the record names each stream
one that runs again goes as it did before
one whose broker alone runs goes anew
one on its way down goes anew
one that is removed again counts as gone
one whose engine can't run is heard
one on its way down has no roles
one that can't run has its roles still
one whose entry says no roles has every one
one that was stopped just now counts
one that nothing answers for any longer is told to start
one that is stopped is only waited for
one is told to start before anything takes that
one counts whose broker alone runs
one that is down is counted again
one that fails is to be started
one that somebody stopped is said to hang
one that nobody has seen go down is said to hang
nobody hears that one is silent
one whose engine starts once more is said to hang
nobody hears of one that starts once more
one that nobody hears is told to stop
no server's own word counts
one that is only believed up answers
one that went is only on its way once it runs
one is back before it runs
one is back as it starts
the one that looks isn't back
one that is on its way up is to be started
one is back while a log has it evicted
one is back while one log has it evicted
one that every log counts has to catch up
one that waits as it goes is let be"

export GOGC=60; date +%T; RED=0
PKGS="" python3 rig/breaks/one.py breaks_all 0/1 2>&1 | stdbuf -oL cut -c1-700; [ ${PIPESTATUS[0]} = 0 ] || RED=1; date +%T
git status --short | grep -v '^??' | head -5
exit $RED
