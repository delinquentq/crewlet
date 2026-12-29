package engine

import (
	"cmp"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"strings"
	"time"

	"github.com/crewlet/crewlet/internal/config"
	"github.com/crewlet/crewlet/internal/coord"
	"github.com/crewlet/crewlet/internal/objstore"
	"github.com/crewlet/crewlet/internal/objstore/collect"
	"github.com/crewlet/crewlet/internal/objstore/move"
	"github.com/crewlet/crewlet/internal/objstore/natsobj"
	objwhereabouts "github.com/crewlet/crewlet/internal/objstore/whereabouts"
	"github.com/crewlet/crewlet/internal/queue/jetstream"
	"github.com/crewlet/crewlet/internal/schedule"
	"github.com/crewlet/crewlet/internal/words"
)

// THE COMPANY'S FILES GO WHERE THE WHOLE FLEET IS TOLD TO KEEP THEM ([config.FleetSettings.Files]), moved by one node at a time while the
// company works. internal/objstore/move holds the steps, each of them one write of the fleet's record of where they are. Here is what a
// step goes by: which store somebody wants, which nodes run and what each says of itself ([Engine.filesStatus]), and which files there are.
//
// NOTHING THAT A STEP NEEDS IS KEPT ONLY HERE, so a holder that dies in the middle is followed by one that goes on from the record.
// Whoever asks how far the files are reads what the holder last wrote of it ([coord.FilesMove]).

// filesMoveDutyName is the fleet singleton that moves them, on the `worker:{duty}` lease ([Engine.workerDuty]): a node with the company's
// data, which knows what files there are. Two at once do no harm ([move.Mover]).
const filesMoveDutyName = "files-move"

const (
	// filesMoveLook is how often each such node looks while nothing is on its way. A change of the settings ends the wait.
	filesMoveLook = 30 * time.Second

	// filesMoveStep is how often the holder looks while the files come nearer, and filesMoveQuiet how long they may not have before it looks
	// as often as ever: most steps wait for what each node says of itself, which it writes as soon as that changes.
	filesMoveStep  = time.Second
	filesMoveQuiet = time.Minute

	// filesMovePass is how often it looks while files are being copied, and so how old a count of them is that somebody reads. The end of
	// that ends the wait.
	filesMovePass = 10 * time.Second

	// filesMoveAsk bounds each question that a look asks, and each of its writes. The look itself has no end, since the copying lives on
	// its context.
	filesMoveAsk = 10 * time.Second

	// filesMoveDutyTTL is three looks, the ratio every singleton here uses.
	filesMoveDutyTTL = 3 * filesMoveLook
)

// filesMoveRecords is the fleet's store, as this duty needs it.
type filesMoveRecords interface {
	coord.FleetSettingsRecords
	coord.ObjectStores
}

// filesMoveDuty is this node's part in it: the duty while it holds it.
type filesMoveDuty struct {
	claim   schedule.DutyFunc // nil on a node with no fleet, which always holds it
	held    bool              // by the last answer
	claimed time.Time         // when it last asked, by this machine's clock

	// declines is whether this node leaves the duty to another now, giving it back where it holds it: its copy of the rows
	// that say which files there are is out of service.
	declines func(context.Context) bool

	records filesMoveRecords
	mover   *move.Mover
	node    string
	now     func() time.Time // the fleet's time

	raises *fleetSettingsRaises
	loop   *wakeful
}

// filesMoveOver is this node's part in it, over refs, all that names the company's files, of which copies are those that go by
// this node's copy of a log.
func (e *Engine) filesMoveOver(refs collect.References, copies []string) (*filesMoveDuty, error) {
	f := &filesMoveDuty{claim: e.workerDuty(filesMoveDutyName, filesMoveDutyTTL), records: e.backends.Fleet, node: e.id,
		now: func() time.Time { return coord.CutAt(e.FleetTime()) }, raises: &e.fleetSettingsRaised, loop: newWakeful()}
	var declined dutyDecline
	giveBack := e.workerGiveBack(filesMoveDutyName)
	f.declines = func(ctx context.Context) bool {
		if !declined.check(ctx, filesMoveDecline, e.copyOutOfService, copies) {
			return false
		}
		declined.giveBack(ctx, filesMoveDecline, giveBack)
		return true
	}
	var err error
	if f.mover, err = move.NewMover(move.Config{Records: askedStores{e.backends.Fleet}, Rows: filesRows{refs, e.unseen},
		Name: objectStoreNamed, Kept: e.backends.Objects.Kept, Nodes: e.filesNodes, Hinders: e.filesHindered, Now: f.now,
		Changed: f.loop.wake}); err != nil {
		return nil, fmt.Errorf("engine: %w", err)
	}
	return f, nil
}

// start has it look from now on, until [filesMoveDuty.stop]: beside the collector ([Engine.stopObjectCollector]), since a pass
// pins the estate as that one's do.
func (f *filesMoveDuty) start(ctx context.Context) {
	said := ""
	startWakeful(ctx, f.loop, "files_move", f.records.WatchFleetSettings, func(u coord.FleetSettingsUpdate) bool { return u.Current },
		func(ctx context.Context) time.Duration {
			next, err := f.look(ctx)
			if ctx.Err() == nil {
				said = sayFailing(ctx, said, err, "files_move_not_looked_at", "files_move_looked_at_again",
					"the company's files stay as they are until a node can look")
			}
			return next
		}, nil)
}

// stop ends it, and what it copies. Nil-safe.
func (f *filesMoveDuty) stop() {
	if f != nil {
		f.loop.stop()
		f.mover.End()
	}
}

// look takes one look, and answers when the next is due.
func (f *filesMoveDuty) look(ctx context.Context) (time.Duration, error) {
	held, err := f.holds(ctx)
	switch {
	case err != nil:
		return filesMoveLook, err // WHOSE IT IS ISN'T KNOWN, so what is being copied goes on.
	case !held:
		f.mover.End()
		f.raises.files(nil)
		return filesMoveLook, nil
	}
	set, _, err := askBriefly(ctx, f.records.FleetSettings)
	if err != nil {
		return filesMoveLook, fmt.Errorf("read where the company's files are to be: %w", err)
	}
	wish, err := filesWished(set)
	if err != nil {
		return filesMoveLook, err
	}
	was, _, err := askBriefly(ctx, f.records.FilesMove)
	if err != nil {
		return filesMoveLook, fmt.Errorf("read how far the company's files have come: %w", err)
	}
	at, err := f.mover.Look(ctx, wish)
	if err != nil {
		return filesMoveLook, err
	}
	is := f.stands(set.Version, was, at)
	f.say(ctx, was, is, at)
	if err = f.keep(ctx, was, is); err != nil {
		return filesMoveLook, err
	}
	f.raises.files(&filesRaised{is: is, wish: *cmp.Or(wish, &at.Record.In)})
	return f.next(is, at), nil
}

// holds reports whether the duty is this node's, by a claim of now or of the last [filesMoveLook].
func (f *filesMoveDuty) holds(ctx context.Context) (bool, error) {
	ctx, cancel := context.WithTimeout(ctx, filesMoveAsk)
	defer cancel()
	switch {
	case f.declines != nil && f.declines(ctx):
		f.held = false
		return false, nil
	case f.claim == nil || f.held && time.Since(f.claimed) < filesMoveLook:
		return true, nil
	}
	f.claimed = time.Now()
	held, err := f.claim(ctx)
	f.held = held && err == nil
	return held, err
}

// filesWished is the store that set tells the whole fleet to keep the company's files in, as the record of where they are has
// it, nil where nobody says: they come together where new ones go.
func filesWished(set coord.FleetSettings) (*coord.ObjectBackend, error) {
	given, err := config.ReadFleetSettings(set.Settings)
	if err != nil {
		return nil, err
	}
	o, told, err := given.Files()
	if err != nil || !told {
		return nil, err
	}
	settings, err := o.Told()
	if err != nil {
		return nil, err
	}
	return &coord.ObjectBackend{Settings: settings, Told: true}, nil
}

// stands is how far the files are by at, of a fleet whose settings are at version of, was being what the record says of it.
func (f *filesMoveDuty) stands(of uint64, was coord.FilesMove, at move.Progress) coord.FilesMove {
	is := coord.FilesMove{Of: of, Record: at.Record.Version, Done: at.Step == move.Step{}, GoesBy: at.GoesBy,
		Waits: coord.FitText(at.Waits, coord.MaxFilesMoveWaitsBytes), Pass: was.Pass, Node: f.node, At: f.now(), Extra: was.Extra,
		Version: was.Version}
	if at.Report != nil {
		is.Pass = &coord.FilesPass{Record: at.Record.Version, Held: filesAmount(at.Report.Held), Copied: filesAmount(at.Report.Copied),
			Damaged: filesFound(at.Report.Damaged), Failed: filesFound(at.Report.Failed), Lost: filesFound(at.Report.Lost), Ended: at.Ended}
	}
	if is.Done {
		return is
	}
	is.Since = was.Since
	if was.Since.IsZero() || was.Of != is.Of || was.Record != is.Record || nearer(was.Pass, is.Pass, is.Waits) {
		is.Since = is.At
	}
	return is
}

func filesAmount(a objstore.Amount) coord.FilesAmount {
	return coord.FilesAmount{Files: a.Objects, Bytes: a.Bytes}
}

// filesFound is o with the first of them by the files that people know them by, where one is known.
func filesFound(o move.Objects) coord.FilesFound {
	out := coord.FilesFound{Count: o.Count}
	for _, one := range o.First[:min(len(o.First), coord.MaxFilesNamed)] {
		out.First = append(out.First, coord.FitText(cmp.Or(one.NamedBy, one.Name), coord.MaxFilesNamedBytes))
	}
	return out
}

// nearer reports whether is has brought the files any nearer than was, the last word of a pass, which may be the same one.
//
// WHAT IT ONLY FOUND THERE COUNTS WHILE NOTHING IS WAITED FOR: one that is run again for a file that no store gives back finds all the
// others there each time, and nobody would ever be called for that one.
func nearer(was, is *coord.FilesPass, waits string) bool {
	if is == nil {
		return false
	}
	before := coord.FilesPass{}
	// ONE THAT FOUND LESS IS ANOTHER: a pass begins anew with each holder of the duty.
	if was != nil && was.Record == is.Record && (was.Ended.IsZero() || was.Ended.Equal(is.Ended)) &&
		is.Held.Files >= was.Held.Files && is.Copied.Files >= was.Copied.Files {
		before = *was
	}
	return is.Copied.Files > before.Copied.Files || waits == "" && is.Held.Files > before.Held.Files
}

// say logs what changed between two looks: each step, what the files wait for, what had been lost before, and that they are all there.
func (f *filesMoveDuty) say(ctx context.Context, was, is coord.FilesMove, at move.Progress) {
	if to := at.Write; to != nil {
		log.InfoContext(ctx, "files_move_step", "in", storesNamed(to.In), "also", storesNamed(to.Also...), "closed", to.Closed,
			"next", storesNamed(nextStore(*to)...))
	}
	if is.Waits != "" && is.Waits != was.Waits {
		log.InfoContext(ctx, "files_move_waits", "waits", is.Waits) // A node that can't open a store warns of it itself.
	}
	if p := is.Pass; p != nil && p.Lost.Count > 0 && (was.Pass == nil || was.Pass.Record != p.Record || was.Pass.Lost.Count != p.Lost.Count) {
		log.WarnContext(ctx, "files_lost", "files", p.Lost.Count, "first", strings.Join(p.Lost.First, ", "),
			"detail", "the company's records name them and no object store had them any more before they were moved: restore them from a backup")
	}
	if is.Done && !was.Done && was.Version > 0 {
		log.InfoContext(ctx, "files_move_done", "in", storesNamed(at.Record.In))
	}
}

func nextStore(b coord.ObjectBackends) []coord.ObjectBackend {
	if b.Next == nil {
		return nil
	}
	return []coord.ObjectBackend{*b.Next}
}

// storesNamed is which stores those are, for a log line.
func storesNamed(stores ...coord.ObjectBackend) string {
	var out []string
	for _, store := range stores {
		name, err := objectStoreNamed(store)
		if err != nil {
			name = "one that this build can't read"
		}
		out = append(out, name)
	}
	return strings.Join(out, ", ")
}

// keep has the record say is, where that says anything else than was.
func (f *filesMoveDuty) keep(ctx context.Context, was, is coord.FilesMove) error {
	same, err := samefar(was, is)
	if same || err != nil {
		return err
	}
	_, _, err = askBriefly(ctx, func(ctx context.Context) (coord.FilesMove, bool, error) { return f.records.SetFilesMove(ctx, is) })
	if err != nil {
		return fmt.Errorf("keep how far the company's files have come: %w", err)
	}
	return nil // ONE THAT ANOTHER NODE WROTE MEANWHILE is no failure: the next look goes by it.
}

// samefar reports whether two words of how far the files are differ in nothing but who wrote them, and when.
func samefar(a, b coord.FilesMove) (bool, error) {
	a.Node, a.At, b.Node, b.At = "", time.Time{}, "", time.Time{}
	was, err := json.Marshal(a)
	if err != nil {
		return false, err
	}
	is, err := json.Marshal(b)
	return string(was) == string(is), err
}

// next is when the next look is due.
func (f *filesMoveDuty) next(is coord.FilesMove, at move.Progress) time.Duration {
	switch {
	case is.Done:
		return filesMoveLook
	case at.Report != nil && at.Ended.IsZero():
		return filesMovePass
	case is.At.Sub(is.Since) < filesMoveQuiet:
		return filesMoveStep
	}
	return filesMoveLook
}

// askBriefly is what ask answers within [filesMoveAsk].
func askBriefly[T any](ctx context.Context, ask func(context.Context) (T, bool, error)) (T, bool, error) {
	ctx, cancel := context.WithTimeout(ctx, filesMoveAsk)
	defer cancel()
	return ask(ctx)
}

// askedStores is the fleet's record of where the files are, each question and write of it bounded ([askBriefly]).
type askedStores struct{ coord.ObjectStores }

func (s askedStores) ObjectBackends(ctx context.Context) (coord.ObjectBackends, bool, error) {
	return askBriefly(ctx, s.ObjectStores.ObjectBackends)
}

func (s askedStores) SetObjectBackends(ctx context.Context, b coord.ObjectBackends) (coord.ObjectBackends, bool, error) {
	return askBriefly(ctx, func(ctx context.Context) (coord.ObjectBackends, bool, error) {
		return s.ObjectStores.SetObjectBackends(ctx, b)
	})
}

// filesRows is what names the company's files, as a move of them asks it.
type filesRows struct {
	collect.References
	unseen func(context.Context) (string, error) // [Engine.unseen]
}

// Lacking is [collect.References.Lacking], and what this node can't read of what may name a file.
func (r filesRows) Lacking(ctx context.Context, in objstore.Backend, found func(objstore.Reference) error) (unread string, err error) {
	if unread, err = r.unseen(ctx); err != nil {
		return "", err
	}
	whole, err := r.References.Lacking(ctx, in, found)
	if err == nil && !whole {
		unread = cmp.Or(unread, "this node can't read every row that names a file")
	}
	return unread, err
}

// filesNodes is every node that runs, by its presence, with what it last said of where the company's files are
// ([coord.FilesStatus]): the stores named as record has them, and nothing for a node that says nothing.
func (e *Engine) filesNodes(ctx context.Context, record coord.ObjectBackends) ([]move.Node, error) {
	ctx, cancel := context.WithTimeout(ctx, filesMoveAsk)
	defer cancel()
	presence, err := e.presences(ctx)
	if err != nil {
		return nil, err
	}
	records, err := e.backends.Fleet.NodeStatusRecords(ctx, coord.NodeStatusRead{Files: true})
	if err != nil {
		return nil, fmt.Errorf("read what the nodes say of where the company's files are: %w", err)
	}
	says, out, own := coord.LiveNodeStatuses(records, presence), []move.Node(nil), false
	for _, lease := range presence {
		if node, is := coord.NodeID(lease.Resource); is {
			out = append(out, move.Node{Name: node, Says: e.filesSaidBy(says[node].Files, record)})
			own = own || node == e.id
		}
	}
	if !own { // WHICH JUST STARTED, and its presence is still to come.
		out = append(out, move.Node{Name: e.id})
	}
	return out, nil
}

// filesSaidBy is what a node says in its status of the stores that record names, nil for one that says nothing.
func (e *Engine) filesSaidBy(is *coord.FilesStatus, record coord.ObjectBackends) *objwhereabouts.State {
	if is == nil {
		return nil
	}
	out := &objwhereabouts.State{Version: is.Version, Puts: is.Puts}
	if is.Version != record.Version {
		return out // THE REST IS OF OTHER STORES, and nobody asks one that goes by another record.
	}
	if left := is.Signed.Until(e.FleetTime()); left > 0 {
		out.Signed = coord.CutAt(e.FleetTime()).Add(left)
	}
	named := record.Named()
	for _, u := range is.Unopened {
		if u.At < 0 || u.At >= len(named) {
			continue
		}
		name, err := objectStoreNamed(named[u.At])
		if err != nil {
			name = string(named[u.At].Settings) // As the mover calls it then.
		}
		out.Unopened = append(out.Unopened, objwhereabouts.Unopened{At: u.At, Name: name, Why: errors.New(u.Why)})
	}
	return out
}

// fleetStream is the broker, as the room in its bucket is asked of it: satisfied by the JetStream queue.
type fleetStream interface {
	FleetStream(ctx context.Context, name string) (jetstream.FleetStream, error)
}

// filesHindered is what keeps new files from going into wish besides the nodes, in a sentence's words, "" for nothing: the
// broker's bucket takes no more than it is given, and once it is full nobody uploads anything.
//
// BY WHAT THE COMPANY'S FILES TAKE AS THEY WERE LAST COUNTED ([coord.StorageCount]), which is some files too few or too many.
func (e *Engine) filesHindered(ctx context.Context, wish coord.ObjectBackend) (string, error) {
	to, err := storeObjectsOf(wish)
	broker, is := e.backends.Queue.(fleetStream)
	if err != nil || !is || to.BackendOrDefault() != config.ObjectBackendNATS {
		return "", err
	}
	count, counted, err := askBriefly(ctx, e.backends.Fleet.StorageCount)
	switch {
	case err != nil:
		return "how much room the files need can't be told: " + err.Error(), nil
	case !counted:
		return "how much room the files need isn't known yet: a node counts them each minute", nil
	}
	bucket, _, err := askBriefly(ctx, func(ctx context.Context) (jetstream.FleetStream, bool, error) {
		stream, unread := broker.FleetStream(ctx, natsobj.Stream)
		return stream, unread == nil, unread
	})
	if err != nil {
		return "how much the broker's bucket may take can't be told: " + err.Error(), nil
	}
	return bucketLacks(count, bucket.MaxBytes), nil
}

// bucketLacks is that the broker's bucket, which takes most at most, 0 for no such limit, is too small for the files counted, ""
// where it isn't.
func bucketLacks(count coord.StorageCount, most uint64) string {
	needs := natsobj.RoomFor(count.Files, count.Bytes)
	if most == 0 || uint64(needs) <= most {
		return ""
	}
	return fmt.Sprintf("the broker's bucket takes %s at most, and the company's %s need about %s there: `crewlet fleet set %s=%s` "+
		"gives it more", objstore.SizeAbout(int64(most)), words.Count(count.Files, "file", "files"), objstore.SizeAbout(needs),
		fleetBucketSize, sizeTyped(bucketOffered(needs)))
}

// bucketOffered is how large a bucket somebody is told to have for what needs so much now: half as much again, in whole GiB.
func bucketOffered(needs int64) int64 {
	const gib = 1 << 30
	return (needs + needs/2 + gib - 1) / gib * gib
}
