# Lane beta011: the patch release 0.1.1-beta

Branch `lane/beta011`, cut from the tag `v0.1.0-beta` (c9305c24d). Never merged
into main. No tag, no release and no push was made.

## Summary

A generated matcher of 0.1.0-beta stepped from the dead state, and read
outside its tables, when a bounded run was filled and its fall-through was
dead (`a{0,3}[^a]?` searching `aaaaa`). The scan edge now leaves the walk
there. No other artifact of the corpus moves, apart from the version text.

## What was built

- `src/gen/emit_dfa.c`, `emit_scan_edge`: a dead fall-through emits the loop's
  own `break;` after the run's accept is recorded. The dead value is never
  stored. `src/opt/scanedge.c`: one comment.
- `tests/assertions/dead_edge.rxt` (87 blocks, 355 cells) and
  `tests/utf8/dead_edge.rxt` (3 blocks, 18 cells): main's 90 patterns. Its 12
  find-all count rows (`mg`) are dropped, because this harness has no such row.
  The UTF-8 blocks have their own file because `verify_pcre2.py` has no UTF
  mode. The corpus census pins in `tests/rxtsource/run_rxtsource_tests.sh`
  moved by +2 files, +90 blocks, +373 lines.
- `PCREC_VERSION` 0.1.1-beta and the texts that state the current version;
  a CHANGELOG section; the release text draft, `beta011_release_text.md`.

### The writers of the walk's state in this tree

Read from `src/gen/emit_dfa.c`. All three walks (forward, reverse, match at a
position) share one loop, `emit_scan_loop`.

| writer | can it store the dead state and step from it? |
|---|---|
| the scan edge (`emit_scan_edge`) | YES, and it did: this fix |
| the table step (both loop tails) | no: the loop's dead test is the next statement |
| the view copy and `view_take` | no: the copy follows a live state, and the take is behind `view_live`; it writes the view variable, not the state |
| the constant entry | no: it is the start state, live in every walk measured |
| the seeded entry | nothing in the emitted text stops it, so it rests on the seed table holding no dead cell; none was found (below) |
| the offset skip's reseed | the same table, so the same answer |
| the attempt engine's jumps | no: a dead target is a label that ends the attempt |

The seeded entry is where K176 and K185 were on main. A scratch compiler that
reports a dead start or seed cell at every walk's entry saw none in 26,367
walks of the corpus (3,165 patterns, six option sets) and none in 28,421 walks
of 11,693 random assertion-heavy patterns under `--engine=dfa`. The random
sweep below would also report any read at the dead state, from any writer. So
no second writer is reported. This is measured, not proved, and no guard was
added.

## Checks run

- Corpus compare, tag against fix, 3,252 patterns under six option sets
  (default modules; all modules; `--engine=dfa`; no pre-multiplied table;
  utf8; comments on). An artifact moves if and only if the tag's text stores
  the dead state. None of the 3,165 older patterns moves; every mover is a
  pattern of the new corpus file, and each moved line is the store becoming
  the `break`.
- New corpus: 43 of 373 cells fail on the tag in a plain build, 0 on the fix.
  All 373 expectations were checked again against libpcre2 10.46.
- `make ubsan`'s and `make asan`'s flags, compiler and generated code, over
  the two new files: 373 passed, 0 failed, each (rc 0).
- `deadcheck.py`: tag 17 patterns with a bad read, fix 0, main 0; answers
  unlike main 0. `plain.py`: tag crashes on 4 of 5 patterns, fix 0; wrong 0.
- Random sweep, main's `edge_sweep.py` adapted in scratch (no iterator, this
  tree's options), seed 11: 6,000 patterns, 4,983 compared with libpcre2 under
  both sanitizers, 77 hold a dead-ending edge, 42 of them filled, 0 findings.
  Not compared: 937 refused, 80 over a 10 s compile limit. On the tag, 400
  patterns of seed 1 give 6 findings (6 of 6 filled).
- `make strict`: rc 0. Sabotage anchors: all 286 resolve.
- `make test`, 3 processes, on the clean commit afbae4d31: rc 0, 41 of 41
  sections, 2,644 s. The first run, on 89345fd23, was red in `test-lookaround`
  alone, and by this lane's own file: `features all` cannot take a module added
  after it, and that sweep's populations are pinned. Commit three names the
  modules and moves the pins. No failure had to be compared with the tag.

## STATE AT HANDOFF

`make test` writes `docs/dev/artifact_size_log.tsv` in this tree; it was put
back both times and is not committed.

OPEN, for main to rule:

1. The abi number. It is still 28. This tree's D76, read by the letter, asks
   for 29 (any emitted byte that moves). No interface, layout or stamp moves,
   so the recommendation is 28.
2. The opt-in gate `tests/codegen/run_recursion_identity.sh` (not in
   `make test`). Its whole-file half is red on this branch at its pin a70982c9:
   2,622 call-free patterns differ. The version text in line 1 alone moves
   every artifact; the differences were not split further. On the tag the gate
   printed no failure before a 290 s limit; neither run finished. A re-pin to
   this branch needs a script change too, because the gate calls its pinned
   compiler with the old `-- PATTERN` form, which this tree's command line
   refuses.
3. This report's path. A hook refused the Write tool there (old 66 KB
   CLAUDE.md), so the report is in scratch until main says how to file it.

Not done: main's `scripts/lanecheck` was not run (this tree has no such script,
and the report is not committed). No cloud run: this tree's CI starts only on
main or a pull request. Leftover: the generated-code axes ran over the two new
files only, not the whole `make ubsan` and `make asan` suites.

## Rulings (main, 2026-12-23)

1. abi stays 28 (R-1): 29 is taken on main by the 2026-09-22 batch, 0.2.0-beta changed its version text with no abi event, and no interface moves.
2. The recursion-identity gate is left as it is: opt-in, and red on this branch by the version line; R-1's re-pin is withdrawn. The compare in "Checks run" does its work here.
3. This report and the release text are filed on main, not on the branch, which will be published. The branch ends at 6f1ce316a.
4. Accepted: main rebuilt 6f1ce316a from an export; deadcheck.py 0 of 90 patterns with a bad read, plain.py 0 crashes, 0 answers unlike main's.
