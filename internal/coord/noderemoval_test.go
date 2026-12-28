package coord_test

import (
	"testing"
	"time"

	"github.com/crewlet/crewlet/internal/coord"
)

// A NODE IS GONE ONCE ITS REMOVAL SAYS THAT IT IS OUT, and only until it writes again: against no row, or one
// that the store took before, nothing waits for it. A row stored after it is a node running under the id.
//
// Mutation: compare the row with Since (the writer's clock), let a later row leave it gone, or call a node gone
// whose removal is under way, and what must be read by every node passes one that runs.
func TestANodeIsGoneOnceItIsOutAndUntilItWritesAgain(t *testing.T) {
	t.Parallel()
	stored := time.Date(2026, 12, 28, 10, 0, 0, 0, time.UTC)
	for _, step := range coord.RemovalSteps {
		r := coord.NodeRemoval{Node: "node-9", Step: step, StoredAt: coord.StoredOn[coord.InPositions](stored)}
		for row, gone := range map[time.Time]bool{
			{}:                          true,
			stored.Add(-time.Minute):    true,
			stored:                      true,
			stored.Add(time.Nanosecond): false,
		} {
			wrote := coord.Stored[coord.InPositions]{}
			if !row.IsZero() {
				wrote = coord.StoredOn[coord.InPositions](row)
			}
			if want := gone && step == coord.RemovalOut; r.Gone(wrote) != want {
				t.Errorf("%s, stored at %v, against a row stored at %v: gone %t, want %t", step, stored, row,
					r.Gone(wrote), want)
			}
		}
	}
}

// A REMOVED NODE DOESN'T COME BACK ONCE IT WENT, whatever starts it again, until somebody takes its removal back. One that was only told to go
// down may: it goes once the others can do without it, and one that crashes before that may be just what they lack.
//
// Mutation: keep one out that was only told to go, or whose copies are still being moved, or that was taken back; let one join that went.
func TestANodeStaysOutFromWhenItWent(t *testing.T) {
	t.Parallel()
	out := map[coord.RemovalStep]bool{coord.RemovalMoves: false, coord.RemovalStops: false, coord.RemovalLeaves: true,
		coord.RemovalOut: true, coord.RemovalReturns: false}
	for _, step := range coord.RemovalSteps {
		want, known := out[step]
		if stays := (coord.NodeRemoval{Step: step}).StaysOut(); !known || stays != want {
			t.Errorf("%s: stays out %t, want %t (known here: %t)", step, stays, want, known)
		}
	}
}
