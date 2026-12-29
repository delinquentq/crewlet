"""What main has by then, broken once more on c2b's text: the follower as X left it, and the engine as c2a did."""
import os
H = os.path.dirname(os.path.abspath(__file__))
def load(name):
    ns = {"__file__": os.path.join(H, name)}
    exec(open(os.path.join(H, name)).read(), ns)
    return ns["BREAKS"]
WH, OB = "internal/objstore/whereabouts/whereabouts.go", "internal/engine/objectbackends.go"
# What stands elsewhere, or otherwise, in c2b. None is one that breaks_rn has itself.
ANEW = {
  "a node says nothing of a store that doesn't open": (WH, "			is.Unopened = append(is.Unopened, Unopened{At: i, Name: s.Name, Why: s.why})\n", "			_ = i\n"),
  "a store that didn't open at the start waits for another record": (WH, "		if s.why != nil && !slices.ContainsFunc(w.opening, s.said.Same) {\n",
    "		if s.why != nil && w.at.record.Version > 1 && !slices.ContainsFunc(w.opening, s.said.Same) {\n"),
  "two open one store": (WH, "		if s.why != nil && !slices.ContainsFunc(w.opening, s.said.Same) {\n", "		if s.why != nil {\n"),
  "one that was named no more is never opened again": (WH, "	w.opening = slices.DeleteFunc(w.opening, entry.Same)\n", ""),
  "one that is named no more is tried on": (WH, "	if slices.ContainsFunc(w.at.stores, func(s store) bool { return s.why != nil && s.said.Same(entry) }) {\n",
    "	if !slices.ContainsFunc(w.at.stores, func(s store) bool { return s.why == nil && s.said.Same(entry) }) {\n"),
  "a store that is reached as it is to be is opened anew": (WH, "	case is.as.Same(entry):\n", "	case is.as.Same(entry) && false:\n"),
  "nobody hears of another record": None,
  "a node reads the record as it starts alone": ("internal/engine/objects.go", "		e.backends.Objects.Run(ctx, e.statusRowsMoved)\n", "		<-ctx.Done()\n"),
  "a node opens what its own file names": None,
  "a refusal without the type": (OB, "		return config.StoreObjects{}, &ObjectStoreMismatchError{Configured: configured, Fleet: fleet}\n",
    "		return config.StoreObjects{}, errors.New((&ObjectStoreMismatchError{Configured: configured, Fleet: fleet}).Error())\n"),
}
BREAKS = []
for b in [b for b in load("breaks_x1.py") if "whereabouts" in b[4]] + load("breaks_mv.py"):
    if b[0] not in ANEW: BREAKS.append(b)
    elif ANEW[b[0]]: BREAKS.append((b[0], *ANEW[b[0]], *b[4:]))
