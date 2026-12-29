"""The streams stay within the servers there are, and a reader waits for them. Each part broken once."""
FS, FC, NR, ND, NS, BR, JP, DC = ("internal/" + f + ".go" for f in ("engine/fleetsettings", "engine/fleetsettingschange", "engine/noderemoval", "engine/noderemovalduty", "engine/nodesight", "engine/brokerroom", "jsprovision/jsprovision", "queue/jetstream/domainconsumer"))
EN, JPP, JSP, BRK = "./internal/engine/", "./internal/jsprovision/", "./internal/queue/jetstream/", "./internal/queue/jetstream/jetstreamtest/"
FITS, KEPT, BY, ATONCE, NOBODY, SIGHT, GOES, SAYS, READER, LIMIT = ("TestAStreamAsksForNoMoreCopiesThanItHasServers", "TestHowManyCopiesThereWereIsKeptBeforeAnyIsGivenUp", "TestNoStreamAsksForFewerCopiesThanANodeGoesBy",
  "TestWhatARemovedServerLeavesIsSeenToAtOnce", "TestWhatNobodySetIsOnlyTold", "TestWhatRemovingANodeComesTo", "TestNoNodeGoesByWhoseCopyAnotherGoes", "TestAConsumersRefusalSaysWhatToDo", "TestAReaderIsMadeOnceItsLogFitsItsServers",
  "TestAServersConsumerLimitIsNamedWhereItRefusesOne")
BREAKS = [
  # The streams ask for as many copies as they have servers.
  ("the streams stay as they are", FS, "	if uncounted == nil {\n		uncounted = f.fits(asks, want.over.Stream.Replicas)\n	}\n", "", EN, FITS),
  ("one whose copy is on its way is short of a server", FS, "return !s.Moving && s.Placed < s.Copies", "return s.Placed < s.Copies", EN, FITS),
  ("each comes to one copy", FS, "f.streams.SetStreamCopies(ctx, s.Name, s.Placed, s.left(f.now()))", "f.streams.SetStreamCopies(ctx, s.Name, 1, s.left(f.now()))", EN, FITS),
  ("nothing is on its way once it was asked for", FS, "min(s.Sure, s.Placed), true, f.now()", "min(s.Sure, s.Placed), false, f.now()", EN, FITS),
  ("how many servers there are isn't said", BR, "	if there := len(b.peers); there < copies {", "	if there := len(b.peers); there < 0 {", EN, FITS),
  # How many there were is kept.
  ("how many there were isn't kept", FS, "wrote, failed := f.remembers(asks, want)", "wrote, failed := false, error(nil)", EN, KEPT),
  ("the look that keeps it goes on", FS, "	if wrote {\n		return true, was, nil\n	}\n", "	_ = wrote\n", EN, KEPT),
  ("what is left is kept", FS, "had, short = max(had, stream.Copies), short || stream.short()", "had, short = max(had, stream.Placed), short || stream.short()", EN, KEPT),
  ("the last stream's number is kept", FS, "had, short = max(had, stream.Copies), short || stream.short()", "had, short = stream.Copies-stream.Copies%2, short || stream.short()", EN, KEPT),
  ("what somebody set is set anew", FS, "if !short || want.over.Stream.Replicas > 0 {", "if !short {", EN, FITS),
  ("what nobody set is set though no server is lost", FS, "if !short || want.over.Stream.Replicas > 0 {", "if want.over.Stream.Replicas > 0 {", EN, NOBODY),
  ("what else is set goes", FS, "change, err := want.given.Change(", "change, err := config.FleetSettings{}.Change(", EN, KEPT),
  ("it goes by whoever changed the settings last", FS, "	set.By, set.ByKind, set.OperatorID, set.At = fleetSettingsAuthor.Name, fleetSettingsAuthor.Kind, \"\", f.now()\n", "	set.At = f.now()\n", EN, KEPT),
  ("another's change is on the audit record as its own", FS, "	case ok:\n		log.WarnContext(ctx, \"fleet_copies_remembered\"", "	case ok || set.At == f.now():\n		log.WarnContext(ctx, \"fleet_copies_remembered\"", EN, KEPT),
  ("a write that fails is none", FS, "		return false, fmt.Errorf(\"set the fleet to the %d copies that its streams had: %w\", had, err)", "		return false, nil", EN, KEPT),
  ("the audit record has nothing of it", FS, "		f.audit(ctx, types.FleetSettingsChanged{ActorName: set.By, ActorKind: string(set.ByKind), Outcome: types.AuditApplied,\n			Settings: []types.FleetSettingMove{{Name: fleetCopies, After: strconv.Itoa(had)}}})\n", "", EN, KEPT),
  # Not where a node goes by more.
  ("nobody asks who goes by more", FS, "	if f.resting, _, err = f.rests(ctx, fewest); err != nil || f.resting != nil {\n		return err\n	}\n", "", EN, BY),
  ("where nobody can tell it goes on", FS, "err = f.rests(ctx, fewest); err != nil || f.resting != nil {\n		return err\n	}", "err = f.rests(ctx, fewest); f.resting != nil {\n		return err\n	}", EN, BY),
  ("it asks who goes by more than is set", FS, "err = f.rests(ctx, fewest)", "err = f.rests(ctx, set)", EN, BY),
  ("who goes by more isn't said", FS, "		if f.resting != nil {\n			unplaced += \", and \" + f.resting.need()\n		}\n", "", EN, BY),
  # At once, and by what the nodes say.
  ("a removal's change is left to the next look", ND, "		if d.tells != nil {\n			d.tells()\n		}\n", "", EN, ATONCE),
  ("no node is asked what it goes by", FS, "rests: e.FleetSettings().restsOnCopies,", "rests: func(context.Context, int) (*CopiesRestedOn, []string, error) { return nil, nil, nil },", EN, ATONCE),
  ("the engine puts nothing on the audit record", FS, "			operator.Audit(ctx, e.backends.Queue, types.NewFleetSettingsChanged(change))\n", "			_, _ = operator.Audit, change\n", EN, ATONCE),
  # A removal.
  ("a removal goes though another goes by its copy", NR, "		if rests, _ := n.needs.over(len(stay), goes); rests != nil {", "		if rests, _ := n.needs.over(len(stay), goes); rests != nil && len(stay) == 0 {", EN, SIGHT),
  ("the nodes' word isn't read for a removal", NS, "	if out.needs, err = e.copiesNeeded(ctx, out.where); err != nil {\n		return nil, fmt.Errorf(\"engine: read what the nodes say of themselves: %w\", err)\n	}\n", "", EN, GOES),
  ("one that goes counts among those that go by it", FC, "		case goes[node]:\n", "", EN, SIGHT),
  ("who hasn't said is passed over", NR, "		if _, unsaid := n.needs.over(len(stay), goes); len(unsaid) > 0 && len(stay) < config.SyncWindowCopies {", "		if _, unsaid := n.needs.over(len(stay), goes); len(unsaid) > 0 && len(stay) == 0 {", EN, SIGHT),
  ("who hasn't said is told of any fleet", NR, "len(unsaid) > 0 && len(stay) < config.SyncWindowCopies {", "len(unsaid) > 0 {", EN, SIGHT),
  ("one that hasn't said goes by none", FC, "			unsaid = append(unsaid, node)\n		case needs > to:", "			_ = unsaid\n		case needs > to:", EN, SIGHT),
  # A reader that the broker refuses.
  ("a reader's refusal ends it", JP, "return ok && (apiErr.ErrorCode == errCodeNoPeers || apiErr.ErrorCode == errCodeNoConsumerPeers)", "return ok && apiErr.ErrorCode == errCodeNoPeers", BRK, READER),
  ("a reader's refusal says nothing", JP, "	case ok && apiErr.ErrorCode == errCodeNoConsumerPeers:", "	case ok && apiErr.ErrorCode == errCodeNoConsumerPeers && stream == \"\":", JPP, SAYS),
  ("a log's reader doesn't say what to change", DC, "name, stream, err, jsprovision.ConsumerRefusal(stream, err))\n	}\n	return handle, nil", "name, stream, err, \"\")\n	}\n	return handle, nil", JSP, LIMIT),
]
