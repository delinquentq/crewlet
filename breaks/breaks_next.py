"""The record's next store, broken a part at a time."""
CO, ME, EN, BE = "internal/coord/objectbackends.go", "internal/coord/memory/objectbackends.go", "internal/engine/objectbackends.go", "internal/engine/backends.go"
MEP, ENP = "./internal/coord/memory/", "./internal/engine/"
TWINS, POINTED, FOLLOWS = "TestFleetContract/object_backends", "TestTheRecordIsPointedAtAnotherStoreOnlyFromTheOneItNames", "TestANodeThatCantFollowWhereTheFilesAreDoesntStart"
BREAKS = [
  ("the next store isn't among those that are named", CO, "	if b.Next != nil {\n		named = append(named, *b.Next)\n	}\n", "", MEP, TWINS),
  ("a record may name any number of stores", CO, "	case len(named) > MaxObjectBackends:\n", "	case len(named) > 100:\n", MEP, TWINS),
  ("the twin shares a caller's own next store", ME, "	if b.Next != nil {\n		b.Next = &coord.ObjectBackend{Settings: slices.Clone(b.Next.Settings), Extra: b.Next.Extra}\n	}\n", "", MEP, TWINS),
  ("a move leaves the next store on the record", EN, "held.In, held.Also, held.Next, held.Closed = next, nil, nil, false", "held.In, held.Also, held.Closed = next, nil, false", ENP, POINTED),
  ("a node starts while the files are about to go", BE, "	if len(held.Named()) > 1 {\n", "	if len(held.Also) > 0 {\n", ENP, FOLLOWS),
]
