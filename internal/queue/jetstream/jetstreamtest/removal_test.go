package jetstreamtest

import (
	"context"
	"errors"
	"slices"
	"sync/atomic"
	"testing"
	"time"

	"github.com/nats-io/nats.go/jetstream"

	js "github.com/crewlet/crewlet/internal/queue/jetstream"
	"github.com/crewlet/crewlet/internal/raftpeer"
)

// movesOff has the broker give every copy that the member goes keeps to another, asked through q, and waits until it has none.
// Each is asked for twice: a second ask finds the move under way or done, and changes nothing about it.
func movesOff(t *testing.T, c *Cluster, q *js.Queue, goes int) (moved []string) {
	t.Helper()
	peer := raftpeer.IDOf(c.Configs[goes].ServerName)
	for _, s := range awaitStreams(t, q, "every stream where it is to be", func(all []js.FleetStream) bool {
		return !slices.ContainsFunc(all, func(s js.FleetStream) bool { return s.Moving || s.Unread != nil })
	}) {
		if !slices.Contains(s.On, peer) {
			continue
		}
		if err := q.MoveCopy(t.Context(), s.Name, peer); err != nil {
			t.Fatal(err)
		}
		if err := q.MoveCopy(t.Context(), s.Name, peer); err != nil && !errors.Is(err, js.ErrNowhereElse) {
			t.Errorf("asked again while it moves: %v", err)
		}
		moved = append(moved, s.Name)
	}
	awaitStreams(t, q, "no copy left on the member that goes", func(all []js.FleetStream) bool {
		return !slices.ContainsFunc(all, func(s js.FleetStream) bool { return s.Moving || slices.Contains(s.On, peer) })
	})
	return moved
}

// EACH COPY OF A SERVER THAT IS TO GO MOVES TO ANOTHER WHILE THE STREAMS ARE WRITTEN, a stream's only one among them, and nothing that was
// acknowledged is lost. So the server can stop, and the group count one less, with every stream whole.
//
// NOT PARALLEL, as TestAMemberWhoseCopyIsShortGivesUpTheLead.
//
// Mutation: take the server out of the group in place of moving anything, and the stream it had alone is empty.
func TestAServersCopiesMoveWhileTheyAreWritten(t *testing.T) {
	const alone, shared = "CREWLET_ALONE", "CREWLET_SHARED"
	c := StartCluster(t, 4, js.Config{Replicas: 3})
	_, api := memberAPI(t, c, 0)
	made, err := api.CreateStream(t.Context(), jetstream.StreamConfig{Name: alone, Subjects: []string{alone}, Replicas: 1})
	if err != nil {
		t.Fatal(err)
	}
	goes := slices.IndexFunc(c.Configs, func(cfg js.Config) bool { return cfg.ServerName == made.CachedInfo().Cluster.Leader })
	stays := (goes + 1) % len(c.Servers)
	q := c.Client(t, stays) // Which makes the engine's streams, three copies each.
	_, api = memberAPI(t, c, stays)
	if _, err := api.CreateStream(t.Context(), jetstream.StreamConfig{Name: shared, Subjects: []string{shared}, Replicas: 3}); err != nil {
		t.Fatal(err)
	}

	written := map[string]*atomic.Uint64{alone: {}, shared: {}}
	writing, stop := context.WithCancel(t.Context())
	done := make(chan struct{})
	go func() {
		defer close(done)
		for writing.Err() == nil {
			for stream, acknowledged := range written {
				// One that is under way as the writing ends is still seen through, so that it is counted where it was kept.
				ctx, cancel := context.WithTimeout(context.WithoutCancel(writing), 5*time.Second)
				if _, err := api.Publish(ctx, stream, make([]byte, 1000), jetstream.WithRetryAttempts(20)); err == nil {
					acknowledged.Add(1)
				}
				cancel()
			}
		}
	}()
	eventually(t, time.Minute, "both streams being written", func() bool { return written[alone].Load() > 100 && written[shared].Load() > 100 })

	if moved := movesOff(t, c, q, goes); !slices.Contains(moved, alone) || len(moved) < 2 {
		t.Fatalf("%v moved, want the stream it had alone and others", moved)
	}
	c.StopMember(goes)
	peer := raftpeer.IDOf(c.Configs[goes].ServerName)
	ctx, cancel := context.WithTimeout(t.Context(), time.Minute)
	defer cancel()
	if err := c.Servers[stays].RemovePeer(ctx, peer); err != nil {
		t.Fatal(err)
	}
	awaitGroup(t, c.Servers[stays], func(g js.MetaGroup) bool { return len(g.Peers) == 3 && !g.Counts(peer) })
	before := written[alone].Load()
	eventually(t, time.Minute, "the stream it had alone being written on", func() bool { return written[alone].Load() > before })
	stop()
	<-done
	for stream, acknowledged := range written {
		s, err := api.Stream(t.Context(), stream)
		if err != nil {
			t.Fatal(err)
		}
		// More than that where a write was stored whose answer was lost.
		if is, want := s.CachedInfo().State.Msgs, acknowledged.Load(); is < want {
			t.Errorf("%s holds %d messages, and %d were acknowledged", stream, is, want)
		}
	}
}

// A COPY THAT NOBODY ELSE CAN TAKE STAYS, and whoever asks hears so: with one server each there is nobody to give it to. Of a stream that
// is gone, or that the server has no copy of, there is nothing to move.
//
// Mutation: ask the server to let go of everything, in place of the stream: its copy goes, and nobody has another.
func TestACopyThatNobodyElseCanTakeStays(t *testing.T) {
	const shared, alone = "CREWLET_SHARED", "CREWLET_ALONE"
	c := StartCluster(t, 3, js.Config{Replicas: 3})
	q := c.Client(t, 0)
	_, api := memberAPI(t, c, 0)
	for stream, copies := range map[string]int{shared: 3, alone: 1} {
		if _, err := api.CreateStream(t.Context(), jetstream.StreamConfig{Name: stream, Subjects: []string{stream}, Replicas: copies}); err != nil {
			t.Fatal(err)
		}
	}
	on := func(name string) []string {
		s, err := q.FleetStream(t.Context(), name)
		if err != nil {
			t.Fatal(err)
		}
		return s.On
	}
	peer := raftpeer.IDOf(c.Configs[1].ServerName)
	if err := q.MoveCopy(t.Context(), shared, peer); !errors.Is(err, js.ErrNowhereElse) {
		t.Errorf("moving one of three copies on three servers ends with %v", err)
	}
	if has := on(shared); len(has) != 3 || !slices.Contains(has, peer) {
		t.Errorf("it is on %v afterwards, want all three", has)
	}
	other := slices.IndexFunc(c.Configs, func(cfg js.Config) bool { return raftpeer.IDOf(cfg.ServerName) != on(alone)[0] })
	if err := q.MoveCopy(t.Context(), alone, raftpeer.IDOf(c.Configs[other].ServerName)); err != nil {
		t.Errorf("moving a copy that a server hasn't: %v", err)
	}
	if err := q.MoveCopy(t.Context(), "CREWLET_NEVER_MADE", peer); err != nil {
		t.Errorf("moving a copy of a stream that isn't there: %v", err)
	}
}

// A SERVER THAT PROMISED MORE THAN IT MAY STORE CAN STILL BE EMPTIED, though it refuses every change of its streams for itself: too small a
// disk is why somebody takes one away.
//
// NOT PARALLEL, as TestAMemberWhoseCopyIsShortGivesUpTheLead.
//
// Mutation: none that this module could make: it holds what the broker does, which the removal of a node rests on (internal/engine).
func TestAServerThatPromisedTooMuchCanBeEmptied(t *testing.T) {
	const alone, shared = "CREWLET_ALONE", "CREWLET_SHARED"
	c := StartCluster(t, 4, js.Config{Replicas: 3})
	_, api := memberAPI(t, c, 0)
	made, err := api.CreateStream(t.Context(), jetstream.StreamConfig{Name: alone, Subjects: []string{alone}, Replicas: 1, MaxBytes: 2 << 30})
	if err != nil {
		t.Fatal(err)
	}
	goes := slices.IndexFunc(c.Configs, func(cfg js.Config) bool { return cfg.ServerName == made.CachedInfo().Cluster.Leader })
	stays := (goes + 1) % len(c.Servers)
	q := c.Client(t, stays)
	_, api = memberAPI(t, c, stays)
	if _, err := api.CreateStream(t.Context(), jetstream.StreamConfig{Name: shared, Subjects: []string{shared}, Replicas: 3, MaxBytes: 2 << 30}); err != nil {
		t.Fatal(err)
	}
	for range 100 {
		if _, err := api.Publish(t.Context(), alone, make([]byte, 1000)); err != nil {
			t.Fatal(err)
		}
	}
	c.StopMember(goes)
	c.RestartMemberWith(t, goes, func(cfg *js.Config) { cfg.StoreMaxBytes = 1 << 30 })
	eventually(t, time.Minute, "it being back with more promised than it may store", func() bool {
		stores, err := c.Servers[stays].Stores(t.Context())
		if err != nil {
			return false
		}
		for _, m := range stores {
			if m.Node == c.Configs[goes].ServerName {
				return m.Limit == 1<<30 && m.Reserved > m.Limit
			}
		}
		return false
	})
	if moved := movesOff(t, c, q, goes); !slices.Contains(moved, alone) {
		t.Fatalf("%v moved, want the stream it had alone", moved)
	}
	s, err := api.Stream(t.Context(), alone)
	if err != nil {
		t.Fatal(err)
	}
	if is := s.CachedInfo().State.Msgs; is != 100 {
		t.Errorf("the stream it had alone holds %d messages, want the hundred", is)
	}
}

// took is how long something took since at, for a case's log: it decides nothing.
func took(at time.Time) time.Duration {
	return time.Since(at).Round(time.Millisecond) //fixedwait:measure what a start costs, which decides nothing
}

// A SERVER ASKS THE OTHERS WHETHER IT MAY JOIN BEFORE IT DOES. One that may not never becomes a voter again: it reads what they keep as a
// guest, ends, and leaves its store to whoever starts it next. Where none of the others answers nobody is asked, and it starts.
//
// Mutation: ask once the server runs, and the group counts it as it asks; or fail the start where nobody answers.
func TestAServerAsksWhetherItMayJoin(t *testing.T) {
	const goes = 2
	c := StartCluster(t, 3, js.Config{Replicas: 3})
	_, api := memberAPI(t, c, 0)
	records, err := api.CreateKeyValue(t.Context(), jetstream.KeyValueConfig{Bucket: "records", Replicas: 3})
	if err != nil {
		t.Fatal(err)
	}
	if _, err = records.PutString(t.Context(), "out", c.Configs[goes].ServerName); err != nil {
		t.Fatal(err)
	}
	peer := raftpeer.IDOf(c.Configs[goes].ServerName)
	c.StopMember(goes)
	remove, cancel := context.WithTimeout(t.Context(), time.Minute)
	defer cancel()
	if err := c.Servers[0].RemovePeer(remove, peer); err != nil {
		t.Fatal(err)
	}
	two := func(g js.MetaGroup) bool { return len(g.Peers) == 2 && !g.Counts(peer) }
	awaitGroup(t, c.Servers[0], two)

	errOut := errors.New("it was taken out")
	asked, stays := 0, js.MetaGroup{}
	mayJoin := func(ctx context.Context, others jetstream.JetStream) error {
		asked++
		if g, err := c.Servers[0].MetaGroup(); err != nil || !two(g) {
			t.Errorf("as it asks the group counts %+v (%v), want the other two", g.Peers, err)
		}
		seen, err := others.KeyValue(ctx, "records")
		if err != nil {
			return err
		}
		out, err := seen.Get(ctx, "out")
		if err == nil && string(out.Value()) == c.Configs[goes].ServerName {
			return errOut
		}
		return nil
	}
	cfg := c.Configs[goes]
	cfg.MayJoin = mayJoin
	at := time.Now()
	if srv, err := js.StartServer(t.Context(), cfg); !errors.Is(err, errOut) {
		if err == nil {
			srv.Shutdown()
		}
		t.Fatalf("a server that was taken out starts with %v", err)
	}
	t.Logf("refused after %s", took(at))
	if g, err := c.Servers[0].MetaGroup(); err != nil || !two(g) {
		t.Errorf("afterwards the group counts %+v (%v), want the other two", g.Peers, err)
	}

	if _, err = records.PutString(t.Context(), "out", "somebody else"); err != nil {
		t.Fatal(err)
	}
	at = time.Now()
	c.Configs[goes].MayJoin = mayJoin
	c.Configs[goes].MayStay = func(_ context.Context, _ jetstream.JetStream, group js.MetaGroup) error {
		stays = group
		return errOut
	}
	c.restartServer(t, goes)
	t.Logf("started after %s", took(at))
	// It follows the others at once. They count it as one of them five minutes after they took it out, and no sooner
	// (raft.go's peerRemoveTimeout).
	awaitGroup(t, c.Servers[goes], func(g js.MetaGroup) bool { return g.Leader != "" })
	if asked != 2 {
		t.Errorf("it asked %d times, want once at each start", asked)
	}

	for i := range c.Servers {
		c.StopMember(i)
	}
	at = time.Now()
	c.restartServer(t, goes) // Nobody listens.
	t.Logf("started alone after %s", took(at))
	c.StopMember(goes)
	c.restartServer(t, 0)
	at = time.Now()
	c.restartServer(t, goes) // One listens, and can't answer.
	t.Logf("started beside one that has no quorum after %s", took(at))
	if asked != 2 {
		t.Errorf("it asked %d times, want no more where nobody answers", asked)
	}
	c.restartServer(t, 1)
	awaitGroup(t, c.Servers[goes], func(g js.MetaGroup) bool { return g.Leader != "" })

	// Having joined with nobody to ask, it asks once it can, before its client makes anything.
	if q, err := c.Servers[goes].Client(t.Context()); !errors.Is(err, errOut) {
		if err == nil {
			_ = q.Stop(t.Context())
		}
		t.Errorf("a server that may not stay gets its client with %v", err)
	}
	if !stays.Counts(peer) || len(stays.Peers) != 3 {
		t.Errorf("as it asks the group is %+v, want all three", stays.Peers)
	}
	_, api = memberAPI(t, c, 1)
	for name := range api.StreamNames(t.Context()).Name() {
		if name != "KV_records" {
			t.Errorf("it made %s before it asked", name)
		}
	}
}

// A MEMBER THAT HEARS OF ITS OWN REMOVAL AS IT JOINS STARTS OVER, and is up in the end, with its client. The others' log of their group holds
// a removal for up to a minute, so one that somebody had back within that hears of it although it may join again. Here another takes the first
// server out once it follows them, which is that entry coming to it.
//
// Mutations: start it once; start the next one while the one before it still drops what it kept; take another report of nats-server's for
// that of its removal, and its start blames the disk.
func TestAMemberThatHearsOfItsRemovalStartsOver(t *testing.T) {
	const goes = 2
	c := StartCluster(t, 3, js.Config{Replicas: 3})
	c.Client(t, 0) // Which makes the engine's streams.
	c.StopMember(goes)
	var began []*js.Server
	at := time.Now()
	server, client, err := js.Join(t.Context(), c.Configs[goes], func(s *js.Server) {
		if began = append(began, s); len(began) > 1 {
			return
		}
		awaitGroup(t, s, func(g js.MetaGroup) bool { return g.Leader != "" })
		ctx, cancel := context.WithTimeout(t.Context(), time.Minute)
		defer cancel()
		if err := c.Servers[0].RemovePeer(ctx, raftpeer.IDOf(c.Configs[goes].ServerName)); err != nil {
			t.Error(err)
		}
		eventually(t, time.Minute, "it hearing of that", func() bool {
			_, err := s.MetaGroup()
			return errors.Is(err, js.ErrMetaGroupDown)
		})
	})
	if err != nil {
		t.Fatalf("a member that heard of its removal as it joined ends with %v", err)
	}
	c.Servers[goes] = server
	c.life.Cleanup(server.Shutdown)
	t.Cleanup(func() { _ = client.Stop(context.WithoutCancel(t.Context())) })
	t.Logf("up with server %d after %s", len(began), took(at))
	if len(began) < 2 || began[len(began)-1] != server {
		t.Fatalf("it began %d servers, want the first over and the last one kept", len(began))
	}
	for i, s := range began[:len(began)-1] {
		if s.Death() != nil {
			t.Errorf("server %d still runs", i+1)
		}
	}
	awaitStreams(t, client, "each stream answering the member that is back", func(all []js.FleetStream) bool {
		return len(all) > 0 && !slices.ContainsFunc(all, func(s js.FleetStream) bool { return s.Unread != nil })
	})
}

// A MEMBER IS READY ONCE IT KNOWS WHAT CHANGED WHILE IT WAS AWAY, and its start goes by how things are: that a stream is gone, or that it
// was taken out itself. It is current a moment sooner, with the entries it lacked and not yet the word that they hold. Three times over, since
// that moment is a second at most.
//
// Mutation: go by its being current alone.
func TestAMemberIsReadyOnceItKnowsWhatChangedWhileItWasAway(t *testing.T) {
	const away, stays = 2, "CREWLET_STAYS"
	c := StartCluster(t, 3, js.Config{Replicas: 3})
	_, api := memberAPI(t, c, 0)
	goes := []string{"CREWLET_FIRST", "CREWLET_SECOND", "CREWLET_THIRD"}
	for _, name := range append([]string{stays}, goes...) {
		if _, err := api.CreateStream(t.Context(), jetstream.StreamConfig{Name: name, Subjects: []string{name}, Replicas: 3}); err != nil {
			t.Fatal(err)
		}
	}
	for _, name := range goes {
		c.StopMember(away)
		eventually(t, time.Minute, name+" being deleted", func() bool {
			err := api.DeleteStream(t.Context(), name)
			return err == nil || errors.Is(err, jetstream.ErrStreamNotFound)
		})
		back := c.restartServer(t, away)
		if err := back.AwaitClusterReady(t.Context(), 3); err != nil {
			t.Fatal(err)
		}
		held, err := back.HeldCopies()
		if err != nil {
			t.Fatal(err)
		}
		if held[name] != 0 || held[stays] != 3 {
			t.Errorf("ready, it holds %v, want %s and not %s", held, stays, name)
		}
	}
}
