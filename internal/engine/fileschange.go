package engine

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"slices"
	"sync"
	"time"

	"github.com/crewlet/crewlet/internal/config"
	"github.com/crewlet/crewlet/internal/coord"
	"github.com/crewlet/crewlet/internal/objstore"
	"github.com/crewlet/crewlet/internal/words"
)

// WHERE THE COMPANY'S FILES ARE, AS A SETTING OF THE WHOLE FLEET: what a change of it brings, said beforehand, and how far they have come.
//
// NOTHING IS REFUSED THAT ONLY CAN'T BE DONE YET, as for every setting of the fleet's. The files stay where they are until whatever a move
// needs is there, and what that waits for the settings say from then on. A CHECK WRITES NOTHING, in the store that it asks about either:
// whether a node may write there each says of itself once it is told of the store ([Engine.filesStatus]).

// filesCheckWait bounds all that a change asks about the files beforehand, well within what whoever asks for it waits.
const filesCheckWait = 10 * time.Second

// filesPaths is the path of each setting that says where they are.
var filesPaths = sync.OnceValue(func() (paths []string) {
	for _, s := range config.Settings() {
		if config.OfFiles(s.Path) {
			paths = append(paths, s.Path)
		}
	}
	return paths
})

// judgeFiles is what becomes of the company's files by change, in sentences, and what whoever asks for it should know beforehand, nothing for
// one that doesn't say where they are. size is how large it has the broker's own bucket be, 0 where nobody says.
func (s *FleetSettings) judgeFiles(ctx context.Context, change *config.FleetChange, size int64) (becomes string, warns []string, _ error) {
	if !slices.ContainsFunc(change.Moves, func(m config.SettingMove) bool { return config.OfFiles(m.Path) }) {
		return "", nil, nil
	}
	ctx, cancel := context.WithTimeout(ctx, filesCheckWait)
	defer cancel()
	record, found, err := s.e.backends.Fleet.ObjectBackends(ctx)
	if err == nil && !found {
		err = errors.New("the fleet has no record of where the company's files are")
	}
	var in config.StoreObjects
	if err == nil {
		in, err = storeObjectsOf(record.In)
	}
	if err != nil {
		return "", nil, fmt.Errorf("%w: %w", ErrFleetSettingsUnread, err)
	}
	wish, err := filesToldBy(change.Is)
	if err != nil {
		return "", nil, err
	}
	stays := "The company's files stay in " + filesSaid(in)
	if len(record.Also) > 0 {
		stays += ", and what is still elsewhere is copied there"
	}
	if wish == nil {
		return stays + ". Nobody says any more where they are to be.", nil, nil
	}
	to, err := storeObjectsOf(*wish)
	if err != nil {
		return "", nil, err
	}
	name, onBroker := to.Identity(), to.BackendOrDefault() == config.ObjectBackendNATS
	same := name == in.Identity()
	had := same || slices.ContainsFunc(record.Also, func(b coord.ObjectBackend) bool { return storeNamed(b) == name })
	if !onBroker {
		if why := s.e.bucketTried(ctx, to, !had); why != "" {
			warns = append(warns, why)
		}
	}
	if same {
		if stays += "."; !onBroker {
			stays += " Each node reaches it by these settings once it could open it with them, and as before until then."
		}
		return stays, warns, nil
	}
	if onBroker {
		if lacks := s.e.brokerLacks(ctx, size, true); lacks != "" {
			warns = append(warns, lacks)
		}
	}
	if !had { // Or else this node holds it already, and has said so.
		if why := s.e.cantTake(*wish); why != nil {
			warns = append(warns, why.Error())
		}
	}
	files := "The company's files"
	if count, counted, unread := askBriefly(ctx, s.e.backends.Fleet.StorageCount); unread == nil && counted {
		files += fmt.Sprintf(" (%s, %s)", words.Count(count.Files, "file", "files"), objstore.SizeAbout(count.Bytes))
	}
	return fmt.Sprintf("%s are copied into %s while the company works, and new ones go there once every node that runs can use it. Nothing is "+
		"deleted from %s, where they are now.", files, filesSaid(to), filesSaid(in)), warns, nil
}

// bucketTried is what is wrong with the bucket that to says when this node reaches for it as every node would, "" for nothing. anew is whether
// none of the company's files went there yet ([bucketUnfit]).
func (e *Engine) bucketTried(ctx context.Context, to config.StoreObjects, anew bool) string {
	bucket, _, err := toldBucket(ctx, e.boot, to, e.backends.Fleet)
	if err != nil {
		return fmt.Sprintf("this node can't use %s: %v", filesSaid(to), err)
	}
	bucket.ReadOnly = true
	client, err := openBucket(ctx, bucket, "the fleet's")
	if err != nil {
		return fmt.Sprintf("this node can't use %s: %v", filesSaid(to), err)
	}
	return bucketUnfit(ctx, client, e.filesNamed(), to, anew)
}

// FilesSaid is where the company's files are, and how far they have come to where the settings have them.
type FilesSaid struct {
	// In is the store that new ones go into, Also each other that may still hold some, and Next the one that they are to go into once every
	// node that runs has it open, "" for none: each named as a node's `objects.backend` in the fleet names it.
	In   string   `json:"in"`
	Also []string `json:"also"`
	Next string   `json:"next"`
	// Count is how many there are and what they take, as a node last counted them, null before the first time.
	Count *FilesCounted `json:"count"`
	// Met is whether each of them is where it is to be. Until then Since is when they last came any nearer, Waits what they don't go on
	// without, "" while they do, and GoesBy whether that is over by itself before long.
	Met    bool       `json:"met"`
	Since  *time.Time `json:"since"`
	Waits  string     `json:"waits"`
	GoesBy bool       `json:"goes_by"`
	// Pass is what whoever copies them has found, or found last, null before the first time.
	Pass *FilesPassSaid `json:"pass"`
}

// FilesCounted is how many files the company had at At, and the bytes that they take.
type FilesCounted struct {
	Files int       `json:"files"`
	Bytes int64     `json:"bytes"`
	At    time.Time `json:"at"`
}

// FilesPassSaid is one walk through all that the stores hold.
type FilesPassSaid struct {
	// Held is what was in the store already that they go to, and Copied what the walk copied there.
	Held   coord.FilesAmount `json:"held"`
	Copied coord.FilesAmount `json:"copied"`
	// Damaged is what no store gives back whole, Failed what couldn't be copied, which the next walk tries again, and Lost what the
	// company's records name and no store had any more.
	Damaged FilesFoundSaid `json:"damaged"`
	Failed  FilesFoundSaid `json:"failed"`
	Lost    FilesFoundSaid `json:"lost"`
	// Ended is when it was over, null while it is under way.
	Ended *time.Time `json:"ended"`
}

// FilesFoundSaid is how many files there are of a kind, and the first of them.
type FilesFoundSaid struct {
	Count int      `json:"count"`
	First []string `json:"first"`
}

// filesRead is what the settings say of the files, as it was read.
type filesRead struct {
	move    coord.FilesMove
	record  coord.ObjectBackends
	count   coord.StorageCount
	found   bool // that there is such a record
	counted bool
}

// files reads that.
func (s *FleetSettings) files(ctx context.Context) (out filesRead, err error) {
	fleet := s.e.backends.Fleet
	if out.move, _, err = fleet.FilesMove(ctx); err == nil {
		out.record, out.found, err = fleet.ObjectBackends(ctx)
	}
	if err == nil {
		out.count, out.counted, err = fleet.StorageCount(ctx)
	}
	if err != nil {
		err = fmt.Errorf("%w: %w", ErrFleetSettingsUnread, err)
	}
	return out, err
}

// said is that for whoever reads it, of a fleet that set, and given by it, says where they are to be.
func (f filesRead) said(set coord.FleetSettings, given config.FleetSettings) FilesSaid {
	out := FilesSaid{Also: []string{}, Met: f.move.Done, Waits: f.move.Waits, GoesBy: f.move.GoesBy, Since: instantOrNil(f.move.Since)}
	if f.found {
		out.In = storeNamed(f.record.In)
	}
	for _, b := range f.record.Also {
		out.Also = append(out.Also, storeNamed(b))
	}
	if f.record.Next != nil {
		out.Next = storeNamed(*f.record.Next)
	}
	if f.counted {
		out.Count = &FilesCounted{Files: f.count.Files, Bytes: f.count.Bytes, At: f.count.CountedAt}
	}
	if p := f.move.Pass; p != nil {
		found := func(of coord.FilesFound) FilesFoundSaid {
			return FilesFoundSaid{Count: of.Count, First: append([]string{}, of.First...)}
		}
		out.Pass = &FilesPassSaid{Held: p.Held, Copied: p.Copied, Damaged: found(p.Damaged), Failed: found(p.Failed), Lost: found(p.Lost),
			Ended: instantOrNil(p.Ended)}
	}
	_, told, _ := given.Files()
	switch {
	case !told && len(out.Also) == 0 && out.Next == "":
		out.Met, out.Since, out.Waits, out.GoesBy = true, nil, "", false // WHICH NEEDS NOBODY to look.
	case f.move.Of != set.Version:
		out.Met, out.Since, out.Waits, out.GoesBy = false, nil, notTakenUp+"`data` and `workers` does", false
	}
	return out
}

// settings is each setting of where the files are by its path, of which given says what somebody set, and is how far they are.
func (f filesRead) settings(given config.FleetSettings, is FilesSaid) map[string]FleetSettingSaid {
	out, values, has := map[string]FleetSettingSaid{}, given.Values(), f.has()
	for _, path := range filesPaths() {
		said := FleetSettingSaid{Value: values[path], Looked: f.found, Is: has[path], Met: is.Met || values[path] == nil}
		if !said.Met {
			said.Since, said.Waits = is.Since, is.Waits
		}
		out[path] = said
	}
	return out
}

// has is what the store that new files go into has of each of those settings.
func (f filesRead) has() map[string]json.RawMessage {
	out := map[string]json.RawMessage{}
	in, err := storeObjectsOf(f.record.In)
	if err != nil || !f.found {
		return out // Which a node of a later build wrote.
	}
	in.Backend = in.BackendOrDefault()
	text, err := json.Marshal(map[string]any{"store": map[string]any{"objects": in}})
	if err != nil {
		return out
	}
	given, err := config.ReadFleetSettings(text)
	if err != nil {
		return out
	}
	for path, value := range given.Values() {
		if raw, err := json.Marshal(value); err == nil {
			out[path] = raw
		}
	}
	return out
}
