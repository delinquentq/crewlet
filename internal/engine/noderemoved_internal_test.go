package engine

import (
	"context"
	"errors"
	"path/filepath"
	"strings"
	"testing"
	"testing/synctest"
	"time"

	"github.com/nats-io/nats.go"

	"github.com/crewlet/crewlet/internal/config"
	"github.com/crewlet/crewlet/internal/coord"
	"github.com/crewlet/crewlet/internal/coord/kv"
	"github.com/crewlet/crewlet/internal/jsapi"
	"github.com/crewlet/crewlet/internal/queue"
	"github.com/crewlet/crewlet/internal/queue/jetstream"
	"github.com/crewlet/crewlet/internal/queue/jetstream/brokertest"
	"github.com/crewlet/crewlet/internal/queue/jetstream/externaltest"
	"github.com/crewlet/crewlet/internal/shortcopy"
	"github.com/crewlet/crewlet/internal/store"
	"github.com/crewlet/crewlet/internal/store/storetest"
	"github.com/crewlet/crewlet/internal/usage"
)

// A REMOVED NODE ENDS AS IT STARTS, and asks twice: before its broker joins the others, and once it has reached them, since there may
// have been nobody to ask. One that hasn't gone yet by its own judgement starts, as does one that somebody has back. WHERE NOBODY CAN SAY, IT
// JOINS, and goes no further before it knows. ONCE IT HAS JOINED IT STAYS WHERE THE OTHERS NEED IT to decide anything: they count it again.
//
// Mutations: leave out either of the two; go by a removal's being there, whatever its step, or by another node's; keep one from joining
// that nobody could say it of; take a removal that can't be read for none once it has joined; have it go although too few others run, or
// stay although enough do.
func TestARemovedNodeEndsAsItStarts(t *testing.T) {
	t.Parallel()
	const node = "node-c"
	b := testBootstrap(t)
	b.Stream.Type, b.Stream.Token = config.StreamNATS, externaltest.Token
	b.Stream.URL = externaltest.Start(t, queue.MaxPayloadBytes).URL()
	nc, err := nats.Connect(b.Stream.URL, nats.Token(b.Stream.Token))
	if err != nil {
		t.Fatalf("connect: %v", err)
	}
	t.Cleanup(nc.Close)
	js, err := jsapi.Account().Client(nc)
	if err != nil {
		t.Fatal(err)
	}
	cfg := jetstream.Config{ServerName: node}
	asksToJoin(&b, &cfg)
	starts := func(where string, out bool) {
		t.Helper()
		_, asked := errors.AsType[*NodeRemoved](cfg.MayJoin(t.Context(), js))
		err := cfg.MayStay(t.Context(), js, jetstream.MetaGroup{}) // The broker of somebody else counts nobody.
		_, reached := errors.AsType[*NodeRemoved](err)
		if asked != out || reached != out || !out && err != nil {
			t.Errorf("%s it is kept from joining: %v, and ended once it has: %v (%v), want %v", where, asked, reached, err, out)
		}
	}
	starts("where nothing is kept yet", false)
	records, err := kv.OpenFleet(t.Context(), js, coordinationStoresOf(&b).fleet)
	if err != nil {
		t.Fatalf("open the fleet's store: %v", err)
	}
	asksFor(t, records, func(is *coord.NodeRemoval) { is.Step = coord.RemovalOut }, "node-b")
	starts("where another node is out", false)
	asksFor(t, records, nil, node)
	for step, out := range map[coord.RemovalStep]bool{coord.RemovalMoves: false, coord.RemovalStops: false, coord.RemovalLeaves: true,
		coord.RemovalOut: true, coord.RemovalReturns: false} {
		is := removalOf(t, records, node)
		is.Step = step
		if _, ok, err := records.SetNodeRemoval(t.Context(), is); err != nil || !ok {
			t.Fatalf("have its removal be %s: %v, %v", step, ok, err)
		}
		starts("while its removal is "+string(step), out)
	}
	is := removalOf(t, records, node)
	is.Step = coord.RemovalOut
	if _, ok, err := records.SetNodeRemoval(t.Context(), is); err != nil || !ok {
		t.Fatalf("have its removal be over: %v, %v", ok, err)
	}
	group := groupOf("node-a", "node-b", node)
	if err := cfg.MayStay(t.Context(), js, group); err == nil {
		t.Error("it stays although the two others run")
	}
	group.Peers[1].Offline = true
	if err := cfg.MayStay(t.Context(), js, group); err != nil {
		t.Errorf("it ends with %v although the only other that runs decides nothing by itself", err)
	}
	nc.Close()
	ctx, cancel := context.WithTimeout(t.Context(), 5*time.Second)
	defer cancel()
	if err := cfg.MayJoin(ctx, js); err != nil {
		t.Errorf("where nobody can say, it doesn't join: %v", err)
	}
	if err := cfg.MayStay(ctx, js, jetstream.MetaGroup{}); err == nil {
		t.Error("once it has joined it goes on although nobody could say")
	}
}

// A NODE THAT IS TO GO FOR GOOD KEEPS NOTHING THAT THE OTHERS LACK as it goes: no copy that another server could be given, or is being, none
// that may hold more than the others', and no data that no other node has all of. WHAT IT CAN'T TELL holds it as well.
//
// Mutations: ask only for a copy that it alone has; pass one that is on its way to another; pass what nobody can read; ask nothing of the data.
func TestANodeThatGoesForGoodKeepsNothingThatTheOthersLack(t *testing.T) {
	t.Parallel()
	const goes = "node-a" // as its own engine has it
	for name, tc := range map[string]struct {
		streams  []jetstream.FleetStream
		unjudged bool // whether nobody can tell who has the data
		unread   error
		keeps    string // "" for nothing
	}{
		"nothing":                         {},
		"what every other server has":     {streams: []jetstream.FleetStream{keptOn("ALL", 10, fleetServers...)}},
		"what others alone have":          {streams: []jetstream.FleetStream{keptOn("B", 10, "node-b")}},
		"the only copy of something":      {streams: []jetstream.FleetStream{keptOn("A", 10, goes)}, keeps: "another server is still to be given its copy of 1 stream"},
		"one that two of three have":      {streams: []jetstream.FleetStream{keptOn("TWO", 10, goes, "node-b")}, keeps: "another server is still to be given its copy of 1 stream"},
		"two, one of which is on its way": {streams: []jetstream.FleetStream{goesFrom(goes, "node-b", keptOn("A", 10, goes)), keptOn("TWO", 10, goes, "node-b")}, keeps: "another server is still to be given its copy of 2 streams"},
		"one that nobody can read":        {streams: []jetstream.FleetStream{{Name: "LOST", Unread: errors.New("no leader")}}, keeps: "LOST can't be read: no leader"},
		"data that nobody can judge":      {unjudged: true, keeps: "whether another node has all of the company's data can't be told: "},
		"nobody can say what it keeps":    {unread: errors.New("no answer in time"), keeps: "undecided"},
	} {
		t.Run(name, func(t *testing.T) {
			t.Parallel()
			e, records := askedFleet(t, tc.streams...)
			asksFor(t, records, nil, goes)
			e.backends.Queue.(*copiesQueue).unread = tc.unread
			if tc.unjudged {
				e.core.Store(nil)
			}
			err := e.keepsNothing(t.Context())
			keeps, is := errors.AsType[*stillKeeps](err)
			switch {
			case tc.keeps == "":
				if err != nil {
					t.Errorf("it is held by %v", err)
				}
			case tc.unread != nil:
				if !errors.Is(err, ErrNodeUndecided) || is {
					t.Errorf("it is held by %v, want that nobody could judge it", err)
				}
			case !is || !strings.HasPrefix(keeps.what, tc.keeps):
				t.Errorf("it is held by %v, want that it keeps %q", err, tc.keeps)
			}
		})
	}
}

// keepsQueue is [hearsAll] over a broker that keeps streams.
type keepsQueue struct {
	hearsAll
	streams []jetstream.FleetStream
}

func (q *keepsQueue) FleetStreams(context.Context) ([]jetstream.FleetStream, error) {
	return q.streams, nil
}
func (q *keepsQueue) MoveCopy(context.Context, string, string) error {
	return errors.New("nobody asks it to")
}

// DATA THAT ONLY ONE THAT WENT HAS TOO IS WITH NO OTHER, however live that one is: somebody may have started it again, and it goes down once more
// as soon as that is seen. One that is to go after this node stays until then.
//
// Mutation: count on one that went.
func TestANodeThatGoesCountsOnNoneThatWent(t *testing.T) {
	t.Parallel()
	log, _ := openAged(t, brokertest.TempDir(t))
	for range 3 {
		if _, _, err := log.Append(t.Context(), "crewlet.aged.log.object", "", nil, []byte("{}")); err != nil {
			t.Fatalf("append: %v", err)
		}
	}
	if err := log.Purge(t.Context(), 3); err != nil {
		t.Fatalf("trim the log: %v", err)
	}
	stats, err := log.Stats(t.Context())
	if err != nil || stats.FirstSeq != 3 {
		t.Fatalf("the trimmed log is %+v (%v), want its third record first", stats, err)
	}
	e, records := askedFleet(t)
	days := usage.Domain{}
	e.core.Load().log.logs = newLogSet([]*runningLog{{domain: days, spec: days.Stream(), log: log}})
	for node, seq := range map[string]uint64{"node-a": 3, "node-b": 3, "node-c": 1} { // The last can't read on: the second record is gone.
		if err := records.PutPositions(t.Context(), coord.NodePositions{NodeID: node, Domains: map[string]coord.DomainPosition{
			days.Name(): {Seq: seq, StreamCreatedAt: stats.CreatedAt}}}); err != nil {
			t.Fatalf("publish %s's position: %v", node, err)
		}
	}
	asksFor(t, records, nil, "node-a", "node-b")
	if err := e.keepsNothing(t.Context()); err != nil {
		t.Errorf("beside another with all of the data, which is to go after it, it is held by %v", err)
	}
	is := removalOf(t, records, "node-b")
	is.Step = coord.RemovalLeaves
	if _, ok, err := records.SetNodeRemoval(t.Context(), is); err != nil || !ok {
		t.Fatalf("have node-b gone: %v, %v", ok, err)
	}
	const alone = "no other node that runs has all of the company's data"
	if keeps, held := errors.AsType[*stillKeeps](e.keepsNothing(t.Context())); !held || keeps.what != alone {
		t.Errorf("beside one that went, it is held by %v, want that %s", keeps, alone)
	}
}

// A NODE IS KEPT OUT FROM WHEN IT WENT, BY ITS OWN JUDGEMENT: until then it stays up with whatever it alone keeps, however much it is hurried,
// and starts again after a crash as any other does. A stop that waits for nothing is a person's, and says nothing of whether the node may start
// again; and one that somebody has back meanwhile goes down, and stays had back. That it goes for good holds whatever else it is told.
//
// Mutations: say it as the node is told; go with what it keeps, once it is hurried, or without its roles unasked; say it of a stop that nobody
// judged, or that is only a stop; forget it once somebody else stops the node too; take back that it is had back; go although that couldn't be
// kept.
func TestANodeIsKeptOutFromWhenItWent(t *testing.T) {
	t.Parallel()
	removes, plain := NodeOrder{Op: NodeStop, Removes: true, By: ada}, NodeOrder{Op: NodeStop, By: grace}
	hurriedOut, forced := removes, plain
	hurriedOut.Now, forced.Force = true, true
	only := []jetstream.FleetStream{keptOn("A", 10, "node-a")}
	const keeps = "another server is still to be given its copy of 1 stream"
	for name, tc := range map[string]struct {
		order  NodeOrder
		then   NodeOrder // what it is told on top of that, the zero value for nothing
		keeps  []jetstream.FleetStream
		alone  bool // since it was told: no other node takes work
		had    bool // back, once it was told
		unread bool // whether who is away can't be read from then on
		unkept bool // whether that it went can't be written
		stays  string
		step   coord.RemovalStep
	}{
		"it keeps nothing":                       {order: removes, step: coord.RemovalLeaves},
		"it keeps something":                     {order: removes, keeps: only, stays: keeps, step: coord.RemovalStops},
		"it keeps something, and is hurried":     {order: hurriedOut, keeps: only, stays: keeps, step: coord.RemovalStops},
		"it is the last that takes work":         {order: removes, alone: true, stays: "no other node takes work", step: coord.RemovalStops},
		"a person stops it":                      {order: plain, step: coord.RemovalStops},
		"a person stops it without waiting":      {order: forced, keeps: only, step: coord.RemovalStops},
		"a person stops it too":                  {order: removes, then: plain, keeps: only, stays: keeps, step: coord.RemovalStops},
		"a person stops it too, without waiting": {order: removes, then: forced, keeps: only, step: coord.RemovalStops},
		"somebody has it back":                   {order: removes, had: true, step: coord.RemovalReturns},
		"nobody can say whether it may stay out": {order: removes, unread: true, stays: "couldn't be told", step: coord.RemovalStops},
		"that it went can't be kept":             {order: removes, unkept: true, stays: "keep that this node went for good", step: coord.RemovalStops},
	} {
		t.Run(name, func(t *testing.T) {
			t.Parallel()
			synctest.Test(t, func(t *testing.T) {
				f, seen := newToldFleet(), &fakeMember{group: groupOf(fleetServers...)}
				seen.group.Peers[0].Self = true
				for _, node := range fleetServers {
					seen.stores = append(seen.stores, shortcopy.Member{Node: node, Limit: -1, Copies: map[string]shortcopy.Copy{}})
				}
				seen.stores[0].Copies["A"] = shortcopy.Copy{Last: 100, Whole: true}
				e := f.started(t, "node-a", seen)
				f.started(t, "node-b", nil)
				f.started(t, "node-c", nil)
				db, _ := storetest.OpenEstate(t, filepath.Join(t.TempDir(), "company.db"), store.Options{}, 1)
				defer func() { _ = db.Close() }() // What it has at work ends with the bubble.
				e.boot, e.backends.Store = &config.Bootstrap{}, db
				e.backends.Queue = &keepsQueue{hearsAll: e.backends.Queue.(hearsAll), streams: tc.keeps}
				asksFor(t, f.record, func(is *coord.NodeRemoval) { is.Step = coord.RemovalStops }, "node-a")
				mustTake(t, e, tc.order)
				if tc.then.Op != "" {
					mustTake(t, e, tc.then)
				}
				if is := removalOf(t, f.record, "node-a"); is.Step != coord.RemovalStops {
					t.Fatalf("told to go, its removal is %s already", is.Step)
				}
				if tc.alone {
					f.gone(t, "node-b")
					f.gone(t, "node-c")
				}
				if tc.had {
					is := removalOf(t, f.record, "node-a")
					is.Step = coord.RemovalReturns
					if _, ok, err := f.record.SetNodeRemoval(t.Context(), is); err != nil || !ok {
						t.Fatalf("have it back: %v, %v", ok, err)
					}
				}
				if tc.unread {
					f.unreadWhile(func() bool { return true })
				}
				if tc.unkept {
					e.backends.Fleet = &removalStore{fleetStore: f.record, unanswered: errors.New("coordination timed out")}
				}
				e.Drain(t.Context())
				bound, cancel := context.WithTimeout(t.Context(), time.Hour)
				defer cancel()
				went := make(chan struct{})
				go func() {
					defer close(went)
					e.AwaitSpared(bound)
				}()
				time.Sleep(10 * time.Minute)
				if entry, _ := e.away.current(); !strings.Contains(entry.Waits, tc.stays) {
					t.Errorf("it says that it waits for %q, want %q in that", entry.Waits, tc.stays)
				}
				<-went
				if stayed := bound.Err() != nil; stayed != (tc.stays != "") {
					t.Errorf("it stayed up: %v", stayed)
				}
				if is := removalOf(t, f.record, "node-a"); is.Step != tc.step {
					t.Errorf("its removal is %s, want %s", is.Step, tc.step)
				}
			})
		})
	}
}
