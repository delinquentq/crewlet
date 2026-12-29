package collect

import (
	"context"
	"errors"
	"fmt"
	"slices"
	"testing"

	"github.com/crewlet/crewlet/internal/objstore"
)

// lacking is the files whose objects in lacks by h's rows and more, and whether every row was read.
func (h *harness) lacking(in objstore.Backend, more ...Source) (files []string, whole bool) {
	h.t.Helper()
	whole, err := append(References{h.source}, more...).Lacking(h.t.Context(), in, func(ref objstore.Reference) error {
		files = append(files, ref.NamedBy)
		return nil
	})
	if err != nil {
		h.t.Fatal(err)
	}
	slices.Sort(files)
	return files, whole
}

// WHAT A STORE LACKS OF ALL THAT THE ROWS NAME IS HANDED ON: what it doesn't hold, what it holds otherwise than the row says, and what it
// doesn't answer for, whichever way it can be asked. What only its listing leaves out it has. An object that several rows name is one.
//
// Mutations: go by the listing alone; leave out what it holds otherwise, or what it doesn't answer for; hand an object on for each row.
func TestWhatAStoreLacksOfWhatTheRowsName(t *testing.T) {
	t.Parallel()
	for how, made := range map[string]func(t *testing.T) (h *harness, in objstore.Backend, hide func(name string)){
		"by its listing": func(t *testing.T) (*harness, objstore.Backend, func(string)) {
			h := newHarness(t)
			return h, h.backend, func(name string) { h.backend.hide(name) }
		},
		"range by range": func(t *testing.T) (*harness, objstore.Backend, func(string)) {
			h, r := newRangedHarness(t)
			return h, r, func(name string) { r.hidden[name] = true }
		},
		"name by name": func(t *testing.T) (*harness, objstore.Backend, func(string)) {
			h := newHarness(t)
			h.askByName()
			return h, h.backend, func(string) {}
		},
	} {
		t.Run(how, func(t *testing.T) {
			t.Parallel()
			h, in, hide := made(t)
			again := &fakeSource{named: map[objstore.Key]objstore.Reference{}}
			h.file("kept.md", "kept")
			hide(h.file("unlisted.md", "there all the same").Key.Name())
			lost, bent, silent := h.file("lost.md", "lost"), h.file("bent.md", "the whole of it"), h.file("silent.md", "no answer")
			again.name(lost, "lost again.md")
			again.name(bent, "bent again.md")
			if err := h.store.Delete(t.Context(), lost.Key); err != nil {
				t.Fatal(err)
			}
			h.backend.Corrupt(bent.Key.Name(), []byte("part"))
			hide(silent.Key.Name())
			h.backend.onStat = func(_ context.Context, name string, _ int) error {
				if name == silent.Key.Name() {
					return errors.New("InternalError: please try again")
				}
				return nil
			}
			files, whole := h.lacking(in, again)
			if want := []string{"ENG/bent.md", "ENG/lost.md", "ENG/silent.md"}; !whole || !slices.Equal(files, want) {
				t.Errorf("the store lacks %q, with every row read: %v; want %q", files, whole, want)
			}
		})
	}
}

// ROWS THAT CAN'T ALL BE READ ARE SAID, with what is lacking of the others. Where nobody can say how new they are nothing is.
//
// Mutations: say nothing of it; go by the rows as this node holds them.
func TestWhatAStoreLacksIsNeverGuessed(t *testing.T) {
	t.Parallel()
	h := newHarness(t)
	if err := h.store.Delete(t.Context(), h.file("lost.md", "lost").Key); err != nil {
		t.Fatal(err)
	}
	h.source.incomplete = true
	if files, whole := h.lacking(h.backend); whole || !slices.Equal(files, []string{"ENG/lost.md"}) {
		t.Errorf("with rows that this node can't read the store lacks %q, with every row read: %v", files, whole)
	}
	h.source.barrierErr = errors.New("the log has no leader")
	_, err := References{h.source}.Lacking(t.Context(), h.backend, func(ref objstore.Reference) error {
		t.Errorf("%s was handed on", ref.NamedBy)
		return nil
	})
	if !errors.Is(err, h.source.barrierErr) {
		t.Errorf("without a word from the log it answers %v", err)
	}
}

// WHOEVER IS HANDED WHAT IS LACKING MAY END IT, and hears of it as they said it. They are handed nothing more.
//
// Mutations: go on; answer that it was cancelled; hand on what was asked for by then.
func TestWhoeverIsHandedWhatIsLackingMayEndIt(t *testing.T) {
	t.Parallel()
	h := newHarness(t)
	for i := range 3 * auditConcurrency {
		if err := h.store.Delete(t.Context(), h.file(fmt.Sprintf("%03d.md", i), "lost").Key); err != nil {
			t.Fatal(err)
		}
	}
	over, handed := errors.New("the store is full"), 0
	whole, err := References{h.source}.Lacking(t.Context(), h.backend, func(objstore.Reference) error {
		handed++
		return over
	})
	if whole || !errors.Is(err, over) || errors.Is(err, context.Canceled) || handed != 1 {
		t.Errorf("it answers %v, %v, and %d were handed on", whole, err, handed)
	}
}
