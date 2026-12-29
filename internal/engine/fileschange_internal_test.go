package engine

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"slices"
	"strings"
	"testing"
	"testing/synctest"
	"time"

	"github.com/crewlet/crewlet/internal/config"
	"github.com/crewlet/crewlet/internal/coord"
	coordmemory "github.com/crewlet/crewlet/internal/coord/memory"
	"github.com/crewlet/crewlet/internal/objstore"
	"github.com/crewlet/crewlet/internal/objstore/s3obj/s3fake"
)

// filesInto is a change of the fleet's settings, of which nothing says who asks, that has the company's files be in o.
func filesInto(t *testing.T, o config.StoreObjects) string {
	t.Helper()
	text, err := json.Marshal(map[string]any{"store": map[string]any{"objects": o}})
	if err != nil {
		t.Fatal(err)
	}
	return string(text)
}

// NO FILE GOES WHERE FILES ARE THAT NONE OF THE COMPANY'S RECORDS NAME, which the engine would take for its own leftovers there and delete. They
// stay where they were for as long, and whoever told them on reads why, and what to do. Once those files are gone the company's go on by themselves,
// and they come back later to a bucket that has some of its own in it.
//
// Mutations: look into no bucket before new files go there; look into one that they were in before; go there all the same.
func TestTheFilesNeverGoAmongSomebodyElses(t *testing.T) {
	t.Parallel()
	boot, bucket := testBootstrap(t), bucketNamed("acme")
	synctest.Test(t, func(t *testing.T) {
		f := newFilesFleet(&boot, onBroker, bucket)
		e := f.runs(t, "node-a")
		file, theirs := f.keeps(t, e, "a file"), objstore.KeyAt(time.Now()).Name()
		if err := f.stores[1].Put(t.Context(), theirs, strings.NewReader("theirs"), objstore.PutMeta{}); err != nil {
			t.Fatal(err)
		}
		d := f.moves(t, e)
		d.start(t.Context())
		t.Cleanup(d.stop)
		of := f.wants(t, &bucket)
		time.Sleep(filesMoveLook + filesMoveLook/2)
		synctest.Wait()
		at, is := f.at(t)
		if at.Next == nil || is.Done || !strings.HasPrefix(is.Waits, "the bucket acme holds files that none of the company's records name") ||
			!strings.Contains(is.Waits, "store.objects.s3.prefix=") {
			t.Errorf("with somebody else's file in the bucket the company's are in %s, and it is said that %+v", storesNamed(at.Named()...), is)
		}
		if f.holds(t, bucket, file) || f.holds(t, bucket, f.keeps(t, e, "another file")) {
			t.Error("a file of the company's is among somebody else's")
		}
		if err := f.stores[1].Delete(t.Context(), theirs); err != nil {
			t.Fatal(err)
		}
		if at, _ = filesCome(t, f, of); !f.holds(t, bucket, file) || storesNamed(at.Named()...) != bucket.Identity() {
			t.Errorf("with that one gone the files are in %s", storesNamed(at.Named()...))
		}
		for _, o := range []config.StoreObjects{onBroker, bucket} {
			if at, _ = filesCome(t, f, f.wants(t, &o)); storesNamed(at.Named()...) != o.Identity() {
				t.Errorf("told to be in %s again they are in %s", o.Identity(), storesNamed(at.Named()...))
			}
		}
	})
}

// WHOEVER HAS THE FILES MOVED READS BEFOREHAND WHAT BECOMES OF THEM, AND WHAT WOULD KEEP THEM: a bucket that this node can't use, one with somebody
// else's files, the place that it copies its backups to, too little room on the broker. None of it refuses the change, which waits for that instead,
// and nothing is written into the bucket to find it out.
//
// Mutations: try the bucket by writing into it, or by its settings alone; look for somebody else's files in a store that the company's were in, or name
// none; leave out what they count, where they go or where they stay; ask how much a store takes that they are in already.
func TestAChangeOfWhereTheFilesAreSaysWhatBecomesOfThem(t *testing.T) {
	for name, value := range map[string]string{"FILES_ID": "AKIAEXAMPLE", "FILES_KEY": "example-secret", "OTHER_KEY": "another-secret"} {
		t.Setenv(name, value)
	}
	srv, boot := s3fake.Start(t, "files"), testBootstrap(t)
	srv.Put(objstore.KeyAt(time.Now()).Name(), []byte("theirs"))
	boot.Backup.Offsite = offsiteIn(srv)
	f := newFilesFleet(&boot, onBroker)
	e := f.runs(t, "node-a")
	e.objects.mover = f.moves(t, e)
	e.backends.Queue = aBroker{most: 1000}
	f.keeps(t, e, "a file")
	in := func(prefix, secret string) config.StoreObjects {
		o := bucketOn(srv)
		o.S3.Prefix, o.S3.AccessKeyID, o.S3.SecretAccessKey = prefix, "${FILES_ID}", "${"+secret+"}"
		return o
	}
	check := func(name, patch, files string, warns ...string) {
		t.Helper()
		ask := fleetAsks(patch)
		ask.Check, ask.Trusted = true, true
		out, err := e.FleetSettings().Change(t.Context(), ask)
		as := err == nil && out.Files == files && len(out.Warnings) == len(warns)
		for i := range warns {
			as = as && out.Warnings[i].Path == filesSetting && strings.Contains(out.Warnings[i].Message, warns[i])
		}
		if !as {
			t.Errorf("%s: it says %q and warns of %q (%v), want %q and %q", name, out.Files, warned(out.Warnings), err, files, warns)
		}
	}
	const ours = "ours/"
	bucket, others := "the bucket files, under ours/, at "+srv.URL, "the bucket files, at "+srv.URL
	goes := func(files, into, from string) string {
		return fmt.Sprintf("The company's files%s are copied into %s while the company works, and new ones go there once every node that runs can use "+
			"it. Nothing is deleted from %s, where they are now.", files, into, from)
	}
	const broker, counted = "the broker's own bucket", " (1 file, 6 bytes)"

	check("before anybody counted them", filesInto(t, in(ours, "FILES_KEY")), goes("", bucket, broker))
	if err := f.records.RecordStorageCount(t.Context(), coord.StorageCount{Node: "node-a", Files: 1, Bytes: 6, CountedAt: time.Now().UTC()}); err != nil {
		t.Fatal(err)
	}
	check("into a part of their own", filesInto(t, in(ours, "FILES_KEY")), goes(counted, bucket, broker))
	check("among somebody else's", filesInto(t, in("", "FILES_KEY")), goes(counted, others, broker),
		"the bucket files holds files that none of the company's records name, such as another company's")
	check("by a secret that nobody keeps", filesInto(t, in(ours, "NOWHERE")), goes(counted, bucket, broker),
		"this node can't use "+bucket+": the company's files are reached with the secret NOWHERE")
	check("where this node copies its backups to", filesInto(t, in("crewlet/", "FILES_KEY")),
		goes(counted, "the bucket files, under crewlet/, at "+srv.URL, broker), "copies its backups to where the company's files are to be")
	srv.AllowOnly("another/")
	check("into one that takes nothing from this node", filesInto(t, in(ours, "FILES_KEY")), goes(counted, bucket, broker), "AccessDenied")
	srv.AllowOnly("")
	check("where they are", filesInto(t, onBroker), "The company's files stay in "+broker+".")

	recordFiles(t, f.records, coord.ObjectBackends{In: toldEntry(t, in("", "FILES_KEY"))})
	check("where they are, by another secret", filesInto(t, in("", "OTHER_KEY")), "The company's files stay in "+others+". Each node reaches it by these "+
		"settings once it could open it with them, and as before until then.")
	check("back where they don't fit", filesInto(t, onBroker), goes(counted, broker, others),
		"the broker's bucket takes 1000 bytes at most, and the company's files need about 1030 bytes there")
	inBucket := in("", "FILES_KEY")
	f.wants(t, &inBucket)
	check("nowhere that anybody says", `{"store":{"objects":{"backend":null}}}`,
		"The company's files stay in "+others+". Nobody says any more where they are to be.")
	recordFiles(t, f.records, coord.ObjectBackends{In: toldEntry(t, in(ours, "FILES_KEY")),
		Also: []coord.ObjectBackend{toldEntry(t, onBroker), toldEntry(t, in("", "FILES_KEY"))}})
	check("nowhere, on their way", `{"store":{"objects":{"backend":null}}}`,
		"The company's files stay in "+bucket+", and what is still elsewhere is copied there. Nobody says any more where they are to be.")
	check("back to where they were", filesInto(t, in("", "OTHER_KEY")), goes(counted, others, bucket))

	for _, op := range []string{"PutObject", "DeleteObject", "DeleteObjects", "HeadBucket", "HeadObject", "GetObject"} {
		if n := srv.RequestsOf(op); n > 0 {
			t.Errorf("to find it out the bucket was asked %d times for %s", n, op)
		}
	}
	if len(srv.Keys()) != 1 || srv.RequestsOf("ListObjectsV2") == 0 {
		t.Errorf("it was listed %d times, and holds %q", srv.RequestsOf("ListObjectsV2"), srv.Keys())
	}
}

// THE FILES AND THE SIZE OF THE BUCKET THEY COME TO ARE ONE REQUEST: the size is judged by where they are to be, and whether they fit by the size that
// they are given with it. A size alone, for a bucket that they aren't in, stays refused.
//
// Mutations: judge the size by where they are; judge whether they fit by what the bucket takes now.
func TestTheFilesAndTheSizeOfTheirBucketAreOneRequest(t *testing.T) {
	t.Parallel()
	const gib = 1 << 30
	fleet, e := serversOf(t, []string{"node-a"})
	bucket := bucketNamed("acme")
	e.backends.Queue, e.boot = aBroker{EventQueue: e.backends.Queue, most: gib}, &config.Bootstrap{}
	e.backends.Objects = filesTold(t, coordmemory.NewFleet(), bucket)
	recordFiles(t, fleet.record, coord.ObjectBackends{In: toldEntry(t, bucket)})
	if err := fleet.record.RecordStorageCount(t.Context(), coord.StorageCount{Node: "node-a", Files: 3000, Bytes: 10 * gib,
		CountedAt: time.Now().UTC()}); err != nil {
		t.Fatal(err)
	}
	for patch, tc := range map[string]struct {
		warns string // of the files, "" for nothing
		fails bool
	}{
		`{"backend":"nats","nats_max_bytes":17179869184}`: {},
		`{"backend":"nats","nats_max_bytes":8589934592}`:  {warns: "the broker's bucket takes 8 GiB at most"},
		`{"backend":"nats"}`:                              {warns: "the broker's bucket takes 1 GiB at most"},
		`{"nats_max_bytes":8589934592}`:                   {fails: true},
	} {
		ask := fleetAsks(`{"store":{"objects":` + patch + `}}`)
		ask.Check, ask.Trusted = true, true
		out, err := e.FleetSettings().Change(t.Context(), ask)
		if refused, is := errors.AsType[*SettingsInvalid](err); is != tc.fails || is && refused.Problems[0].Path != bucketSize || !is && err != nil {
			t.Errorf("%s ends with %v, refused: %v", patch, err, tc.fails)
		}
		var of []string
		for _, w := range out.Warnings {
			if w.Path == filesSetting {
				of = append(of, w.Message)
			}
		}
		if (tc.warns != "") != (len(of) > 0) || !strings.Contains(strings.Join(of, " "), tc.warns) {
			t.Errorf("%s warns of %q, want %q", patch, of, tc.warns)
		}
	}
}

// WHERE THE COMPANY'S FILES ARE IS A PERSON'S TO SAY, whoever else may change what the whole fleet has: a check of that is refused as well, and so is all
// that a change has beside it. What is no change of it is nobody's in particular.
//
// Mutations: refuse none; let a check through; refuse the rest of the settings too, or what moves nothing; name what anybody may change.
func TestWhereTheFilesAreIsAPersonsToSay(t *testing.T) {
	t.Parallel()
	fleet, e := serversOf(t, []string{"node-a"})
	e.boot = &config.Bootstrap{}
	recordFiles(t, fleet.record, coord.ObjectBackends{In: toldEntry(t, onBroker)})
	both := fleetAsks(`{"store":{"objects":{"backend":"nats"}},"stream":{"event_retention_hours":24}}`)
	for _, check := range []bool{true, false} {
		both.Check = check
		out, err := e.FleetSettings().Change(t.Context(), both)
		refused, is := errors.AsType[*PersonOnly](err)
		if version, _, _ := fleet.kept(t); !is || len(refused.Moves) != 1 || refused.Moves[0].Path != filesSetting || len(out.Moves) > 0 || version != 0 {
			t.Errorf("by nobody in person, checked only: %v, it ends with (%+v, %v) and the record at %d", check, out, err, version)
		}
	}
	if _, err := e.FleetSettings().Change(t.Context(), fleetAsks(`{"stream":{"event_retention_hours":24}}`)); err != nil {
		t.Errorf("the rest of it ends with %v", err)
	}
	trusted := both
	trusted.Trusted = true
	if _, err := e.FleetSettings().Change(t.Context(), trusted); err != nil {
		t.Errorf("by a person it ends with %v", err)
	}
	if _, err := e.FleetSettings().Change(t.Context(), both); err != nil {
		t.Errorf("asked for once more, which moves nothing, it ends with %v", err)
	}
	if version, _, holds := fleet.kept(t); version != 2 || !strings.Contains(holds, `"backend":"nats"`) {
		t.Errorf("the record is at %d and holds %s", version, holds)
	}
}

// nowhere is a fleet that doesn't answer where the files are.
type nowhere struct{ sharedFleet }

func (nowhere) ObjectBackends(context.Context) (coord.ObjectBackends, bool, error) {
	return coord.ObjectBackends{}, false, coord.ErrUnavailable
}

// WHAT BECOMES OF THE FILES IS SAID BY WHERE THEY ARE, and by nothing where nobody can tell: then the change isn't made. One that says nothing of them
// asks nobody.
//
// Mutations: take no answer, or no record, for files on the broker; ask with every change.
func TestNobodyMovesFilesWithoutKnowingWhereTheyAre(t *testing.T) {
	t.Parallel()
	for name, unread := range map[string]bool{"no answer": true, "no record": false} {
		fleet, e := serversOf(t, []string{"node-a"})
		if e.boot = (&config.Bootstrap{}); unread {
			e.backends.Fleet = nowhere{fleet.record}
		}
		files := fleetAsks(`{"store":{"objects":{"backend":"nats"}}}`)
		files.Trusted = true
		if _, err := e.FleetSettings().Change(t.Context(), files); !errors.Is(err, ErrFleetSettingsUnread) {
			t.Errorf("%s: moving them ends with %v", name, err)
		}
		out, err := e.FleetSettings().Change(t.Context(), fleetAsks(`{"stream":{"event_retention_hours":24}}`))
		if version, _, _ := fleet.kept(t); err != nil || out.Files != "" || version != 1 {
			t.Errorf("%s: another change ends with (%+v, %v) and the record at %d", name, out, err, version)
		}
	}
}

// WHERE THE FILES ARE IS SAID ONCE, FOR ALL THE SETTINGS OF THAT, with how far they have come by the word of the node that moves them, and each of the
// settings by what the store has that new files go into. What it wrote for settings that somebody has changed since says nothing of these; and files that
// nobody says anything of are where they are to be, as soon as they are in one store.
//
// Mutations: leave out where some still are, where they go next, or what they count; take a word on earlier settings for one on these; call them there while
// one is on its way, or not there although nobody says where; have a setting that nobody gave wait; say null for an empty list.
func TestWhereTheFilesAreIsSaidWithHowFarTheyHaveCome(t *testing.T) {
	t.Parallel()
	boot, bucket := testBootstrap(t), bucketNamed("acme")
	f := newFilesFleet(&boot, onBroker)
	e := &Engine{id: "node-a", boot: &boot, backends: &Backends{Fleet: f.records, Coord: f.leases}}
	const nobody, away = "no node has taken this up yet: one that runs `data` and `workers` does", "node-c is away"
	noon := time.Date(2030, 1, 7, 12, 0, 0, 0, time.UTC)
	// says holds what is said of the files to want, and each of rows, `value is met waits`, to what is said of the setting that ends so.
	says := func(name, want string, rows map[string]string) {
		t.Helper()
		out, err := e.FleetSettings().Said(t.Context())
		if err != nil {
			t.Fatal(err)
		}
		if got := inJSON(out.Files); got != want {
			t.Errorf("%s: it is said that\n%s, want\n%s", name, got, want)
		}
		for ends, row := range rows {
			is := out.Settings["store.objects."+ends]
			if got := fmt.Sprint(inJSON(is.Value), " ", string(is.Is), " ", is.Met, " ", is.Waits); got != row || is.Looked != (f.recorded(t)) {
				t.Errorf("%s: %s is said as %q, looked at: %v; want %q", name, ends, got, is.Looked, row)
			}
		}
	}
	moved := func(is coord.FilesMove) {
		t.Helper()
		was, _, err := f.records.FilesMove(t.Context())
		if err != nil {
			t.Fatal(err)
		}
		is.Node, is.At, is.Version = "node-b", noon, was.Version
		if _, ok, err := f.records.SetFilesMove(t.Context(), is); err != nil || !ok {
			t.Fatalf("SetFilesMove = (%v, %v)", ok, err)
		}
	}
	says("before there is a record", `{"in":"","also":[],"next":"","count":null,"met":true,"since":null,"waits":"","goes_by":false,"pass":null}`,
		map[string]string{"backend": "null  true "})

	recordFiles(t, f.records, inStores(t, onBroker))
	if err := f.records.RecordStorageCount(t.Context(), coord.StorageCount{Node: "node-a", Files: 3, Bytes: 10, CountedAt: noon}); err != nil {
		t.Fatal(err)
	}
	const count = `"count":{"files":3,"bytes":10,"at":"2030-01-07T12:00:00Z"}`
	says("with nobody saying where", `{"in":"nats","also":[],"next":"",`+count+`,"met":true,"since":null,"waits":"","goes_by":false,"pass":null}`,
		map[string]string{"backend": `null "nats" true `, "s3.bucket": "null  true "})

	of := f.wants(t, &bucket)
	says("told, and nobody has looked", `{"in":"nats","also":[],"next":"",`+count+`,"met":false,"since":null,"waits":"`+nobody+`","goes_by":false,"pass":null}`,
		map[string]string{"backend": `"s3" "nats" false ` + nobody, "s3.bucket": `"acme"  false ` + nobody, "s3.prefix": "null  true "})

	next := toldEntry(t, bucket)
	version := recordFiles(t, f.records, coord.ObjectBackends{In: toldEntry(t, onBroker), Next: &next})
	moved(coord.FilesMove{Of: of, Record: version, Since: noon.Add(-time.Hour), Waits: away})
	says("with a node away", `{"in":"nats","also":[],"next":"s3:http://127.0.0.1:1/acme/",`+count+`,"met":false,"since":"2030-01-07T11:00:00Z","waits":"`+away+
		`","goes_by":false,"pass":null}`, map[string]string{"backend": `"s3" "nats" false ` + away})

	version = recordFiles(t, f.records, coord.ObjectBackends{In: next, Also: []coord.ObjectBackend{toldEntry(t, onBroker)}})
	moved(coord.FilesMove{Of: of, Record: version, Since: noon, Waits: "2 uploads are still going where the files were", GoesBy: true,
		Pass: &coord.FilesPass{Record: version, Held: coord.FilesAmount{Files: 1, Bytes: 4}, Copied: coord.FilesAmount{Files: 1, Bytes: 3},
			Lost: coord.FilesFound{Count: 1, First: []string{"ENG/plan.md"}}, Ended: noon}})
	const none = `{"count":0,"first":[]}`
	onTheWay := `{"in":"s3:http://127.0.0.1:1/acme/","also":["nats"],"next":"",` + count + `,"met":%v,"since":%s,"waits":"%s","goes_by":%v,` +
		`"pass":{"held":{"files":1,"bytes":4},"copied":{"files":1,"bytes":3},"damaged":` + none + `,"failed":` + none +
		`,"lost":{"count":1,"first":["ENG/plan.md"]},"ended":"2030-01-07T12:00:00Z"}}`
	says("on their way", fmt.Sprintf(onTheWay, false, `"2030-01-07T12:00:00Z"`, "2 uploads are still going where the files were", true),
		map[string]string{"backend": `"s3" "s3" false 2 uploads are still going where the files were`, "s3.bucket": `"acme" "acme" false 2 uploads are still ` +
			`going where the files were`, "s3.path_style": `true true false 2 uploads are still going where the files were`})

	f.wants(t, nil)
	says("on their way, and nobody says any more where to", fmt.Sprintf(onTheWay, false, "null", nobody, false),
		map[string]string{"backend": `null "s3" true `})

	version = recordFiles(t, f.records, coord.ObjectBackends{In: next})
	says("where they are, and nobody says any more", strings.Replace(fmt.Sprintf(onTheWay, true, "null", "", false), `["nats"]`, "[]", 1), nil)
	moved(coord.FilesMove{Of: f.wants(t, &bucket), Record: version, Done: true})
	says("there", `{"in":"s3:http://127.0.0.1:1/acme/","also":[],"next":"",`+count+`,"met":true,"since":null,"waits":"","goes_by":false,"pass":null}`,
		map[string]string{"backend": `"s3" "s3" true `, "s3.bucket": `"acme" "acme" true `})
}

// recorded is whether the fleet has a record of where the files are.
func (f *filesFleet) recorded(t *testing.T) bool {
	t.Helper()
	_, found, err := f.records.ObjectBackends(t.Context())
	if err != nil {
		t.Fatal(err)
	}
	return found
}

// EVERY SETTING OF WHERE THE FILES ARE IS SAID, and none of another: they count together.
//
// Mutations: leave one out; take the size of the broker's bucket for one of them.
func TestEachSettingOfWhereTheFilesAreIsSaid(t *testing.T) {
	t.Parallel()
	want := []string{"store.objects.backend", "store.objects.s3.access_key_id", "store.objects.s3.bucket", "store.objects.s3.endpoint",
		"store.objects.s3.path_style", "store.objects.s3.prefix", "store.objects.s3.region", "store.objects.s3.secret_access_key"}
	if got := slices.Sorted(slices.Values(filesPaths())); !slices.Equal(got, want) {
		t.Errorf("they are %q, want %q", got, want)
	}
}
