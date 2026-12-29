"""Step 3's wiring, second half: a node opens the store that the record names as every node is told of it, goes by it, and says how far it is.
Each part broken once."""
CO, CS, ME = "internal/coord/objectbackends.go", "internal/coord/nodestatusfiles.go", "internal/coord/memory/objectbackends.go"
WH, NX = "internal/objstore/whereabouts/whereabouts.go", "internal/objstore/move/next.go"
FS, OC, BC = "internal/fleetsecrets/fleetsecrets.go", "internal/config/objects.go", "internal/config/backup.go"
OB, BE, ST, CP, SZ, NR, TW, OJ, ML = ("internal/engine/" + f + ".go" for f in ("objectbackends", "backends", "filesstatus", "backupcopies",
  "fleetsizes", "nodestatusrecord", "tierwarnings", "objects", "memorylimit"))
NS = "internal/nodebudget/nodeshape/nodeshape.go"
E, W, M, C, F, G, N = ("./internal/engine/", "./internal/objstore/whereabouts/", "./internal/objstore/move/", "./internal/coord/",
  "./internal/fleetsecrets/", "./internal/config/", "./internal/nodebudget/nodeshape/")
TOLD, FOUND, FOLLOWS, SAYS, KEEPS, ONCE, APART, SIZED = ("TestAStoreThatEveryNodeIsToldOfIsOpenedAsItIsTold", "TestANodeFindsTheFilesOnTheBrokerWhereItIsTold",
  "TestANodeGoesByWhereTheFilesAre", "TestANodeSaysHowFarItIsWithTheFiles", "TestANodeSaysWhatKeepsItFromTheNextStore",
  "TestANodeSaysAtOnceThatItIsFurtherWithTheFiles", "TestNoBackupIsCopiedToWhereTheFilesAre", "TestASizeForFilesThatAreElsewhereIsRefused")
ANEW, AHEAD, SAME = "TestAStoreIsOpenedAnewOnceItsCredentialsAreOthers", "TestTheNextStoreIsOpenedAhead", "TestAStoreReachedInAnotherWayIsTheSame"
OFF = "TestTheBackupsAreKeptOffWhereTheFilesAre|TestBackupSettingsAreHeldToWhatTheyCanDo"
ROWS, KEYS, OPAQUE, BUFFERS = ("TestEveryNodeStatusRowsWidestRecordFitsItsBound", "TestAStoreThatEveryNodeIsToldOfNamesItsCredentials",
  "TestAWriteOnlyValueIsResolvedAndNeverRevealed", "TestEveryNodeCountsTheBuffersOfEachStoreItsFilesMayBeIn")
BREAKS = [
  # The record, and what a node says of it.
  ("a store told of is one that isn't", CO, "	return b.Told == o.Told && bytes.Equal(b.Settings, o.Settings)\n", "	return bytes.Equal(b.Settings, o.Settings)\n", W, "TestAStoreIsReachedAsBeforeUntilItOpensAnew|TestANodeGoesByTheNewestRecord"),
  ("a store reached in another way is the same", CO, "	return b.Told == o.Told && bytes.Equal(b.Settings, o.Settings)\n", "	return b.Told == o.Told\n", M, SAME),
  ("why a node can't use a store has any length", CS, "Why: fitWithin(u.Why, MaxUnopenedWhyBytes)", "Why: u.Why", C, ROWS),
  ("a node can't use any number of stores", CS, "	unopened := f.Unopened[:min(len(f.Unopened), MaxObjectBackends)]\n", "	unopened := f.Unopened\n", C, "TestANodeStatus|TestAStatusRecord|" + ROWS),
  ("the memory store forgets that the next store is told", ME, "		next := *b.Next\n", "		next := coord.ObjectBackend{Settings: b.Next.Settings, Extra: b.Next.Extra}\n", "./internal/coord/memory/", "TestFleetContract"),
  ("a caller's next store is the memory store's own", ME, "		next.Settings = slices.Clone(next.Settings)\n", "", "./internal/coord/memory/", "TestFleetContract"),
  # The follower.
  ("credentials that are others are never asked for", WH, "	look := time.NewTicker(renewedEvery)\n", "	look := time.NewTicker(1000 * renewedEvery)\n", W, ANEW),
  ("a store whose credentials are others stays as it is", WH, " && !slices.Contains(anew, is.Name) {\n		return before\n", " {\n		return before\n", W, ANEW),
  ("a store that is to be opened anew waits as long as before", WH, "				tries = 0 // What one is reached with is another, and the rest of it may follow at once.\n", "", W, ANEW),
  ("a store that doesn't open anew isn't reached any more", WH, "		is.Backend, is.entry = before.Backend, before.entry\n", "", W, ANEW),
  ("a store is opened anew where nobody knows", WH, "		case err != nil:\n			log.WarnContext(ctx, \"object_store_unasked\"", "		case err != nil && names == nil:\n			names = append(names, s.Name)\n			log.WarnContext(ctx, \"object_store_unasked\"", W, ANEW),
  ("which store it can't use is the first", WH, "Unopened{At: i, Name: s.Name, Why: s.why}", "Unopened{At: 0 * i, Name: s.Name, Why: s.why}", W, AHEAD),
  ("the next store is the first", WH, "		is.NextAt = len(w.at.stores) - 1\n", "		is.NextAt = 0 * len(w.at.stores)\n", W, AHEAD),
  ("nobody is told that a node goes by another record", WH, "	at.say(ctx, was)\n	w.changed()\n", "	at.say(ctx, was)\n", W, "TestANodeGoesByTheNewestRecord|TestTheNextStoreIsOpenedAhead|TestTheLastPutIntoAStoreThatIsLeftIsTold"),
  # The mover's step.
  ("a store that is reached in another way is told of as before", NX, "	named[at].Settings, named[at].Told = is.Settings, is.Told\n", "	named[at].Settings = is.Settings\n", M, SAME),
  # The credentials by name.
  ("a write-only value isn't resolved", FS, "	return s.value(ctx, name, false)\n", "	return s.value(ctx, name, true)\n", F, OPAQUE),
  ("a write-only value is revealed", FS, "	return s.value(ctx, name, true)\n", "	return s.value(ctx, name, false)\n", F, OPAQUE),
  ("a credential itself is told to every node", OC, "		if !is {\n			p.add(field(\"store.objects.s3.\"+of)", "		if !is && false {\n			p.add(field(\"store.objects.s3.\"+of)", G, KEYS),
  ("both credentials are the id", OC, "name(\"secret_access_key\", o.S3.SecretAccessKey)", "name(\"secret_access_key\", o.S3.AccessKeyID)", G, KEYS),
  # The opener.
  ("a node opens what its own file names whatever it is told", OB, "	case !store.Told && configured != fleet:\n		return config.StoreObjects{}, &ObjectStoreMismatchError{Configured: configured, Fleet: fleet}\n	case !store.Told:\n",
    "	case !store.Told && configured != fleet:\n		return config.StoreObjects{}, &ObjectStoreMismatchError{Configured: configured, Fleet: fleet}\n	case configured != \"\":\n", E, TOLD + "|" + FOUND),
  ("a node needs no telling to open what its file doesn't name", OB, "	case !store.Told && configured != fleet:\n", "	case !store.Told && configured != fleet && false:\n", E, FOUND + "|TestARunningNodeStoresNothingWhereTheFilesNoLongerAre"),
  ("the environment's credentials go first", OB, "	value, err := k.kept.Resolve(ctx, name)\n	if errors.Is(err, secrets.ErrNotFound) {\n		value, _ = config.EnvSource{}.Lookup(name)\n		err = nil\n	}\n",
    "	value, has := config.EnvSource{}.Lookup(name)\n	var err error\n	if !has {\n		if value, err = k.kept.Resolve(ctx, name); errors.Is(err, secrets.ErrNotFound) {\n			err = nil\n		}\n	}\n", E, TOLD),
  ("the environment's credentials stand in for a secret store that doesn't answer", OB, "	if errors.Is(err, secrets.ErrNotFound) {\n		value, _ = config.EnvSource{}.Lookup(name)\n", "	if err != nil {\n		value, _ = config.EnvSource{}.Lookup(name)\n", E, TOLD),
  ("a credential that is kept nowhere is none", OB, "	case value == \"\":\n		return \"\", fmt.Errorf(\"the company's files are reached with", "	case value == \"\" && false:\n		return \"\", fmt.Errorf(\"the company's files are reached with", E, TOLD),
  ("another secret goes unnoticed", BE, "(id != bucket.AccessKeyID || secret != bucket.SecretAccessKey), err\n", "id != bucket.AccessKeyID && secret != \"\", err\n", E, TOLD),
  ("another id goes unnoticed", BE, "(id != bucket.AccessKeyID || secret != bucket.SecretAccessKey), err\n", "id != \"\" && secret != bucket.SecretAccessKey, err\n", E, TOLD),
  ("a node that is told is reached by its own credentials", BE, "	if bucket.AccessKeyID, bucket.SecretAccessKey, err = keys.read(ctx); err != nil {\n		return objwhereabouts.Opened{}, err\n	}\n", "	if _, _, err = keys.read(ctx); err != nil {\n		return objwhereabouts.Opened{}, err\n	}\n", E, TOLD),
  # What a node goes by of itself.
  ("a node's memory has its file's store alone", OB, "	for _, store := range append([]coord.ObjectBackend{record.In}, record.Also...) {\n", "	for _, store := range []coord.ObjectBackend{record.In} {\n", E, FOLLOWS + "|" + SIZED),
  ("a node's memory has the next store too", OB, "	for _, store := range append([]coord.ObjectBackend{record.In}, record.Also...) {\n", "	for _, store := range record.Named() {\n", E, FOLLOWS),
  ("a node's memory goes by its file", ML, "append(e.backends.filesIn(boot.Store.Objects), more...)", "append([]config.StoreObjects{boot.Store.Objects}, more...)", E, FOLLOWS),
  ("a node says that it runs on what its file names", OB, "	out := *boot\n	out.Store.Objects = is\n	return &out\n", "	out := *boot\n	_ = is\n	return &out\n", E, FOLLOWS + "|" + SIZED),
  ("how much the broker's bucket may hold is forgotten", OB, "		is.NatsMaxBytes = own.NatsMaxBytes // How much it may hold there is a setting of its own.\n", "", E, FOLLOWS),
  ("a warning of the store that the file names", TW, "config.NodeTierWarnings(e.backends.Over(e.boot), cfg", "config.NodeTierWarnings(e.boot, cfg", E, FOLLOWS),
  ("the broker's bucket has a size wherever the files are", SZ, "	if name == natsobj.Stream && !slices.ContainsFunc(", "	if name == natsobj.Stream && false && !slices.ContainsFunc(", E, SIZED),
  ("a node counts its first store's buffers alone", NS, "		w.ObjectBuffers += ObjectBuffers(store)\n", "		w.ObjectBuffers = BackupBuffers(boot) + ObjectBuffers(store)\n", N, BUFFERS),
  ("a node seals boxes only where the last store is a bucket", NS, "		bucket = bucket || store.BackendOrDefault() == config.ObjectBackendS3\n", "		bucket = store.BackendOrDefault() == config.ObjectBackendS3\n", N, BUFFERS),
  # What it says of the files.
  ("a node says nothing of the files", NR, "Files: e.filesStatus(),", "Files: nil,", E, ONCE + "|TestANodesStatusRowsLeaveItsPresenceLease"),
  ("a node says how far it is with its next row", OJ, "		e.backends.Objects.Run(ctx, e.statusRowsMoved)\n", "		e.backends.Objects.Run(ctx, func() {})\n", E, ONCE),
  ("an address that is no good any more is said", ST, "	if left <= 0 {\n		return fleettime.Deadline{}\n	}\n", "", E, SAYS),
  ("an address is stamped at each look", ST, "held != nil && held.at.Equal(at) {", "held != nil && held.at.Equal(at) && false {", E, SAYS),
  ("why a store doesn't open is left out", ST, "Why: events.Diagnostic(store.Why.Error())", "Why: events.Diagnostic(\"\")", E, SAYS),
  ("what else keeps a node from the next store is left out", ST, "		if err := e.cantTake(*is.Next); err != nil {\n", "		if err := e.cantTake(*is.Next); err != nil && false {\n", E, KEEPS),
  ("its memory keeps no node from the next store", ST, "	return e.memoryHolds(files)\n}\n", "	return nil\n}\n", E, KEEPS),
  ("its backups keep no node from the next store", ST, "	if err := e.apartFromBackups(files); err != nil {\n		return err\n	}\n", "", E, KEEPS),
  ("the memory is judged without the stores that it has", ST, "	budget := e.budgetNode(e.boot, files)\n", "	alone := *e.boot\n	alone.Store.Objects = files\n	budget := (&Engine{profile: e.profile, cores: e.cores}).budgetNode(&alone)\n", E, KEEPS + "|TestAMigrationIsJudgedOnThePassAndTheMovedNodeTogether"),
  # Its backups' bucket.
  ("backups are copied to where the files are", CP, "			if err := e.copiesApart(); err != nil {\n				return nil, err\n			}\n", "", E, APART),
  ("backups keep off where new files go alone", CP, "	for _, store := range e.backends.Objects.Record().Named() {\n", "	for _, store := range e.backends.Objects.Record().Named()[:1] {\n", E, APART),
  ("backups pass over a store that can't be read", CP, "		files, err := storeObjectsOf(store)\n		if err == nil {\n			err = e.apartFromBackups(files)\n		}\n", "		files, err := storeObjectsOf(store)\n		if err != nil {\n			continue\n		}\n		err = e.apartFromBackups(files)\n", E, APART),
  ("a bucket of one name at another provider is the files'", BC, "		strings.TrimSuffix(o.S3.Endpoint, \"/\") == strings.TrimSuffix(files.S3.Endpoint, \"/\") &&\n", "", G, OFF),
  ("backups may lie over the files", BC, "	if o.Holds(files) {\n", "	if o.Holds(files) && false {\n", G, OFF),
]
