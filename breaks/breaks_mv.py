"""Step 3's wiring, first half: a running node goes by the fleet's record of where the files are. Each part broken once."""
BE, OB, OJ, BA = ("internal/engine/" + f + ".go" for f in ("backends", "objectbackends", "objects", "boxarchives"))
UN, CO = "internal/objstore/whereabouts/unopened.go", "internal/objstore/collect/collect.go"
TK, PA, IN, AP = "internal/backup/backup.go", "internal/backup/objects.go", "internal/artifactupload/intent.go", "internal/api/backup.go"
E, B, U, A = "./internal/engine/", "./internal/backup/", "./internal/artifactupload/", "./internal/api/"
RUNS, READS, RIDES, ANEW, CEILING, SEALED = ("TestARunningNodeStoresNothingWhereTheFilesNoLongerAre", "TestANodeThatCantReadWhereTheFilesAreDoesntStart",
  "TestABackupKnowsWhetherTheBrokerHasEveryFile", "TestTheCollectorBeginsAnewInAnotherStore", "TestABucketThatTheFilesLeftIsNearNoCeiling", "TestABoxIsSealedOnlyIntoABucketEveryLogReaderReads")
UNDER, BEGUN = "TestABackupThatTheFilesMovedUnderIsRefused", "TestAnUploadIsBegunAnewOnceTheStoreTakesNoneFromAClient"
WH, PR = "internal/objstore/whereabouts/whereabouts.go", "internal/objstore/presign.go"
STARTS, OUTLIVES = "TestANodeStartsWhileFilesAreInAStoreItCantReach", "TestAnUploadOutlivesANodeThatDoesNotReachTheStore"
BREAKS = [
  # A node goes by the record.
  ("a node reads the record as it starts alone", OJ, "follows: startRunning(ctx, e.backends.Objects.Run)}", "follows: startRunning(ctx, func(ctx context.Context) { <-ctx.Done() })}", E, RUNS),
  ("a node opens what its own file names", BE, "configured != fleet {\n		return nil, &ObjectStoreMismatchError", "configured != fleet && false {\n		return nil, &ObjectStoreMismatchError", E, RUNS),
  ("a refusal without the type", BE, "		return nil, &ObjectStoreMismatchError{Configured: configured, Fleet: fleet}\n", "		return nil, errors.New((&ObjectStoreMismatchError{Configured: configured, Fleet: fleet}).Error())\n", E, RUNS),
  ("a node serves nothing until it reaches where the files went", WH, "		asked = slices.Concat(v.stores, v.left)\n", "		asked = v.stores\n", E, RUNS),
  ("a node starts only once it reaches every store", WH, "	w.tried(record.In, in, nil)\n	w.at.say(ctx)\n", "	w.tried(record.In, in, nil)\n	w.at.say(ctx)\n	for _, s := range w.at.stores {\n		if s.shut() {\n			return nil, s.why\n		}\n	}\n", E, STARTS),
  ("a store that a node can't reach is left out", WH, "	for _, s := range asked[1:] {\n", "	for _, s := range asked[1:] {\n		if s.shut() {\n			continue\n		}\n", E, STARTS),
  # The backup.
  ("where new files go is where all are", OJ, "kept.In.Name != objectsOnBroker || len(kept.Also) > 0 {", "kept.In.Name != objectsOnBroker {", E, RIDES),
  ("the broker has every file wherever they go", OJ, "kept.In.Name != objectsOnBroker || len(kept.Also) > 0 {", "len(kept.Also) > 0 {", E, RIDES),
  ("nothing ever moved", OJ, "		if err == nil && moved {\n			err = backup.ErrObjectsMoved\n", "		if err == nil && moved && false {\n			err = backup.ErrObjectsMoved\n", E, RIDES),
  ("a backup asks nobody whether the files are still there", TK, "		if err := still(ctx); err != nil {\n			return Manifest{}, err\n		}\n", "		_ = still\n", B, UNDER),
  ("a backup asks before the stream's snapshot", TK, "		streams, err := snapshotStreams(ctx, s.conn, s.api, s.timing, dest, stream)\n		if err != nil {\n			return Manifest{}, err\n		}\n		if err := still(ctx); err != nil {\n			return Manifest{}, err\n		}\n",
     "		if err := still(ctx); err != nil {\n			return Manifest{}, err\n		}\n		streams, err := snapshotStreams(ctx, s.conn, s.api, s.timing, dest, stream)\n		if err != nil {\n			return Manifest{}, err\n		}\n", B, UNDER),
  ("a backup asks twice which stream they are in", TK, "		if pass, err = s.newObjectPass(dest, path, last.objects, stream); err != nil {", "		if stream, _ = s.objects.ride(); stream == \"\" {\n			return Manifest{}, nil\n		}\n		if pass, err = s.newObjectPass(dest, path, last.objects, stream); err != nil {", B, UNDER),
  ("a backup refused over a move is a fault of the engine's", AP, "	case errors.Is(err, backup.ErrObjectsMoved):\n", "	case errors.Is(err, backup.ErrObjectsMoved) && false:\n", A, "TestABackupTheFleetsStateRefusesSaysWhatToDo"),
  # The collector.
  ("the collector keeps the schedule of the store before", OJ, "		d.collected, d.audited, d.resumed = time.Time{}, time.Time{}, false\n", "		d.resumed = false\n", E, ANEW),
  ("the collector keeps the findings of the store before", OJ, "		d.collector.Forget()\n", "", E, ANEW),
  ("a pass is recorded as the store's that files go into as it ends", OJ, "	if !duty.about(in) {\n		return\n	}\n", "	duty.about(in)\n", E, ANEW),
  ("the collector never hears that the store is another", OJ, "	if d.in == in {\n		return true\n	}\n", "	if d.in == in || d.in != \"\" {\n		return true\n	}\n", E, ANEW),
  ("a bucket's last reading stays once the files left it", OJ, "	duty.usage = usage // None once the last files have left the bucket, which would else be near its ceiling for good.\n", "	if held {\n		duty.usage = usage\n	}\n", E, CEILING),
  ("a bucket is read no more once new files go elsewhere", PR, "	for _, p := range s.keeping.Kept().each() {\n		r, ok := p.Backend.(Reserver)\n", "	for _, p := range []Place{s.keeping.Kept().In} {\n		r, ok := p.Backend.(Reserver)\n", E, CEILING),
  ("a bucket's gauges stay once the files left it", OJ, "	case !held:\n		e.unsetObjectsUsage()\n", "	case !held:\n", E, CEILING),
  # The rest.
  ("a box is sealed into the broker's bucket", BA, "	case e.backends.objectsIn() == objectsOnBroker:\n", "	case e.backends.objectsIn() == objectsOnBroker && false:\n", E, SEALED),
  ("an upload that nobody can sign is an error of the store", IN, "			if errors.Is(err, objstore.ErrDirectUnavailable) {\n", "			if errors.Is(err, objstore.ErrDirectUnavailable) && false {\n", U, BEGUN),
  ("an upload is over where one node doesn't reach the store", IN, "			if errors.Is(err, objstore.ErrDirectUnavailable) {\n", "			if errors.Is(err, objstore.ErrDirectUnavailable) || errors.Is(err, objstore.ErrUnanswered) {\n", U, OUTLIVES),
  ("every upload goes straight into the bucket", IN, "	direct = direct && reachesBucket(c.Authority.Origin)\n", "	direct = reachesBucket(c.Authority.Origin)\n", U, BEGUN),
]
