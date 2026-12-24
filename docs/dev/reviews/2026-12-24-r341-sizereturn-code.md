# r341: sizereturn-code (code round, one critic)

SUBJECT f5fd29092 (lane/sizereturn). BASE 6cbedcd2e. One critic, every lens, nobody launched. Evidence: `kit/` and `tmp/` beside this file.

## Verdict
The second run itself is sound: right answers, nothing leaked, stale or masked. **The promise it is built on is false.** `min-size` is not the
position with the smallest emitted SOURCE, which is what the limit counts, so the default position still accepts patterns that `min-size`, `size`
and `max-speed` refuse. K244 is not closed. F1 blocks landing; F2 goes with it.

## Findings
**F1 (BLOCKER, promise) `min-size`, `size` and `max-speed` refuse what `balanced` and `speed` accept.**
Repro: `-e utf8 --features=all`, a group of 72 classes `([\p{L}\x{2190}][\p{L}\x{2191}]...[\p{L}\x{21d7}])`, 1,082 characters:
| position | min-size | size | balanced | speed | max-speed |
|---|---|---|---|---|---|
| result | refused, 1,003,923 B | refused | ships, 847,587 B | ships | refused, 1,309,528 B, after its second run failed too |
The largest class count that ships is 71 / 71 / 86 / 86 / 71: a band of 15 classes, not 7 bytes. With mixed properties it is 222 against 245.
BASE has the same split, so this is the half of K244 the fix does not reach. My stepped sweep met it unprompted in 7 of 2,333 patterns (`CAT`).
Root: rows `size-page3` and `mid-page3` of `ROWS` (src/gen/clskit.c) compare a table's OBJECT bytes; the limits count SOURCE bytes. The class table
`min-size` takes for a `\p{L}`-like set is about 2.4 KB more text per class than the one `balanced` takes.
False today: tuning.md 5.5 para 1 ("in either direction") and para 2 (its title, and "within 7 bytes"), limits.md 8.4 para 5 "the smallest dial
position", the lib/pcrec.h `tune` comment, the K244 entry ("0 now outside that switch"), and the comment on `compile_fitted`.
PROPOSED: FIX-NOW. Ask a short list of positions, `min-size` then `balanced`, skipping the one asked for, and allow it from `min-size` too. Built on
a private tree (`pl/FIX`, about 6 lines): all five positions agree on the 12 class counts I ran around the three bands; `run_tune_dial.sh` is green; the
default position never pays a third run. The other route, a class choice priced in source text, moves bytes and is a design of its own.
The note, the stamps' wording and the "twice the time" figure change with it (up to three runs at size, speed and max-speed).

**F2 (HIGH, check) section 7 cannot see F1.** Every SECOND row is a pattern only `min-size` fits; no LARGE shape has many distinct wide classes;
the corpus has none. PROPOSED: FIX-NOW: rows where only `balanced` and `speed` fit (the F1 pattern at 72 and 86) and a stepped many-class shape.

**F3 (MEDIUM, check) three plants with a real effect leave `run_tune_dial.sh` green.** PROPOSED: FIX-NOW, one row each.
| plant (src/core/compile.c) | what breaks | why it is missed |
|---|---|---|
| CALLOC: no `RUN_BROKEN` where the Job's `calloc` fails | out of memory in the second run is told as "pattern too large" (allocation 3761 of 27388) | `tune_return_nomem.c` wraps `malloc` only, 8 points |
| DRIVER1: `pcrec_compile_driver` makes one run | every `.rxt` target, `--emit-facts` and `--list-callouts` refuse again | section 7 and `tune_return.rxt` compile `--pattern` only |
| PROBE: a run that ends in the late `K`=1 probe reads as not over size | `-fno-size-term`, `(\p{L}{1,2000}) \p{Lu}` at `size` is refused | no SECOND row reaches that probe |
Red as they should be: ESEL (the stamp branch removed, 7 FAIL) and UNROLL (the second run drops `--unroll=`, 1 FAIL). A plant that lets a compound's
PART run twice stayed green too, but I found no input it changes. I ran `run_tune_dial.sh` and, for DRIVER1, the corpus file; not `make alloc` or mech.

**F4 (LOW, doc) "ahead of the four before it"** in the `size-cap-retry` text of `--list-axes` (compile.c, `axlist`): five values stand between
`declined-lookaround-dfa` and it. PROPOSED: FIX-NOW (one word).

**F5 (LOW, reader) two readers take `size-cap-retry` to mean a ladder rung.** scripts/compile_time_census.py says "the DFA drop ladder fired" and counts
the row as `drop`. The sweep in tests/codegen/run_prefilter_collapse.sh (its `collapsed-prefilter|size-cap-retry` arm) demands a collapsed prefilter or the
declined-DFA reason, so a second-run VM artifact with no prefilter would read red (read, not run). match_api.md 3.2 para 6 likewise
says the stamp identifies a dropped anchored machine. PROPOSED: DOC for the census and the spec; NOTED for the sweep.

**F6 (LOW, usability) the note names no target.** A two-target `.rxt` prints the same line twice, with nothing to say which target each is for; the other
notes have the same gap. PROPOSED: NOTED.

**F7 (cost) a compile that ends refused costs about twice BASE.** Worst of 77 refused patterns: 20.3 s against 8.0 s of CPU (1,356 classes);
a repeat gave 12.7 against 6.5, so the ratio is about 2, and 2.5 was the highest seen (single runs on a shared box). The spec's "up to three times"
covers it for two runs. PROPOSED: NOTED; restate it with F1.

## Probed and held
- **Positions:** 240 cells (pattern family x flag set, 27 flag sets) stepped around each cell's own limit: 2,333 patterns at five positions, 227 with a
  second run, 127 refused everywhere, 7 uneven, all F1. The sweep was planned at about 840 cells; I stopped it at 240, so the rest did not run.
- **Answers:** 14 second-run artifacts (words, captures, `--ucp -i`, 240 to 457 classes, unroll and entry-shape flags) against libpcre2, 3,150 subjects,
  every group compared: 0 differences. 47 subjects on one artifact ended in a give-up code and were not compared.
- **Allocation failure:** every 7th of the 27,388 allocations of a two-run compile failed in turn (3,913 trials): none masked, `out` NULL each time. Under
  ASan and LSan, 676 trials: no leak, no error. Many trials say "internal error: the memfn kit refused"; BASE does too, and known_issues.md has it.
- **Caller's structs:** on success `err` is empty and both outputs are set; on refusal `err` is the first run's and `out` is NULL. No file is left behind.
- **Other entries:** `--emit-facts` (one and two encodings), `--count-groups`, a composed `.rxt` target. Facts differ from `min-size`'s in the two stamps only.
- **Size arithmetic:** 7 bytes is right for the two stamps. Split compounds near the limit compile at every position I tried (6 shapes; SUBJECT only).
- **The test:** section 7 uses a pool of `PROCS` workers with ordered output; the whole script took 70 s of wall time at `PROCS=2` beside other load. Sized well.
- **Landing:** a trial merge with main 7dec41c1a conflicts only in tests/ci/cloud_mech_shards.tsv, which is regenerated.

## Lesson for the guide
"The smallest position" was taken from the dial's name. A fallback that rests on an ordering needs a check that measures it in the limit's own unit.

## Rulings (main, 2026-12-24)

F1 FIX-NOW. The promise is "no `--tune` position decides which patterns compile", so the second run may not rest on one position's name. The positions to ask are a declared list, in order, `min-size` then `balanced`, each skipped when it was asked for or has run, from every position, `min-size` included. The comment beside the list says why these two are enough: every cell whose size order can turn round takes one of its values at one of them. The fix lane shows that from the dial's own table, cell by cell, and a check holds it: a new cell or value that neither position takes goes red until the list is looked at. Where the cells do not support it, the list grows.
The class choice priced in object bytes is a flaw of its own (`min-size` picks the larger text): filed with K244's entry as the root, NOT fixed here, since it moves bytes; it goes to the wide-class design's revision, which sets those cells.
F2 FIX-NOW: rows where only `balanced` and `speed` fit, and a stepped shape of many distinct classes. F3 FIX-NOW, one row each, each plant shown red. F4 FIX-NOW.
F5 DOC, the census and [3.2 para 6] of match_api.md; the prefilter sweep's arm is run on one second-run artifact and corrected if it reads red.
F6 NOTED. F7 NOTED, with the figure restated for up to three runs: measured, worst CPU time named.
Also main's: tests/resource's row for `(a|b){5,30000}` now passes `--size-cap=refuse` (it compiled after the change; found by lane onecause's cloud run).
Lesson taken: a fallback that rests on an order is checked in the unit the limit counts.
