"""A node removed with one request, and had back: each part broken once."""
S, R, D, O, B, G, C, Q, N, L, X, U = ("internal/engine/" + f + ".go" for f in ("nodesight", "noderemoval", "noderemovalduty", "noderemoved", "brokerroom",
    "gonenodes", "nodeconditions", "nodeorder", "fleetnodes", "nodegate", "executorsession", "objectsmigrate"))
SI, BE = "internal/engine/silence.go", "internal/engine/backends.go"
CO, KR, MR, KP, MP = ("internal/coord/" + f + ".go" for f in ("noderemoval", "kv/noderemovals", "memory/noderemovals", "kv/positions", "memory/positions"))
JF, JG, JE = ("internal/queue/jetstream/" + f + ".go" for f in ("fleetstreams", "guest", "embedded"))
IA, SA, AR, AN, QF, CA, AG = ("internal/" + f + ".go" for f in ("iam/actor", "statelog/alarmnodes", "api/fleetremovals", "api/fleetnodes", "api/queries/fleet",
    "assistant/catalog/actions", "advisor/gone"))
CR, ES, NT = "cmd/crewlet/fleetremove.go", "cmd/crewlet/enginestart.go", "internal/events/types/nodeordered.go"
ENG, COORD, KV, MEM, JS, JT = ("./internal/" + p + "/" for p in ("engine", "coord", "coord/kv", "coord/memory", "queue/jetstream", "queue/jetstream/jetstreamtest"))
IAM, LOG, API, ASKS, CARDS, ADV, CLI, EVENTS, E2E = "./internal/iam/", "./internal/statelog/", "./internal/api/", "./internal/api/queries/", "./internal/assistant/catalog/", \
    "./internal/advisor/", "./cmd/crewlet/", "./internal/events/types/", "./internal/e2e/"
NEXT, BACK, COMES = "TestWhatComesNextForANodeThatGoes", "TestWhatComesNextForANodeThatComesBack", "TestWhatRemovingANodeComesTo"
WAY, HOLDER, WAITS, FURTHER, TURN = ("TestARemovalGoesItsWholeWay", "TestAnotherHolderGoesOnFromTheRecord", "TestWhatARemovalWaitsForIsOnItsRecord",
    "TestARemovalComesFurtherOnlyByComingFurther", "TestRemovalsGoOneAfterAnother")
AGAIN, RECORD, DUTY, ANEW, ONCE = ("TestOneThatWasOutGoesOnceMoreWhereItCameBack", "TestNothingIsDoneThatTheRecordDoesNotSay",
    "TestOnlyWhoHoldsTheDutySeesToTheRemovals", "TestALaterRemovalStartsAnew", "TestARemovalIsTakenUpAtOnce")
KEPT, HAD, ANSWER, BLIND, LISTED = ("TestARemovalIsKeptAsItWasAskedFor", "TestANodeIsHadBackThatSomebodyRemoved", "TestARequestAboutARemovalSaysWhatKeptItFromItsAnswer",
    "TestARemovalIsNotJudgedBlindly", "TestTheRemovalsAreListedAsTheyWereAskedFor")
NOBODY, LOGS, ENDS, ALONE = ("TestNobodyStartsANodeThatIsToStayOut", "TestARemovedNodeIsNotReadmittedToTheLogsAlone", "TestARemovedNodeEndsAsItStarts",
    "TestAMemberWhoseClusterIsOnlyNamedIsAlone")
GONE, SHOULD, PART, SEES, ORDER, PUBLISH, MEDIA, FLOOR = ("TestAGoneNodeIsToldWithTheVoteTheBrokerStillCounts", "TestWhoShouldRunAndDoesNot", "TestNobodyIsJudgedByAPart",
    "TestOnlyARemovalThatSomebodyCanSeeToIsSaidToWait", "TestANodeTakesAnOrderByWhatItIsDoing", "TestARemovedNodeMayPublishAgainOnceItIsHeardOf",
    "TestATakeKeepsMediaApartOnlyOnceEveryReaderReadsIt", "TestTheMediaGatesReadsFitItsRoomAtTheFloor")
TWIN, STORE = "TestFleetContract", "TestFleetContract"
CONFIRMS, UNDER, REFUSED, FOLLOWS, GIVES, ALL = ("TestARemovalIsLookedAtBeforeItIsMade", "TestARemovalUnderWaySaysHowFarItIs", "TestARefusedRemovalSaysWhatToDo",
    "TestWaitingFollowsARemoval", "TestWaitingForARemovalGivesUpWithTheFleetsAlarm", "TestTheRemovalsAreListed")
REACHES, ANSWERED, ORDERED = "TestARemovalReachesTheEngineAsItWasAsked", "TestEveryRefusalOfARemovalIsAnsweredAndRecordedAsItIs", "TestAnOrderForARemovedNodeSaysHowItComesBack"
CARD, FLEET, CLAIMS = "TestANodesRemovalSaysWhatItComesTo", "TestTheFleetSaysWhichNodesWereRemoved", "TestAFleetOfThree"
BREAKS = [
  # What is so of a node.
  ("the largest copy goes first", S, "cmp.Compare(a.Bytes, b.Bytes)", "cmp.Compare(b.Bytes, a.Bytes)", ENG, NEXT),
  ("a stream that can't be read isn't the node's", S, "if s.Unread != nil || slices.Contains(s.On, out.peer) {", "if slices.Contains(s.On, out.peer) {", ENG, NEXT),
  ("a node whose broker runs on is down", S, "return n.heard() || member && !voter.Offline", "return n.heard() || member && !voter.Offline && n.id == \"\"", ENG, NEXT),
  ("a node that looks isn't heard before its presence lands", S, "return is || n.id == n.self.ID\n}\n\n// known", "return is\n}\n\n// known", ENG, NEXT),
  ("one that somebody stopped is unknown", S, "return n.there() || stopped || member || n.kept[n.id]", "return n.there() || stopped && n.id == \"\" || member || n.kept[n.id]", ENG, COMES),
  ("one that the broker alone counts is unknown", S, "return n.there() || stopped || member || n.kept[n.id]", "return n.there() || stopped || member && n.id == \"\" || n.kept[n.id]", ENG, COMES),
  ("one that the logs alone count is unknown", S, "return n.there() || stopped || member || n.kept[n.id]", "return n.there() || stopped || member", ENG, COMES),
  ("any id is known", S, "return n.there() || stopped || member || n.kept[n.id]", "return true || n.there() || stopped || member || n.kept[n.id]", ENG, COMES),
  ("one that runs seats alone is out while it runs", S, "return !n.there() && !member && n.counted[n.id] == 0", "return !member && n.counted[n.id] == 0", ENG, AGAIN),
  ("one that the broker counts is out", S, "return !n.there() && !member && n.counted[n.id] == 0", "return !n.there() && (member || n.counted[n.id] == 0)", ENG, AGAIN),
  ("one that a log counts is out", S, "return !n.there() && !member && n.counted[n.id] == 0", "return !n.there() && !member", ENG, AGAIN),
  ("any way down is one for good", S, "entry != nil && entry.Reason == coord.AwayStop", "entry != nil", ENG, NEXT),
  ("the node that looks does nothing before its presence lands", S, "	if n.id != n.self.ID && !slices.ContainsFunc(out", "	if false && !slices.ContainsFunc(out", ENG, COMES),
  ("one that is to go stays", S, "return slices.DeleteFunc(out, func(p placement.NodeProfile) bool { return goes[p.ID] })", "return out", ENG, COMES),
  # Its copies.
  ("a stream's only copy is given up", S, "stays := !moves && len(s.On) > 1 && ", "stays := !moves && ", ENG, NEXT),
  ("a copy that is on its way goes as if it weren't", S, "stays := !moves && ", "stays := ", ENG, NEXT + "|" + COMES),
  ("a copy is given up that may be the last whole one", S, "			why = n.servers.unsure(s.FleetStream, n.peer)\n		} else {", "		} else {", ENG, NEXT),
  ("a copy moves that others have no room for", S, "			why = n.servers.holdsBack(s.FleetStream, n.peer)\n", "", ENG, NEXT),
  ("whoever looks first knows how a copy comes along", S, "case moves && (!s.read || s.onItsWay(now)):", "case moves && s.onItsWay(now):", ENG, COMES),
  ("a copy that comes no nearer is waited for", S, "case moves && (!s.read || s.onItsWay(now)):", "case moves:", ENG, NEXT),
  ("the last that waits is told, not the first", S, 'out.waits = cmp.Or(out.waits, s.Name+" can\'t leave it yet: "+why)', 'out.waits = s.Name + " can\'t leave it yet: " + why', ENG, NEXT),
  ("a copy that every other has is moved", S, "		case !stays:\n			out.ready", "		default:\n			out.ready", ENG, NEXT),
  ("the only copy isn't missed", S, "		case len(s.On) == 1:\n			only = append(only, words.Said(s.Name))\n", "", ENG, NEXT + "|" + COMES),
  ("one that can't be read isn't missed", S, "			unread = append(unread, words.Said(s.Name))\n", "", ENG, NEXT),
  ("copies that nobody compared aren't missed", S, "			if why := n.servers.unsure(s.FleetStream, n.peer); why != \"\" {", "			if why := \"\"; why != \"\" {", ENG, NEXT),
  # What comes next.
  ("what it had is given up unasked", S, 'if lost := n.lost(); lost != "" && !is.Force {', 'if lost := n.lost(); lost != "" && is.Force {', ENG, NEXT),
  ("force doesn't give up what it had", S, 'if lost := n.lost(); lost != "" && !is.Force {', 'if lost := n.lost(); lost != "" {', ENG, NEXT),
  ("the broker still counts it", S, "		return removalNext{step: coord.RemovalLeaves, deed: removalLeaves}\n", "		return removalNext{step: coord.RemovalLeaves, deed: removalEvicts}\n", ENG, NEXT),
  ("one log may still count it", S, "case n.counted[n.id] > 0:", "case n.counted[n.id] > 1:", ENG, NEXT),
  ("one that was out stays so though it runs", S, "	if is.Step != coord.RemovalMoves {\n", "	if is.Step == coord.RemovalStops {\n", ENG, NEXT),
  ("one is told that nobody hears", "internal/engine/nodesight.go", "	case !n.heard():\n		// One that ended", "	case false:\n		// One that ended", "./internal/engine/", "TestWhatComesNextForANodeThatGoes"),
  ("two copies go at once", S, "	case at.onItsWay:\n", "", ENG, NEXT),
  ("no copy goes", S, "	case len(at.ready) > 0:\n", "	case len(at.ready) > 1000:\n", ENG, NEXT),
  ("what waits holds up one that goes down", S, 'case is.Step == coord.RemovalMoves && at.waits != "" && !is.Force:', 'case at.waits != "" && !is.Force:', ENG, NEXT),
  ("it stops with a copy that others need", S, 'case is.Step == coord.RemovalMoves && at.waits != "" && !is.Force:', 'case is.Step == coord.RemovalMoves && at.waits != "" && is.Force:', ENG, NEXT),
  ("force waits for its copies", S, 'case is.Step == coord.RemovalMoves && at.waits != "" && !is.Force:', 'case is.Step == coord.RemovalMoves && at.waits != "":', ENG, NEXT),
  ("what another one told it will do", S, "case down != nil && told == removalOrder(is, NodeStop):", "case down != nil:", ENG, NEXT),
  ("it is told once and never again", S, "case down != nil && told == removalOrder(is, NodeStop):", "case told == removalOrder(is, NodeStop):", ENG, NEXT),
  ("one on its way down starts at once", S, "	case n.goesDown() != nil: // Nothing keeps it from that any more, and it starts once it is down.\n", "", ENG, BACK),

  ("one that nothing answers for is told to start", S, '	case stopped.Boot != "": // Else nothing answers for it there.\n', '	case stopped.Node != "":\n', ENG, BACK),
  ("one that is stopped is only waited for", S, '	case stopped.Boot != "": // Else', '	case stopped.Boot == n.id: // Else', ENG, BACK),
  ("it is over while a log has evicted it", S, "case n.evicted[n.id] == 0:", "case n.evicted[n.id] < 3:", ENG, BACK),
  ("one that is down is counted again", S, "	case !n.there():\n		out.waits", "	case false:\n		out.waits", ENG, BACK),
  # What it comes to.
  ("its own removal before this one counts", R, "		if r.Node != n.id {\n			goes[r.Node]", "		if true {\n			goes[r.Node]", ENG, COMES),
  ("one that comes back goes", R, "goes[r.Node] = r.Step != coord.RemovalReturns", "goes[r.Node] = true", ENG, COMES),
  ("one that goes before it stays", R, "goes[r.Node] = r.Step != coord.RemovalReturns", "goes[r.Node] = false", ENG, COMES),
  ("what only it does is done without", R, "if whys := n.unlessForced(goes, needed); len(whys) > 0 && !force {", "if whys := n.unlessForced(goes, needed); len(whys) > 0 && force {", ENG, COMES),
  ("force gets past nothing", R, "if whys := n.unlessForced(goes, needed); len(whys) > 0 && !force {", "if whys := n.unlessForced(goes, needed); len(whys) > 0 {", ENG, COMES),
  ("force gets past what nothing could undo", R, "	if whys := n.never(goes); len(whys) > 0 {", "	if whys := n.never(goes); len(whys) > 0 && !force {", ENG, COMES),
  ("one server alone is enough", R, "case len(stay) < 2:", "case len(stay) < 1:", ENG, COMES),
  ("half of the servers decide", R, "need := (len(stay)+1)/2 + 1", "need := len(stay)/2 + 1", ENG, COMES),
  ("the servers of nodes that go stay", R, "		if peers[p.Peer] {\n			continue\n		}\n", "", ENG, COMES),
  ("the last that keeps the data goes", R, "n.keepsData() && !slices.ContainsFunc(stays, data)", "false && !slices.ContainsFunc(stays, data)", ENG, COMES),
  ("nobody is left to see to it", R, "	if !slices.ContainsFunc(stays, func(p placement.NodeProfile) bool { return p.RunsWorkers() }) {", "	if len(stays) == 0 {", ENG, COMES),
  ("one that is down kept no data", R, "return n.kept[n.id] || there && profile.HoldsData()", "return there && profile.HoldsData()", ENG, COMES),
  ("one that wrote nothing yet keeps no data", R, "return n.kept[n.id] || there && profile.HoldsData()", "return n.kept[n.id] || there && profile.HoldsData() && n.id == \"\"", ENG, COMES),
  ("the node that looks does nothing for itself", R, "	if n.id == n.self.ID {\n		return n.self, true\n	}\n", "", ENG, COMES),
  ("one that runs has lost what only it has", R, '	if !n.there() {\n		if lost := n.lost(); lost != "" {', '	if true {\n		if lost := n.lost(); lost != "" {', ENG, COMES),
  ("what goes with one that is down isn't said", R, '	if !n.there() {\n		if lost := n.lost(); lost != "" {', '	if false {\n		if lost := n.lost(); lost != "" {', ENG, COMES),
  ("the node that looks is down", R, "Runs: runs || n.id == n.self.ID,", "Runs: runs,", ENG, COMES),
  ("one that is down runs", R, "Runs: runs || n.id == n.self.ID,", "Runs: runs || true,", ENG, COMES),
  ("others are given what is lost already", R, "	if n.there() {\n		at := n.copies(now)", "	if true {\n		at := n.copies(now)", ENG, COMES),
  ("what it waits for first isn't said", R, 'if at.waits != "" {', 'if false && at.waits != "" {', ENG, COMES),
  ("fewer copies aren't said", R, "if at.stay > 0 {", "if at.stay > 100 {", ENG, COMES),
  ("two that are left aren't said", R, "len(stay) == 2 {", "len(stay) == 1 {", ENG, COMES),
  ("what is kept there alone isn't said", R, "	if n.keepsData() {\n		out.Warnings", "	if false {\n		out.Warnings", ENG, COMES),
  # The request.
  ("a check is kept", R, "	if check {\n		return viewOfRemoval(next), nil\n	}\n", "", ENG, KEPT),
  ("one that is under way starts over", R, "if is.Version != 0 && is.Step != coord.RemovalReturns {", "if false && is.Step != coord.RemovalReturns {", ENG, KEPT),
  ("one that somebody has back can't be removed", R, "if is.Version != 0 && is.Step != coord.RemovalReturns {", "if is.Version != 0 {", ENG, HAD),
  ("asked again it is written again", R, "	if (!ask.Now || is.Now) && (!ask.Force || is.Force) {\n		return out, nil\n	}\n", "", ENG, KEPT),
  ("whoever hurries it isn't named", R, "	is.By, is.ByKind, is.OperatorID = ask.By.Name, ask.By.Kind, ask.By.OperatorID\n", "", ENG, KEPT),
  ("a newer node's words go with it", R, "Extra: is.Extra, ", "", ENG, HAD),
  ("the streams aren't read", R, "	if err == nil {\n		err = r.e.copiesOn(ctx, fleet, ask.Node)\n	}\n", "", ENG, KEPT),
  ("one is judged without what can't be read", R, "		err = r.e.copiesOn(ctx, fleet, ask.Node)\n", "		_ = r.e.copiesOn(ctx, fleet, ask.Node)\n", ENG, BLIND),
  ("anything is had back", R, "	case !found:\n", "	case !found && node == \"\":\n", ENG, HAD),
  ("one is had back again and again", R, "	case is.Step == coord.RemovalReturns:\n		return viewOfRemoval(is), nil\n", "", ENG, HAD),
  ("its evictions' operation stays", R, "is.OpID, is.Now, is.Force = newRemovalOp(is.At), false, false", "is.Now, is.Force = false, false", ENG, HAD),
  ("what hurried it stays", R, "is.OpID, is.Now, is.Force = newRemovalOp(is.At), false, false", "is.OpID, is.Force = newRemovalOp(is.At), false", ENG, HAD),
  ("what it waited for stays", R, 'is.Step, is.Since, is.Copies, is.Waits = coord.RemovalReturns, clock.Started(), 0, ""', "is.Step, is.Since, is.Copies = coord.RemovalReturns, clock.Started(), 0", ENG, HAD),
  ("the first write in between ends it", R, "for range removalTries {", "for range 1 {", ENG, ANSWER),
  ("it is asked for ever", R, "for range removalTries {", "for range removalTries + 1 {", ENG, ANSWER),
  ("a write that nobody answered is a fault", R, '		return NodeRemovalView{}, fmt.Errorf("%w: %w", ErrRemovalUnanswered, err)\n', "		return NodeRemovalView{}, err\n", ENG, ANSWER),
  ("they are listed by node", R, "	slices.SortStableFunc(all, func(a, b coord.NodeRemoval) int { return a.At.Compare(b.At) })\n", "", ENG, LISTED),
  # The duty.
  ("it is asked for where nobody goes", D, "	if len(all) > 0 {\n		held, err", "	if true {\n		held, err", ENG, DUTY),
  ("it is asked for at each look", D, "|| !d.claimed.IsZero() && time.Since(d.claimed) < nodeRemovalsLook {", "{", ENG, DUTY),
  ("whoever lost it knows what it knew", D, "		d.claimed, d.seen, d.told, d.quiet = time.Time{}, nil, nil, 0\n", "", ENG, DUTY),
  ("whoever hasn't it sees to them", D, "	if err != nil || !held {\n", "	if err != nil || held && d == nil {\n", ENG, DUTY),
  ("it never slows down", D, "	if d.quiet++; news {\n", "	if d.quiet++; true || news {\n", ENG, WAY),
  ("one that is out is looked at as often", D, "func(is coord.NodeRemoval) bool { return is.Step != coord.RemovalOut })", "func(is coord.NodeRemoval) bool { return true })", ENG, WAY),
  ("one that is out never goes again", D, "(is.Step != coord.RemovalOut || unread == nil && !fleet.of(is.Node, nil).gone())", "is.Step != coord.RemovalOut", ENG, AGAIN),
  ("one that comes back goes first", D, "return is.Step != coord.RemovalReturns && (is.Step", "return (is.Step", ENG, TURN),
  ("all go at once", D, '			next = removalNext{step: is.Step, copies: is.Copies, waits: "the removal of " + all[goes].Node + " comes first"}\n',
      "			next = fleet.of(is.Node, d.seen).next(is, d.told[is.Node], d.now())\n", ENG, TURN),
  ("one that comes back waits for another's streams", D, "case fleet == nil || !returns && unread != nil:", "case fleet == nil || unread != nil:", ENG, TURN),
  ("one goes by streams that nobody could read", D, "case fleet == nil || !returns && unread != nil:", "case fleet == nil:", ENG, WAITS),
  ("the streams of the time before are kept", D, "		d.seen = nil // It says", "		_ = d.seen // It says", ENG, ANEW),
  ("what it was told the time before is kept", D, "		delete(d.told, is.Node) // Another removal of it tells it anew.\n", "", ENG, ANEW),
  ("the step is written once it is done", D, '		kept, ok, err := d.keep(ctx, was, is)\n		if err != nil || !ok {\n			return kept, false, err\n		}\n', "		kept, _, _ := d.keep(ctx, was, is)\n", ENG, RECORD),
  ("the wait of the step before stays", D, '		is.Waits = ""\n		kept', "		kept", ENG, WAY),
  ("a wait moves when it last came further", D, "	if came {\n		is.Since", "	if true {\n		is.Since", ENG, FURTHER),
  ("it never comes further", D, "	if came {\n		is.Since", "	if false {\n		is.Since", ENG, FURTHER),
  ("a wait longer than a record takes ends it", D, "	is.Waits = coord.FitText(is.Waits, coord.MaxRemovalWaitsBytes)\n", "", ENG, WAITS),
  ("a stream that nobody takes holds the others up", D, '			why = cmp.Or(why, "the broker finds no other server for "+stream)\n', '			return "the broker finds no other server for " + stream\n', ENG, WAITS),
  ("one that stops already can't", D, "err != nil && !errors.Is(err, does) {", "err != nil || does == nil {", ENG, HOLDER + "|" + WAITS),
  ("one that starts already can't", D, "	if op == NodeStart {\n		does = ErrNodeStarting\n	}\n", "", ENG, WAITS),
  ("what it was told is forgotten", D, "	d.told[is.Node] = order\n", "	_ = order\n", ENG, WAY),
  ("its order isn't hurried", D, "Now: is.Now, Force: is.Force,", "Force: is.Force,", ENG, RECORD),
  ("one that catches up waits for somebody", D, '	if _, behind := errors.AsType[*statelog.ReadmissionRefusal](err); behind {\n		return "", is.OpID, false\n	}\n', "", ENG, WAITS),
  ("the operation is kept that can't finish", D, '			return "", newRemovalOp(d.now()), true\n', '			return "", is.OpID, true\n', ENG, WAITS),
  ("a log that isn't done is no wait", D, '			why = cmp.Or(why, fmt.Sprintf("%s sees to it', '			_ = cmp.Or(why, fmt.Sprintf("%s sees to it', ENG, WAITS),
  ("what to do about a refusal isn't said", D, '		said += ": " + remedied.Remedy().Detail\n', "		_ = remedied\n", ENG, WAITS),
  ("a request waits for the next look", D, "	case <-d.heard:\n	}\n", "	}\n", ENG, ONCE),
  ("it goes on once it is stopped", D, "	d.watch.stop()\n	d.loop.stop()\n", "	d.watch.stop()\n", ENG, ONCE),
  # As a node starts, and is told to.
  ("it isn't asked before it joins", O, "		if removed, is := errors.AsType[*NodeRemoved](err); is {\n			return removed\n", "		if removed, is := errors.AsType[*NodeRemoved](err); is && removed == nil {\n			return removed\n", ENG, ENDS),
  ("it isn't asked once it has joined", O, "		if err := removedFrom(ctx, b, js, id); err != nil {\n			return jetstream.Making{}, err\n		}\n", "", ENG, ENDS),
  ("any removal keeps it out", O, "	case found && is.StaysOut():\n		return &NodeRemoved{Removal: is}\n	}\n	return nil\n}\n\n// asksToJoin", "	case found:\n		return &NodeRemoved{Removal: is}\n	}\n	return nil\n}\n\n// asksToJoin", ENG, ENDS),
  ("it doesn't join where nobody can say", O, "so it is read once it has\")\n		}\n		return nil\n", "so it is read once it has\")\n		}\n		return err\n", ENG, ENDS),
  ("a removal that can't be read is none", O, '		return fmt.Errorf("engine: look whether somebody removed this node: %w", err)\n', "		return nil\n", ENG, ENDS),
  ("one that is to stay out is started", N, "	if order.Op == NodeStart || order.Op == NodeRestart {\n		// NOBODY STARTS", "	if order.Op == NodeRestart {\n		// NOBODY STARTS", ENG, NOBODY),
  ("one that is to stay out is restarted", N, "	if order.Op == NodeStart || order.Op == NodeRestart {\n		// NOBODY STARTS", "	if order.Op == NodeStart {\n		// NOBODY STARTS", ENG, NOBODY),
  ("one that goes can't be stopped", N, "	if order.Op == NodeStart || order.Op == NodeRestart {\n		// NOBODY STARTS", "	if true {\n		// NOBODY STARTS", ENG, NOBODY),
  ("a removal that can't be read leaves a node down", N, "it finds that out as it starts\")\n	}\n	return nil\n", "it finds that out as it starts\")\n	}\n	return err\n", ENG, NOBODY),
  ("the logs alone count a removed one again", L, "	if err := g.staysOut(judge, req.Node); err != nil {", "	if err := g.staysOut(judge, req.Node); false {", ENG, LOGS),
  ("one that somebody removed runs on without a parent", Q, "case order.Op == NodeStop && !e.hasParent && !removed:", "case order.Op == NodeStop && !e.hasParent:", ENG, ORDER),
  ("any node stops that nothing leaves down", Q, "case order.Op == NodeStop && !e.hasParent && !removed:", "case order.Op == NodeStop && !e.hasParent && false:", ENG, ORDER),
  # Who hears of it.
  ("a removed node is gone", G, "		if r.Step != coord.RemovalReturns {\n			passed[r.Node] = true\n", "		if r.Step == \"\" {\n			passed[r.Node] = true\n", ENG, GONE),
  ("one that comes back is passed over", G, "		if r.Step != coord.RemovalReturns {\n			passed[r.Node] = true\n		}\n", "		passed[r.Node] = true\n", ENG, GONE),
  ("a removed node should run", C, "slices.ContainsFunc(n.removals,\n			func(is coord.NodeRemoval) bool { return is.Node == node && is.Step != coord.RemovalReturns })", "false", ENG, SHOULD),
  ("one that somebody has back may stay down", C, "return is.Node == node && is.Step != coord.RemovalReturns })", "return is.Node == node })", ENG, SHOULD),
  ("removals that can't be read are none", C, "n.where == nil || !n.removalsRead {", "n.where == nil {", ENG, PART),
  ("each that goes waits", C, "|| !returns && goes {", "{", ENG, SEES),
  ("one that is out waits", C, "if is.Step == coord.RemovalOut || !returns", "if !returns", ENG, SEES),
  ("one that comes back holds the others' alarm up", C, "goes = goes || !returns", "goes = true", ENG, SEES),
  ("unread removals alarm nobody", C, "	if n.removalsRead {\n		out.NodeRemovals", "	if true {\n		out.NodeRemovals", ENG, SEES),
  # What the store keeps.
  ("one is gone while it goes", CO, "return r.Step == RemovalOut && !r.StoredAt.Before(wrote)", "return !r.StoredAt.Before(wrote)", COORD, "TestANodeIsGoneOnceItIsOutAndUntilItWritesAgain"),
  ("one that writes again is gone", CO, "return r.Step == RemovalOut && !r.StoredAt.Before(wrote)", "return r.Step == RemovalOut", COORD, "TestANodeIsGoneOnceItIsOutAndUntilItWritesAgain"),
  ("one that is told to go may start", CO, "return r.Step == RemovalStops || r.Step == RemovalLeaves", "return r.Step == RemovalLeaves", COORD, "TestANodeStaysOutFromWhenItIsToldToGoDown"),
  ("one that gives its copies away stays out", CO, "return r.Step == RemovalStops || r.Step == RemovalLeaves", "return r.Step == RemovalMoves || r.Step == RemovalStops || r.Step == RemovalLeaves", COORD, "TestANodeStaysOutFromWhenItIsToldToGoDown"),
  ("a removal without an instant is kept", CO, "case r.At.IsZero() || r.Since.IsZero():", "case r.At.IsZero():", MEM, TWIN),
  ("the store writes over another's", KR, "	if r.Version == 0 {\n		return nodeRemovalClass.create", "	if false {\n		return nodeRemovalClass.create", KV, STORE),
  ("the twin writes over another's", MR, "	if r.Version != f.removals[r.Node].Version {\n		return coord.NodeRemoval{}, false, nil\n	}\n", "", MEM, TWIN),
  ("the twin takes back what has moved", MR, "|| version == 0 || held.Version != version {", "{\n		_ = held", MEM, TWIN),
  ("the twin's watch isn't told of one that is back", MR, "		w.push(coord.NodeRemovalUpdate{Node: node})\n", "		_ = w\n", MEM, TWIN),
  ("the store's listing answers all that is there", KP, "	if len(filters) == 0 { // Which would be a listing of the whole register.\n		return out, nil\n	}\n", "", KV, STORE),
  ("a removal that can't be read is left out", KP, '					return fmt.Errorf("coord: the removal at %s does not decode: %w", key, err)\n', "					return nil\n", KV, "TestOneUnreadableRecordFailsTheListingOfTheNodesAndIsNamed"),
  ("the twin answers what nobody asked for", MP, "	if read.Clocks {\n", "	if true {\n", MEM, TWIN),
  ("the media gate lists the clocks", X, "coord.NodeRecordsRead{Positions: true, CaptureStamps: true, Removals: true}", "coord.NodeRecordsRead{Positions: true, Clocks: true, CaptureStamps: true, Removals: true}", ENG, FLOOR),
  ("the media gate reads no removals", X, "coord.NodeRecordsRead{Positions: true, CaptureStamps: true, Removals: true}", "coord.NodeRecordsRead{Positions: true, CaptureStamps: true}", ENG, MEDIA),
  ("a removed node still reads", X, "			delete(out, r.Node)\n		}\n	}\n	var unsaid", "			delete(out, \"\")\n		}\n	}\n	var unsaid", ENG, MEDIA),
  ("a removed node still publishes", U, "if r := gone[a.NodeID]; !r.Gone(a.StoredAt) || !r.Gone(rows[a.NodeID]) {", "if true {", ENG, PUBLISH),
  ("its next process publishes unseen", U, "!r.Gone(a.StoredAt) || !r.Gone(rows[a.NodeID])", "!r.Gone(rows[a.NodeID])", ENG, PUBLISH),
  ("its row says nothing", U, "!r.Gone(a.StoredAt) || !r.Gone(rows[a.NodeID])", "!r.Gone(a.StoredAt)", ENG, PUBLISH),
  ("the files' move reads no admissions", U, "coord.NodeRecordsRead{Positions: true, Admissions: true, Removals: true}", "coord.NodeRecordsRead{Positions: true, Removals: true}", ENG, PUBLISH),
  ("a silent node's clock isn't read", SI, "coord.NodeRecordsRead{Positions: true, Clocks: true}", "coord.NodeRecordsRead{Positions: true}", ENG, "TestASilentNodeIsGoneOnceTheHostGraceIsOver|TestANodeWhoseStartsKeepFailingIsSilent"),
  # In whose name.
  ("the credential is lost", IA, "p := Principal{Login: a.Name, Via: a.OperatorID, Grants: grants}", "p := Principal{Login: a.Name, Grants: grants}", IAM, "TestWhoARecordNamesWritesUnderThatName"),

  ("a person without a seat is a machine", IA, "case a.Kind == ActorOperator && ValidLogin(a.Name):", "case a.Kind == ActorOperator && false:", IAM, "TestWhoARecordNamesWritesUnderThatName"),
  # The alarm.
  ("one that waits for nothing alarms", SA, 'return n.Waits != "" && n.For >= NodeRemovalGrace', "return n.For >= NodeRemovalGrace", LOG, "TestARemovalThatGetsNoFurtherIsRaised"),
  ("one that waits for a moment alarms", SA, 'return n.Waits != "" && n.For >= NodeRemovalGrace', 'return n.Waits != ""', LOG, "TestARemovalThatGetsNoFurtherIsRaised"),
  ("one that is taken back was removed", SA, "	if n.Returns {\n", "	if false {\n", LOG, "TestARemovalThatGetsNoFurtherIsRaised"),
  # The route.
  ("a check has to name the node twice", AR, "	if check {\n		named = nodeNamed\n	}\n", "", API, REACHES),
  ("a removal is taken unconfirmed", AR, "	named := nodeConfirmed\n", "	named := nodeNamed\n", API, REACHES),
  ("a check removes", AR, 'Force: asked.Get("force") == "true", Check: check,', 'Force: asked.Get("force") == "true",', API, REACHES),
  ("a removal isn't hurried", AR, 'Now: asked.Get("now") == "true", ', "", API, REACHES),
  ("a check is on record", AR, "	if !check {\n		a.auditNodeOrder", "	if true {\n		a.auditNodeOrder", API, REACHES),
  ("one had back is on record as removed", AR, "Action: types.NodeReadmit}", "Action: types.NodeRemove}", API, REACHES),
  ("force is offered for all", AR, "		if needed.Forced {\n", "		if true {\n", API, ANSWERED),
  ("one that nobody answered was refused", AN, "case errors.Is(err, engine.ErrNodeUnanswered), errors.Is(err, engine.ErrRemovalUnanswered):", "case errors.Is(err, engine.ErrNodeUnanswered):", API, ANSWERED),
  ("an order for a removed node fails", AN, '	case errors.As(err, &removed):\n		return refuse(http.StatusConflict, httpjson.CodeNodeRemoved, removed.Why(), "have it back first, if the fleet is to count it again")\n', "", API, ORDERED),
  ("a drained node takes no removal", AN, " || strings.HasPrefix(path, removePath)", "", API, "TestADrainedNodeTakesWhatBringsItBack"),
  ("a drained node has none back", AN, " || strings.HasPrefix(path, readmitPath)", "", API, "TestADrainedNodeTakesWhatBringsItBack"),
  ("the fleet's answer passes over what can't be read", QF, "		if removals, err = s.NodeRemovals.All(ctx); err != nil {\n			return nil, err\n		}\n", "		removals, _ = s.NodeRemovals.All(ctx)\n", ASKS, FLEET),
  ("a node that is removed was told to remove", NT, "	case NodeRemove:\n		said = \"had \" + e.Ordered + \" removed from the fleet\"\n", "", EVENTS, "TestARuntimeAuditRecordIsItsAuthors"),
  # The card, and what the Advisor says.
  ("the card of one under way says it all again", CA, '	case cards.Lookup(s.checked, "again") == true && !hurries:\n', '	case cards.Lookup(s.checked, "again") == nil && !hurries && s.query == nil:\n', CARDS, CARD),
  ("the card doesn't say that it goes on", CA, '	case cards.Lookup(s.checked, "again") == true:\n		return wire.Plain("That is under way already. ").Then(removedNodeGoes(s))\n', "", CARDS, CARD),
  ("the card has one that is down finish its work", CA, 'case cards.Lookup(s.checked, "runs") != true:', "case false:", CARDS, CARD),
  ("the card passes over the copies", CA, "	case copies > 0:\n", "	case copies > 1000:\n", CARDS, CARD),
  ("half a removal is asked for", AG, "Prepare its removal from the fleet, which ends that too, and ", "Take it out of the broker, and ", ADV, "TestAServerRemovedOnlyHalfwayIsNamed"),
  # The command.
  ("it removes without a word", CR, '"dry_run": confirm == ""', '"dry_run": false', CLI, CONFIRMS),
  ("another node's name will do", CR, "	case confirm != \"\" && confirm != node:\n		return fmt.Errorf(\"-confirm names %s, and the node to remove is %s\", confirm, node)\n", "", CLI, CONFIRMS),
  ("a look ends well", CR, '		return fmt.Errorf("nothing was done yet: run this again with -confirm %s", node)\n', "		return nil\n", CLI, CONFIRMS),
  ("one that is down finishes its work", CR, "	case !says.Runs:\n", "	case false:\n", CLI, CONFIRMS),
  ("one under way is still to be confirmed", CR, 'case confirm == "" && says.Again && !now && !force:', 'case false && confirm == "" && says.Again && !now && !force:', CLI, UNDER),
  ("no answer is a refusal", CR, "	if errors.As(err, &lost) {\n		fmt.Fprintln(stderr", "	if errors.As(err, &lost) && false {\n		fmt.Fprintln(stderr", CLI, REFUSED),
  ("it follows a node that is down", CR, "			case refused != nil && (refused.Code == string(httpjson.CodeEngineStopped) || refused.Code == string(httpjson.CodeEngineFailed)):", "			case refused != nil && refused.Code == string(httpjson.CodeEngineFailed):", CLI, FOLLOWS),
  ("one that somebody undid is done", CR, '			return fmt.Errorf("somebody has had %s back", node)\n', "			return nil\n", CLI, FOLLOWS),
  ("each thing is said again and again", CR, "		if now.doing() != said.doing() {\n", "		if true {\n", CLI, FOLLOWS),
  ("it gives up on a large copy", CR, 'if now.Waits == "" || !now.Since.Equal(said.Since) {', "if !now.Since.Equal(said.Since) {", CLI, GIVES),
  ("it never gives up", CR, 'if now.Waits == "" || !now.Since.Equal(said.Since) {', "if true {", CLI, GIVES),
  ("what one waits for isn't listed", CR, '	if r.Waits != "" {\n		said += " (waiting', '	if false {\n		said += " (waiting', CLI, ALL + "|" + UNDER),
  ("an engine of a removed node failed", ES, "	if refused, is := errors.AsType[*engine.NodeRemoved](err); is {\n		s.staysOut(refused.Removal, log)\n	}\n", "", CLI, "TestAnEngineOfARemovedNodeStaysDown"),
  ("the next one starts without the import", ES, "return s.parent.StayDown(by, s.next()...)", "return s.parent.StayDown(by)", CLI, "TestAnEngineOfARemovedNodeStaysDown"),
  # The broker.
  ("a guest waits for whoever doesn't listen", JG, "			takes <- err == nil\n", "			takes <- true\n", JS, "TestAMemberAsksOnlyWhereAnotherListens"),

  ("one that listens isn't enough", JG, "		if <-takes {\n			return true\n		}\n", "		if !<-takes {\n			return false\n		}\n", JS, "TestAMemberAsksOnlyWhereAnotherListens"),
]
BROKER = [  # On servers of their own, one after another.
  ("a refused start joins", JG, "	if err = cfg.MayJoin(ctx, guest.js); err != nil {\n		guest.Close()\n		return nil, err\n	}\n", "", JT, "TestAServerAsksWhetherItMayJoin"),
  ("one that nobody answers doesn't start", JG, '				"asked whether it may")\n		return nil, nil\n', '				"asked whether it may")\n		return nil, err\n', JT, "TestAServerAsksWhetherItMayJoin"),
  ("the whole server is asked to let go", JF, "server.JSApiStreamEvacuatePeerT, name)", "server.JSApiStreamRemovePeerT, name)", JT, "TestAServersCopiesMoveWhileTheyAreWritten|TestACopyThatNobodyElseCanTakeStays"),
  ("a stream that is gone can't be moved", JF, "case server.IsNatsErr(said, server.JSClusterPeerNotMemberErr, server.JSStreamNotFoundErr):", "case server.IsNatsErr(said, server.JSClusterPeerNotMemberErr):", JT, "TestACopyThatNobodyElseCanTakeStays"),
  ("nobody hears that no other takes it", JF, "			err = ErrNowhereElse\n", "			err = nil\n", JT, "TestACopyThatNobodyElseCanTakeStays"),
]
CLAIM = [  # The whole way, on three real nodes.
  ("nobody sees to the removals", "internal/engine/run.go", "	e.startNodeRemovals(ctx)\n", "", E2E, CLAIMS),
  ("a node starts unasked", BE, "	asksToJoin(b, &cfg)\n", "", E2E, CLAIMS),
  ("a node without a parent can't be removed", Q, "		_, removed = errors.AsType[*NodeRemoved](e.staysOut(ctx, e.id))\n", "", E2E, CLAIMS),
]

# Rewritten: these left a name that nothing read, which doesn't compile.
_NEW = {'an order for a removed node fails': ('\tcase errors.As(err, &removed):\n', '\tcase errors.As(err, &removed) && false:\n'), "the fleet's answer passes over what can't be read": ('\t\tif removals, err = s.NodeRemovals.All(ctx); err != nil {\n\t\t\treturn nil, err\n\t\t}\n', '\t\tif removals, err = s.NodeRemovals.All(ctx); err != nil {\n\t\t\tremovals = nil\n\t\t}\n')}
BREAKS = [(b[0], b[1], *_NEW[b[0]], *b[4:]) if b[0] in _NEW else b for b in BREAKS]

# What only its agents' placement ties to it.
_N, _E, _W = "internal/engine/noderemoval.go", "./internal/engine/", "TestWhatRemovingANodeComesTo"
BREAKS += [
  ("nobody hears of an agent that is bound to it", _N, "	if bound := n.bound(goes, seats); len(bound) > 0 {\n", "	if bound := n.bound(goes, seats); len(bound) > 99 {\n", _E, _W),
  ("its labels are passed over", _N, "(seat.Placement.Node == n.id || there && may(profile))", "(seat.Placement.Node == n.id || there && may(profile) && false)", _E, _W),
  ("its id is passed over once it is down", _N, "(seat.Placement.Node == n.id || there && may(profile))", "(there && may(profile))", _E, _W),
  ("one that another node may run is named", _N, "there && may(profile)) && !slices.ContainsFunc(others, may) {", "there && may(profile)) && len(others) > 0 {", _E, _W),
  ("one that nobody may run is named", _N, "(seat.Placement.Node == n.id || there && may(profile))", "(n.id != \"\" || there && may(profile))", _E, _W),
]

# A silent engine beside a broker that runs, and who gives a copy up.
_S, _G = "internal/engine/nodesight.go", "TestWhatComesNextForANodeThatGoes"
_J, _K, _L = "internal/queue/jetstream/fleetstreams.go", "./internal/queue/jetstream/", "TestACopyBeingMadeIsNoneYet"
BREAKS += [
  ("the copies of one that is silent stay", _S, "	case at.onItsWay:\n	case len(at.ready) > 0:\n", "	case !n.heard():\n	case at.onItsWay:\n	case len(at.ready) > 0:\n", _E, _G),
  ("nobody hears that one is silent", _S, "where.stopped[n.id]; !stopped {\n			out.waits", "where.stopped[n.id]; !stopped && n.id == \"\" {\n			out.waits", _E, _G),
  ("one that was stopped hangs", _S, "where.stopped[n.id]; !stopped {\n			out.waits", "where.stopped[n.id]; !stopped || n.id != \"\" {\n			out.waits", _E, _G),
  ("nobody gives a copy up", _J, "				s.Leave = append(s.Leave, id)\n", "				_ = id\n", _K, _L),
  ("everybody does while nobody is picked", _J, "if len(to.Replicas) > 0 && !slices.ContainsFunc", "if !slices.ContainsFunc", _K, _L),
]
