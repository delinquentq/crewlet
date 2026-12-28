"""Files in several stores, the store and its collector: each part broken once."""
K, S, P, C, U = ("internal/" + f + ".go" for f in ("objstore/kept", "objstore/store", "objstore/presign", "objstore/collect/collect", "artifactupload/publish"))
OBJ, COL, ART = "./internal/objstore/", "./internal/objstore/collect/", "./internal/artifactupload/"
READ, PUT, REFUSED, CLIENT, GONE, NAMES, DIRECT, ROOM, LIST = ("TestAnObjectIsReadFromWhereverItIs", "TestAPutAsksWhetherItsObjectIsFound", "TestAPutThatIsNotFoundIsRefused",
    "TestAClientsOwnUploadIsAskedOfWhereItIs", "TestADeletedObjectIsNowhere", "TestObjectsInSeveralAreListedAndDeletedByName", "TestADirectUploadGoesWhereNewObjectsGo",
    "TestAReservationIsWatchedUntilItIsLeft", "TestAListingShowsWhatEveryBackendHolds")
AUDIT, PASS, BYTES = "TestTheAuditFindsAFileWhereverItIs", "TestACollectionGoesByOneBackend", "TestAClientsBytesAreNamedOnlyWhileTheyAreFound"
EACH = "return append([]Backend{k.In}, k.Also...)"
BREAKS = [
  # Reads.
  ("only the one that new objects go into is asked", K, EACH, "return []Backend{k.In}", OBJ, READ),
  ("the one that new objects go into is asked last", K, EACH, "return append(k.Also[:len(k.Also):len(k.Also)], k.In)", OBJ, READ),
  ("one that can't answer ends the search", K, "		if err == nil {\n			return nil\n		}\n		if failed == nil", "		if err == nil {\n			return nil\n		}\n		if !errors.Is(err, ErrNotFound) {\n			return err\n		}\n		if failed == nil", OBJ, READ),
  ("the last one's answer counts", K, "if failed == nil || errors.Is(failed, ErrNotFound) {", "if true {", OBJ, READ),
  ("the first one's answer counts", K, "if failed == nil || errors.Is(failed, ErrNotFound) {", "if failed == nil {", OBJ, READ),
  ("a read asks the one that new objects go into", S, "v, err := s.open(ctx, o, span, s.reads(plain))", "v, err := s.open(ctx, o, span, s.Backend().Get)", OBJ, READ),
  ("a served read asks the one that new objects go into", S, "v, err := s.open(ctx, o, o.Size, s.reads(served))", "v, err := s.open(ctx, o, o.Size, served(s.Backend()))", OBJ, READ),
  ("a ranged read asks the one that new objects go into", S, "s.begin(ctx, cancel, t, o, off, ask, s.reads(plain))", "s.begin(ctx, cancel, t, o, off, ask, s.Backend().Get)", OBJ, READ),
  ("a stat asks the one that new objects go into", S, "	err = s.wherever(func(b Backend) (err error) { info, err = b.Stat(ctx, k.Name()); return err })", "	info, err = s.Backend().Stat(ctx, k.Name())", OBJ, READ),
  # Puts.
  ("nobody is asked whether an object is found", S, "	if err = s.keeping.Landed(ctx, into); err != nil {\n		return Object{}, untaken(ctx, err)\n	}\n", "", OBJ, PUT + "|" + REFUSED),
  ("it is asked before the object is stored", S, "	into := s.keeping.Kept().In\n	err = into.Put(ctx, key.Name(), in, m)\n", "	into := s.keeping.Kept().In\n	if err = s.keeping.Landed(ctx, into); err != nil {\n		return Object{}, untaken(ctx, err)\n	}\n	err = into.Put(ctx, key.Name(), in, m)\n", OBJ, PUT),
  ("it is asked of where new objects go by then", S, "s.keeping.Landed(ctx, into)", "s.keeping.Landed(ctx, s.Backend())", OBJ, PUT),
  ("one that isn't found is counted as stored", S, "	if err = s.keeping.Landed(ctx, into); err != nil {", "	held.Stored()\n	if err = s.keeping.Landed(ctx, into); err != nil {", OBJ, REFUSED),
  ("one that isn't found is no failure of the store's", S, "		return Object{}, untaken(ctx, err)\n	}\n	held.Stored()", "		return Object{}, err\n	}\n	held.Stored()", OBJ, REFUSED),
  # A client's own.
  ("a client's is asked of where new objects go", K, "	if !alone {\n		err := s.wherever(", "	if _ = alone; false {\n		err := s.wherever(", OBJ, CLIENT),
  ("a client's that nobody has is found", K, "		if err != nil {\n			return fmt.Errorf(\"objstore: find %s where a client put it: %w\", o.Key, err)\n		}\n", "		_ = fmt.Sprint(err)\n", OBJ, CLIENT),
  ("a client's of which nobody can say is found", K, "	if err := s.keeping.Landed(ctx, at); err != nil {\n		return untaken(ctx, err)\n	}\n	return nil", "	_ = s.keeping.Landed(ctx, at)\n	return nil", OBJ, CLIENT),
  ("a client's of which nobody can say is no failure of the store's", K, "	if err := s.keeping.Landed(ctx, at); err != nil {\n		return untaken(ctx, err)", "	if err := s.keeping.Landed(ctx, at); err != nil {\n		return err", OBJ, CLIENT),
  ("a client's bytes are named without asking", U, "		if err = s.objects.Landed(ctx, f.object()); err != nil {\n			return nil, fmt.Errorf(\"artifactupload: %q: %w\", f.Path, err)\n		}\n", "", ART, BYTES),
  # Deletions, listings, and what one backend alone can do.
  ("it is deleted from the one that new objects go into", S, "	for _, b := range s.keeping.Kept().each() {\n		failed = append(failed, b.Delete(ctx, k.Name()))", "	for _, b := range s.keeping.Kept().each()[:1] {\n		failed = append(failed, b.Delete(ctx, k.Name()))", OBJ, GONE),
  ("a deletion stops at the first that fails", S, "		failed = append(failed, b.Delete(ctx, k.Name()))\n", "		failed = append(failed, b.Delete(ctx, k.Name()))\n		if failed[len(failed)-1] != nil {\n			break\n		}\n", OBJ, GONE),
  ("a deletion that failed is over", S, "if err := errors.Join(failed...); err != nil {", "if err := errors.Join(failed...); err != nil && false {", OBJ, GONE),
  ("several list a range", S, "		return fmt.Errorf(\"%w: the objects are being moved, and are in several backends until then\", ErrUnordered)\n", "		_ = 0\n", OBJ, NAMES),
  ("several say that they list a range", S, "	_, ok := b.(Ranged)\n	return alone && ok", "	_, ok := b.(Ranged)\n	return alone && ok || ok", OBJ, NAMES),
  ("several take a batch", S, "		return 0, fmt.Errorf(\"%w: the objects are being moved, and are in several backends until then\", ErrNoBatch)\n", "		_ = 0\n", OBJ, NAMES),
  ("several say that they take a batch", S, "	_, ok := b.(BatchDeleter)\n	return alone && ok", "	_, ok := b.(BatchDeleter)\n	return alone && ok || ok", OBJ, NAMES),
  ("one alone lists no range", S, "	_, ok := b.(Ranged)\n	return alone && ok", "	_, ok := b.(Ranged)\n	return !alone && ok", OBJ, NAMES),
  ("the first that signs offers direct uploads", P, "	p, ok := s.Backend().(Presigner)\n	if !ok {\n		return false, noPresign", "	var p Presigner\n	ok := false\n	for _, b := range s.keeping.Kept().each() {\n		if p, ok = b.(Presigner); ok {\n			break\n		}\n	}\n	if !ok {\n		return false, noPresign", OBJ, DIRECT),
  ("the first that signs signs", P, "	p, ok := s.Backend().(Presigner)\n	if !ok {\n		return Presigned{}, fmt.Errorf(\"%w: %s\", ErrDirectUnavailable, noPresign)", "	var p Presigner\n	ok := false\n	for _, b := range s.keeping.Kept().each() {\n		if p, ok = b.(Presigner); ok {\n			break\n		}\n	}\n	if !ok {\n		return Presigned{}, fmt.Errorf(\"%w: %s\", ErrDirectUnavailable, noPresign)", OBJ, DIRECT),
  ("only the reservation of the one that new objects go into is watched", P, "		if !ok {\n			continue\n		}\n		u, err := r.Usage(ctx)", "		if !ok {\n			break\n		}\n		u, err := r.Usage(ctx)", OBJ, ROOM),
  ("a listing stops at an undated one", K, "			undated = err\n", "			return err\n", OBJ, LIST),
  ("a listing says nothing of an undated one", K, "	return undated\n", "	_ = undated\n	return nil\n", OBJ, LIST),
  ("a listing passes over one that fails", K, "		case err != nil:\n			return err\n", "		case err != nil:\n", OBJ, LIST),
  # The collector.
  ("the audit lists the one that new objects go into", C, "	err := a.store.List(ctx, func(info objstore.Info) error {", "	err := a.store.Backend().List(ctx, func(info objstore.Info) error {", COL, AUDIT),
  ("what is listed last counts", C, "		if _, again := held[k]; again {\n			return nil // what the backend that is read first holds is what a read gets\n		}\n", "", COL, AUDIT),
  ("the pass lists whichever new objects go into by then", C, "	err := in.List(dctx, func(info objstore.Info) error {", "	err := c.opts.Store.Backend().List(dctx, func(info objstore.Info) error {", COL, PASS),
  ("the sweep asks whichever new objects go into by then", C, "	err := in.Pending(ctx, func(p objstore.Pending) error {", "	err := c.opts.Store.Backend().Pending(ctx, func(p objstore.Pending) error {", COL, PASS),
]
