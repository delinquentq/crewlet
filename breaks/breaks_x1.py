"""One store that hangs holds up no other: each part of it broken once, and what the parts it stands on were broken by before."""
import os, importlib.util
H = os.path.dirname(os.path.abspath(__file__))
KE, PR, ST, WH, MO, PB = ("internal/objstore/" + f + ".go" for f in ("kept", "presign", "store", "whereabouts/whereabouts", "move/mover", "s3obj/probe"))
OBJ, WHP, MV, S3 = "./internal/objstore/", "./internal/objstore/whereabouts/", "./internal/objstore/move/", "./internal/objstore/s3obj/"
NOWHERE, EARLIER, NEWEST, UNOPENED, LATER, ANEW, LAST, ADDRESS, AHEAD, STARTS, HOLDS, SILENT, SERVES, TRIED = (
  "TestWhatIsNowhereIsAskedOfTheNextRecord", "TestANodeNeverGoesBackToAnEarlierRecord", "TestANodeGoesByTheNewestRecord", "TestAStoreThatDoesNotOpenHoldsUpNothingElse",
  "TestAStoreOfALaterBuildIsOneThatDoesNotOpen", "TestAStoreIsReachedAsBeforeUntilItOpensAnew", "TestTheLastPutIntoAStoreThatIsLeftIsTold", "TestAnAddressIntoAStoreThatIsLeftIsTold",
  "TestTheNextStoreIsOpenedAhead", "TestANodeStartsWhereItCanPut", "TestASilentStoreHoldsUpNothing", "TestANodeStartsWithoutASilentStore",
  "TestANodeServesWhatItHadUntilItReachesWhereThatWent", "TestANewRecordHasAStoreTriedAtOnce")
READ, MOVED, OWN, DIRECT, SHUT, OTHER, SLOW, LATE = ("TestAnObjectIsReadFromWhereverItIs", "TestWhatIsNowhereIsAskedForWhereItWasMoved", "TestAClientsOwnUploadIsAskedOfWhereItIs",
  "TestADirectUploadGoesWhereNewObjectsGo", "TestADirectUploadWaitsForABackendOutOfReach", "TestASilentBackendHoldsUpNoOther", "TestWhatASlowBackendHasIsFound", "TestABodyThatComesTooLateIsClosed")
WORLD, LOOKS, NOPASS = "TestNothingIsLostOnTheWay", "TestAPassGoesOnBetweenTwoLooks", "TestNoPassBeginsWithAStoreOutOfReach"
s = importlib.util.spec_from_file_location("c1b", os.path.join(H, "breaks_c1b.py")); c1b = importlib.util.module_from_spec(s); s.loader.exec_module(c1b)
GONE = {  # Their text or their test is another one now.
  "what is nowhere is answered at once", "no answer means that it is nowhere", "whoever finds nothing asks again before the node goes on", "whoever finds nothing waits for good",
  "a watch's older answer counts", "a record is watched once", "a store that doesn't open is left out", "a store that didn't open is never tried again",
  "a store that didn't open at the start waits for another record", "a store is tried at one pace for good", "the one that worked is let go", "a store is opened at every record",
  "files are looked for in the next store", "the next store isn't opened ahead", "a node starts without the store that files go into", "a node starts only with all of them",
  "a client's upload is taken to be in the only store", "in a world, a client's upload is taken to be in the only store", "a look waits for the pass"}
MINE = ("kept.go", "presign.go", "store.go", "whereabouts.go", "mover.go", "protocol_test.go")
OLD = [b for b in c1b.BREAKS if b[1].split("/")[-1] in MINE and b[0] not in GONE]
ONLY = ("	found, err := s.looks(ctx, o.Key.Name())\n	if err != nil {\n		return fmt.Errorf(\"objstore: find",
        "	at, alone := s.alone()\n	found, err := sight{at: at}, error(nil)\n	if !alone {\n		found, err = s.looks(ctx, o.Key.Name())\n	}\n	if err != nil {\n		return fmt.Errorf(\"objstore: find")
LEFTOUT = ("	for _, s := range asked[1:] {\n", "	for _, s := range asked[1:] {\n		if s.shut() {\n			continue\n		}\n")
BREAKS = OLD + [
  # One backend beside the other.
  ("the next one is asked once the first gave up", KE, "const askNext = 2 * time.Second\n", "const askNext = time.Hour\n", OBJ, OTHER),
  ("both are asked at once", KE, "const askNext = 2 * time.Second\n", "const askNext = 0 * time.Second\n", OBJ, SLOW),
  ("the silent one is left asked", KE, "					if at != a.at {\n", "					if at != a.at && false {\n", OBJ, OTHER),
  ("the read ends with the question", KE, "					if at != a.at {\n", "					if at != len(places) {\n", OBJ, OTHER),
  ("a body that comes too late is left open", KE, "					drop(is)\n", "					_ = is\n", OBJ, LATE),
  ("the first answer counts whatever it says", KE, "			if a.err == nil {\n", "			if errors.Is(a.err, ErrNotFound) {\n				return a.is, a.err\n			}\n			if a.err == nil {\n", OBJ, SLOW + "|" + READ),
  ("one that can't answer counts for none", KE, "return !errors.Is(err, ErrNotFound) }\n	var none", "return err == nil }\n	var none", OBJ, READ),
  ("two seconds go by after an answer too", KE, "			if heard++; len(stops) < len(places) {\n				askOne()\n			}\n", "			heard++\n", OBJ, SLOW),
  ("what is nowhere isn't asked for where it was moved", KE, "		case !again:\n", "		case !again || again:\n", OBJ, MOVED),
  ("what nobody can say counts for nowhere", KE, "			return is, fmt.Errorf(\"whether it was moved elsewhere: %w\", unknown)\n", "			return is, err\n", OBJ, MOVED),
  ("a client's upload is taken to be in the only store", KE, *ONLY, OBJ, OWN),
  ("a backend out of reach is taken for one that offers none", PR, "		return Presigned{}, untaken(ctx, into.Shut)\n", "		return Presigned{}, fmt.Errorf(\"%w: %s\", ErrDirectUnavailable, noPresign)\n", OBJ, SHUT),
  ("a backend out of reach signs", PR, "	if into.Shut != nil {\n", "	if into.Shut != nil && false {\n", OBJ, SHUT),
  ("health says why", PR, "		return false, shutSaid\n", "		return false, shutSaid + in.Shut.Error()\n", OBJ, SHUT),
  ("health offers what nobody reaches", PR, "	if in.Shut != nil {\n", "	if in.Shut != nil && false {\n", OBJ, SHUT),
  # What a node goes by.
  ("what is nowhere is answered at once", WH, "	case stands:\n		return false, nil\n	}\n", "	case !stands || stands:\n		return false, nil\n	}\n", WHP, NOWHERE),
  ("no answer means that it is nowhere", WH, "		return false, fmt.Errorf(\"ask whether the company's files are still where this node looks for them: %w\", err)\n", "		return false, nil\n", WHP, NOWHERE),
  ("whoever finds nothing asks again before the node goes on", WH, "	w.hear(ctx, record)\n	return record, nil\n", "	return record, nil\n", WHP, NOWHERE + "|" + HOLDS),
  ("a watch's older answer counts", WH, "	if record.Version <= w.at.record.Version {\n", "	if record.Version == w.at.record.Version {\n", WHP, EARLIER),
  ("a record is watched once", WH, "\"this node goes by what it last heard, and watches again\")\n", "\"this node goes by what it last heard, and watches again\")\n			return\n", WHP, NEWEST),
  ("a watch is begun again at one pace", WH, "		updates, err := w.cfg.Records.WatchObjectBackends(ctx)\n", "		tries = 1\n		updates, err := w.cfg.Records.WatchObjectBackends(ctx)\n", WHP, NEWEST),
  ("a store that doesn't open is left out", WH, *LEFTOUT, WHP, UNOPENED + "|" + LATER + "|" + HOLDS + "|" + SERVES),
  ("a store that didn't open is never tried again", WH, "		if tries == 1 {\n			detail :=", "		if tries == 2 {\n			return\n		}\n		if tries == 1 {\n			detail :=", WHP, UNOPENED),
  ("a store that didn't open at the start waits for another record", WH, "		if key := string(s.said.Settings); s.why != nil && !w.opening[key] {\n", "		if key := string(s.said.Settings); s.why != nil && w.at.record.Version > 1 && !w.opening[key] {\n", WHP, AHEAD + "|" + SILENT),
  ("a store is tried at one pace for good", WH, "because the store opens by now.\n		case <-time.After(backoff.Doubling(tries, againFirst, againMost)):\n", "because the store opens by now.\n		case <-time.After(againFirst):\n", WHP, UNOPENED),
  ("a new record has nobody try", WH, "	close(was.over)\n", "	_ = was\n", WHP, TRIED),
  ("a node goes by a record once its stores are open", WH, ("	next, had := view{record: record, over:", "	v.kept = objstore.Kept{In: asked[0].Place"),
    ("	next, had := view{record: record, kept: v.kept, over:", "	if v.kept.Version > 0 && slices.ContainsFunc(asked, store.shut) {\n		return v\n	}\n	v.kept = objstore.Kept{In: asked[0].Place"), WHP, HOLDS + "|" + UNOPENED),
  ("one store is opened after the other", WH, "			working.Go(func() { w.opens(ctx, entry) })\n", "			w.opens(ctx, entry)\n", WHP, HOLDS),
  ("two open one store", WH, "s.why != nil && !w.opening[key] {", "s.why != nil {", WHP, HOLDS),
  ("one that was named no more is never opened again", WH, "	delete(w.opening, string(entry.Settings))\n", "", WHP, HOLDS),
  ("one that is named no more is tried on", WH, "	if slices.ContainsFunc(w.at.stores, func(s store) bool { return s.why != nil && same(s.said, entry) }) {\n",
    "	if !slices.ContainsFunc(w.at.stores, func(s store) bool { return s.why == nil && same(s.said, entry) }) {\n", WHP, HOLDS),
  ("the one that worked is let go as the record says another way", WH, "	default:\n		is.said, is.why = entry, errNotYet\n", "	default:\n		return beyond(name, entry, errNotYet)\n", WHP, ANEW),
  ("the one that worked is let go as the new way doesn't open", WH, "	case was.shut():\n		is = beyond(", "	case was.shut() || !was.shut():\n		is = beyond(", WHP, ANEW),
  ("a store is opened at every record", WH, "	if i < 0 {\n		return beyond(name, entry, errNotYet)\n", "	if i < 0 || i >= 0 {\n		return beyond(name, entry, errNotYet)\n", WHP, ANEW + "|" + SERVES),
  ("a store that is reached as it is to be is opened anew", WH, "	case same(is.as, entry):\n", "	case same(is.as, entry) && false:\n", WHP, ANEW),
  ("what a node had open is let go with the record", WH, "		return s.shut() || slices.ContainsFunc(next.stores,", "		return !s.shut() || slices.ContainsFunc(next.stores,", WHP, SERVES),
  ("what a node had open is let go with the next record", WH, "slices.Concat(v.stores, v.left)\n	for", "slices.Clone(v.stores)\n	for", WHP, SERVES),
  ("what a node had open is asked for good", WH, "	if slices.ContainsFunc(asked, store.shut) {\n		asked =", "	if slices.ContainsFunc(asked, store.shut) || len(v.left) > 0 {\n		asked =", WHP, SERVES),
  ("what a node had open is kept for another time", WH, "		v.left = nil\n", "", WHP, SERVES),
  ("a node puts where the files were", WH, "	v.kept = objstore.Kept{In: asked[0].Place", "	open := max(0, slices.IndexFunc(asked, func(s store) bool { return !s.shut() }))\n	v.kept = objstore.Kept{In: asked[open].Place", WHP, SERVES),
  ("files are looked for in the next store", WH, "	asked := v.stores[:1+len(v.record.Also)]\n", "	asked := v.stores[:]\n", WHP, AHEAD),
  ("the next store isn't opened ahead", WH, "	for _, entry := range record.Named() {\n		next.stores", "	for _, entry := range record.Named()[:1+len(record.Also)] {\n		next.stores", WHP, AHEAD),
  ("nobody hears that a store opened", WH, "		w.changed()\n		if err == nil {\n", "		if err == nil {\n", WHP, LAST + "|" + ADDRESS),
  ("nobody hears of another record", WH, "	at.say(ctx)\n	w.changed()\n", "	at.say(ctx)\n", WHP, LAST + "|" + ADDRESS),
  # A node that starts.
  ("a node starts without the store that files go into", WH, "	opening.Wait()\n	if err != nil {\n", "	opening.Wait()\n	if err != nil && false {\n", WHP, STARTS),
  ("a node starts only with all of them", WH, "	opening.Wait()\n	if err != nil {\n", "	opening.Wait()\n	if err != nil || len(w.State().Unopened) > 1 {\n", WHP, STARTS),
  ("a start waits for a silent store until it gives up", WH, "context.WithTimeout(ctx, startWait)", "context.WithTimeout(ctx, time.Hour)", WHP, SILENT),
  ("a start waits for no store", WH, "context.WithTimeout(ctx, startWait)", "context.WithTimeout(ctx, time.Millisecond)", WHP, SILENT),
  ("a start waits for the next store", WH, "	for _, entry := range record.Also {\n		opening.Go(", "	for _, entry := range record.Named()[1:] {\n		opening.Go(", WHP, SILENT),
  ("a start gives the one that files go into no more than the others", WH, "	in, err := w.open(ctx, record.In)\n", "	in, err := w.open(soon, record.In)\n", WHP, SILENT),
  # The mover.
  ("a look waits for the pass", MO, "		at.Waits = cmp.Or(at.Waits, m.begin(ctx, record.Version))\n	}\n", "		at.Waits = cmp.Or(at.Waits, m.begin(ctx, record.Version))\n		m.under.Wait()\n	}\n", MV, LOOKS),
  ("a pass begins without a store", MO, "		if p.Shut != nil {\n", "		if p.Shut != nil && false {\n", MV, NOPASS),
  ("a pass looks at the one that files go into alone", MO, "range append([]objstore.Place{kept.In}, kept.Also...) {", "range []objstore.Place{kept.In} {", MV, NOPASS),
  ("a pass looks at the ones that are left alone", MO, "range append([]objstore.Place{kept.In}, kept.Also...) {", "range kept.Also {", MV, NOPASS),
  ("nobody hears what a pass waits for", MO, "		at.Waits = cmp.Or(at.Waits, m.begin(ctx, record.Version))\n", "		_ = cmp.Or(at.Waits, m.begin(ctx, record.Version))\n", MV, NOPASS),
  # In a world.
  ("in a world, a client's upload is taken to be in the only store", KE, *ONLY, MV, WORLD),
  ("in a world, a store that doesn't open is left out", WH, *LEFTOUT, MV, WORLD),
  ("in a world, one that can't answer counts for none", KE, "return !errors.Is(err, ErrNotFound) }\n	var none", "return err == nil }\n	var none", MV, WORLD),
  # The probe.
  ("the probe's error quotes the address", PB, "			err = asked.Err\n", "			_ = asked\n", S3, "TestAProbeThatBreaksOffSaysNoSignedAddress"),
]
assert len({b[0] for b in BREAKS}) == len(BREAKS), [b[0] for b in BREAKS if sum(b[0] == c[0] for c in BREAKS) > 1]
