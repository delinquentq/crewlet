"""A restore puts a backup's files into the broker's own bucket too, and asks first whether the broker has room. Each part broken once."""
OB, RO, BS, NO, BG = ("internal/backup/objects.go", "internal/backup/room.go", "internal/backup/streams.go", "internal/objstore/natsobj/natsobj.go",
  "internal/queue/jetstream/budget.go")
SR = "internal/backup/restorestreams.go"
RR, RE, RC, WH = ("internal/engine/" + f + ".go" for f in ("restoreroom", "restore", "restorecopy", "objectbackends"))
B, N, J, E = "./internal/backup/", "./internal/objstore/natsobj/", "./internal/queue/jetstream/", "./internal/engine/"
LEFT, WANTS, THREE = ("TestABucketThatTheFilesHaveLeftIsInNoBackup", "TestTheRoomThatStreamsNeedIsWhatABrokerWants",
  "TestAStreamKeptInSeveralCopiesIsNoneForOneServer")
TAKES, READS = "TestTheRoomForFilesIsWhatTheyComeToTake", "TestACommandReadsTheRoomThatANodeDoes"
GIVES, BEFORE, LEAVES, ONTO = ("TestABucketForRestoredFilesHasRoomForThem", "TestTheRoomThatABrokerWillStartWithIsKnownBefore",
  "TestTheRoomOnABrokerIsWhatARestoreLeavesOfIt", "TestFilesOutOfABucketAreRestoredOntoTheBroker")
FITS, POINTS, FETCHED, DISK = ("TestABackupThatDoesNotFitTheNodeIsRefused", "TestTheRecordIsPointedAtAnotherStoreOnlyFromTheOneItNames",
  "TestACopyThatCannotBeRestoredIsNotFetched", "TestACopyTheDiskCannotRestoreIsRefused")
BREAKS = [
  # The bucket that the files have left.
  ("a bucket that the files left is copied", BS, "	names = slices.DeleteFunc(names, func(name string) bool { return name == without })\n", "", B, LEFT),
  ("the files' bucket is left out while every file is in it", OB, "	if o == nil || o.Bucket == stream {\n", "	if o == nil {\n", B, LEFT),
  ("a bucket that is left out is weighed", RO, "stored.Bytes == 0 || was.Name == without {", "stored.Bytes == 0 {", B, LEFT),
  # What the streams want.
  ("a stream wants what it holds beside its ceiling", SR, "			needs = max(needs, takes+max(most, holds))\n", "			needs = max(needs, takes+most+holds)\n", B, WANTS),
  ("a stream without a ceiling wants nothing", SR, "			needs = max(needs, takes+max(most, holds))\n", "			needs = max(needs, takes+most)\n", B, WANTS),
  ("a stream without a ceiling goes on taking what it holds", SR, "			takes += most\n", "			takes += max(most, holds)\n", B, WANTS),
  ("streams of any number of copies are counted as one", SR, "		if max(config.Replicas, 1) == copies {\n", "		if copies > 0 {\n", B, THREE),
  ("nobody hears of a stream's copies", SR, "most = max(most, config.Replicas, 1) })", "most = max(most, 1) })", B, THREE),
  # What the files want.
  ("what is stored with each piece is left out", NO, "return bytes + bytes/512 + int64(objects)<<10 }", "return bytes + int64(objects)<<10 }", N, TAKES),
  ("what names each object is left out", NO, "return bytes + bytes/512 + int64(objects)<<10 }", "return bytes + bytes/512 }", N, TAKES),
  # What the broker has.
  ("a command never asks the server itself", BG, "	if c.owned.holdsStreams() {\n		asked.server = c.owned\n	}\n", "", J, READS),
  ("a command asks for one copy", BG, "	return asked.budget(ctx, copies)\n}\n\n// storageAsked is", "	return asked.budget(ctx, 1)\n}\n\n// storageAsked is", J, READS),
  ("what goes counts as staying", RR, "		stays -= goes\n", "		stays -= 0 * goes\n", E, LEAVES),
  ("nothing on another's broker counts", RR, "	stays, goes := budget.Committed, int64(0)\n", "	stays, goes := 0*budget.Committed, int64(0)\n", E, LEAVES),
  ("a bucket that goes is one that stays", RR, "	if !slices.Contains(replace, natsobj.Stream) {\n", "	if len(replace) > 0 {\n", E, LEAVES),
  ("what is on the node's own counts though it goes", RR, "	if !broker.External() {\n		return room, nil", "	if !broker.External() && len(replace) == 0 {\n		return room, nil", E, LEAVES),
  ("the streams that go aren't free before the broker runs", RR, "max(free+stored-coming, 0)", "max(free+0*stored-coming, 0)", E, BEFORE),
  ("what is still to come is free before the broker runs", RR, "max(free+stored-coming, 0)", "max(free+stored, 0)", E, BEFORE + "|" + FETCHED),
  ("the limit that was written isn't read before the broker runs", RR, "	limit := b.Stream.StoreMaxBytes\n", "	limit := 0 * b.Stream.StoreMaxBytes\n", E, BEFORE + "|" + ONTO),
  ("another's broker is judged by this node's disk", RR, "	if b.Stream.URL != \"\" {\n", "	if b.Stream.URL != \"\" && false {\n", E, BEFORE),
  # What the bucket gets.
  ("the bucket gets all there is", RR, "	return max(min(wants, left-objectsCoordinationFloor), least), nil\n", "	return max(left+0*wants, least), nil\n", E, GIVES),
  ("the bucket takes the records' room", RR, "	return max(min(wants, left-objectsCoordinationFloor), least), nil\n", "	return max(min(wants, left), least), nil\n", E, GIVES),
  ("the bucket has no room to spare", RR, "files+files/2)\n", "files)\n", E, GIVES),
  ("the files' bytes alone are counted", RR, "natsobj.RoomFor(m.Objects.Objects, m.Objects.Bytes)", "m.Objects.Bytes", E, GIVES),
  ("a bucket that just fits is refused", RR, "	if least > left {\n", "	if least >= left {\n", E, GIVES + "|" + ONTO),
  ("a bucket that doesn't fit is tried", RR, "	if least > left {\n", "	if least > left && false {\n", E, GIVES + "|" + ONTO),
  ("streams that don't fit are tried", RR, "	if room.left >= 0 && needs > room.left {\n", "	if room.left >= 0 && needs > room.left && false {\n", E, GIVES + "|" + ONTO + "|" + FETCHED),
  ("a broker that states no limit has no room", RR, "	if room.left >= 0 && needs > room.left {\n", "	if needs > room.left {\n", E, GIVES),
  ("a broker that states no limit has none for a bucket", RR, "	if room.left >= 0 {\n		left = min(left, room.left-takes)\n	}\n", "	left = min(left, room.left-takes)\n", E, GIVES),
  ("the room that was written is passed over", RR, "	if written > 0 {\n		return written, nil\n	}\n", "", E, GIVES),
  ("files that don't fit into what was written are tried", RR, "	case written > 0 && files > written:\n", "	case written > 0 && files > written && false:\n", E, GIVES),
  ("files that don't fit into the bucket that is there are tried", RR, "	case room.bucket > 0 && files > room.bucket:\n", "	case room.bucket > 0 && files > room.bucket && false:\n", E, GIVES),
  ("a bucket that is there is taken for a new one", RR, "	case room.bucket > 0:\n		return room.bucket, nil\n", "", E, GIVES),
  ("files for a bucket of the node's take room on the broker", RR, "m.Objects.Dir != \"\" && b.Store.Objects.BackendOrDefault() == config.ObjectBackendNATS", "m.Objects.Dir != \"\"", E, GIVES + "|" + DISK),
  # The restore.
  ("the room is asked for once the broker runs alone", RE, "	if err = into.hasRoom(ctx, b, m); err != nil || opts.DryRun {\n		return report, err\n	}\n", "	if opts.DryRun {\n		return report, nil\n	}\n", E, ONTO),
  ("the room is never asked for once the broker runs", RE, "		into.broker = broker\n		if err = into.hasRoom(ctx, b, m); err != nil {\n			return report, err\n		}\n", "		into.broker = broker\n", E, ONTO),
  ("files go into no bucket on the broker", RE, "	if into.bucket > 0 {\n", "	if into.bucket > 0 && false {\n", E, ONTO),
  ("the bucket is made with any ceiling", RR, "openBucketOn(opening, b, broker.JetStream(), ceiling,", "openBucketOn(opening, b, broker.JetStream(), 2*ceiling,", E, ONTO),
  ("a record of several stores stays", WH, "		case held.In.Same(next) && len(held.Also) == 0 && held.Next == nil && !held.Closed:\n", "		case is == to.Identity():\n", E, POINTS + "|" + ONTO),
  ("a record that is part way isn't pointed", WH, "		case is != from && is != to.Identity():\n", "		case is != from:\n", E, POINTS),
  ("a record is pointed whatever it says", WH, "		case is != from && is != to.Identity():\n", "		case is != from && is != to.Identity() && false:\n", E, POINTS),
  ("streams of several copies are tried on one server", RE, "	case copies > 1:\n", "	case copies > 1 && false:\n", E, FITS),
  ("another's broker is taken for one server", RE, "	if b.Stream.URL != \"\" {\n		return nil\n	}\n	// ITS OWN BROKER,", "	// ITS OWN BROKER,", E, FITS),
  ("files on the broker are restored into a bucket", RE, "o != nil && o.Stream != \"\" && backend != config.ObjectBackendNATS {", "o != nil && o.Stream != \"\" && backend != config.ObjectBackendNATS && false {", E, FITS),
  # A copy in a bucket.
  ("a copy is fetched though the broker has no room", RC, "	if _, err = bucketFor(b, m, roomOnceStarted(ctx, b, coming)); err != nil {\n", "	if _, err = bucketFor(b, m, roomOnceStarted(ctx, b, coming)); err != nil && false {\n", E, FETCHED),
  ("the copy itself takes nothing of the broker's disk", RC, "		coming = stillToCome(m, into)\n", "		coming = 0 * stillToCome(m, into)\n", E, FETCHED),
  ("files that go into the broker are written once", RC, "		if intoBroker(b, m) {\n			needs += m.Objects.Bytes\n		}\n", "", E, DISK),
  ("a copy's files aren't weighed", RC, "	if o := m.Objects; o != nil && o.Dir != \"\" {\n		bytes += o.Bytes\n	}\n", "", E, DISK),
  ("what an earlier try fetched is weighed again", RC, "	return max(bytes-fetchedAlready(dir), 0)\n", "	return max(bytes-0*fetchedAlready(dir), 0)\n", E, DISK),
]
