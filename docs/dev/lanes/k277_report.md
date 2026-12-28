# Lane k277: a counted run's own start was dropped beside a pending lookbehind (K277)

2026-12-28, opus, branch lane/k277 from f786513c0 (main).

## Cause
Not the scan-edge pass: it merges the right states. The fault is in the code written for its edge, `emit_scan_edge`
(src/gen/emit_dfa.c), and hunt3's one-line reading of it (`hunt3_evidence/k277_cause.diff`) is the same.

`(?:(?<=aaa)|)a{1,4}$` on `aaaaa`, the backward walk from 5, by the uncollapsed tables (`-fno-scan-edge`; "3 right" = the
state accepts for a start three bytes to the right, the lookbehind's `aaa` having now been read):

| position | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|
| state (table offset) | 4 | 8 | 14 | 22 | 30 |
| accepts a start at | 4 | 3 | 2 | **1** | 0 + 3 = 3 |

The answer is the least, 1. The pass makes one edge of {14, 22}, landing on 30. When the edge's bound was reached the
emitted block recorded the landing's accept and left out the run's own whenever the landing accepted at all
(`if (acc && !facc)`): "Emitting the run's line only when the fall-through does not already cover it". That holds where the
last record wins. On a reverse walk over a lookbehind the LEAST `position + distance` wins, and the landing's was 3. So 1
was never recorded, and the 2 left came from the probe at the edge's entry.

`-fno-rev-end` is the same fault, not a second one: that loop reads the end through a view, has no probe at the edge's entry,
and so loses 2 as well and answers 3. The one change cures both.

**When it came in.** The line is from the scan edge's first step (72dc378c3) and was right then. The least-start record came
later, reachable only under the lever `--harness=product`. Commit a5d3b4417 (2026-12-13, U3 step 4a: long lookbehinds go to the DFA by
default) made it the default. Built in fresh copies, the pattern read back from each artifact, both witnesses:

| build | default | `--harness=product` |
|---|---|---|
| v0.2.0-beta | right | no such switch |
| 62b7c44ab~1, 62b7c44ab | right | right |
| a5d3b4417~1 | right | **wrong** |
| a5d3b4417 | **wrong** | **wrong** |

So the step relied on the lever's own tests, and those had no lookbehind that may be left out before a run.

## Fix
`acc_next_covers(form, v, next)` beside the three record rules: does a record of `next` one step further on leave nothing for `v`
to add? Last-wins: yes if `next` accepts. Least-start: only if its distance is at most one more. `emit_scan_edge` asks it. The scan-edge
header's precondition (4) now says that the record rule decides, not the two accept bits. No abi bump (D207), no spec change.

## The class: what treats several states or positions as one, on a machine with a checker
| pass | where | the fact it uses | verdict |
|---|---|---|---|
| state interning | dfa.c `intern`, `view_same` | same threads, accept, distance, edge accept, phase | holds |
| minimization | minimize.c, `pcrec_dview_accept_cmp`; the twin as a label | the same accept output; twins equivalent | holds |
| scan edge: members | scanedge.c `same_shape` | same exit, set, accept WITH distance, end view, twin | holds (S888, S4003) |
| scan edge: landing | scanedge.c `member_ok(F)` | the landing's accept does not depend on place; it may differ from the run's | holds |
| **scan edge: the run's record left out** | **emit_dfa.c `emit_scan_edge`** | **"the landing accepts" stood for "its record covers"** | **BROKEN, both witnesses; fixed** |
| scan edge: stop inside the run | `emit_scan_edge`, else arm | the last place passed has the least start, one distance along the run | holds |
| scan edge: unbounded | `emit_scan_edge`, span < 0 | one state, so one distance | holds |
| scan edge: heads reached by a view, a twin or a reseed | scanedge.c (6), (8), `in_degrees` | the head is never stepped from unseen | holds (S4132, S4488) |
| stay skips, both walks | emit_dfa.c `dir_fwd_skip`, `dir_rev_skip` | one state; records the last place, the least start | holds |
| the switch to the twin at the search start | `emit_resolve_switch` | records before switching; members share a twin | holds |
| accept tables folded; edge table folded into accept | `fold_acc`, `fold_edge` | cells compared as values, distance included | holds |
| forward walks with a distance (lookaheads) | `acc_record`, KEEP | the later accept has priority, whatever its distance | holds; the landing covers (the `(?!a)` rows of the test file) |
| start-pinned search | `start_pinned_applies` | the start state's accept is the same everywhere, distance included | holds |
| character-step machines | scanedge, minimization | decline on them | not reachable |

"holds" is by reading the compare each one makes, and by the sweep. One place is broken, so S5849 is not used.

### Every read of an accept as yes or no (ruling R-1 b)
Found by grep over src. "Probed" = `k277_evidence/yesno_reads.diff` puts a stop at the read for an accept that carries a distance, and
`yesno_reads.py` compiles 7,303 committed and 19,997 generated patterns (seed 2, other than the sweep's) in five settings with it. **Stops: 0.**

| read | what a dropped distance would do | shown by |
|---|---|---|
| `emit_scan_edge`, the run's record | K277 | the witnesses, S5848 |
| `start_pinned_applies`, start state and seeds | a wrong start | probed: reached by 2,502 compiles, seeds by 33 |
| `emit_rev_end_one_seed`, `zero_at_n` | an empty match at the end where none is | probed: 1,681. The seed has read no byte, so nothing can lie behind it |
| `isl_tables` (character-step machines) | a wrong start or end | probed: 29 |
| known.c, the whole-cover walk: the states it stops and ends on | a wrong end | probed: stop 27,009, end 8,702, end view 137 |
| known.c, its liveness | a byte set too wide | the machine can hold a distance in a state no run reaches (1,316 compiles do). A state live only for that would end the walk on it, and no walk does (row above) |
| `start_acc`, `state_acc_any`; `reseed_cell_accepts`; `dir_fwd_skip`, `dir_rev_skip` | nothing: "accepts at all" is the question, and what is recorded is the value | reading |
| dfamemo.c (a checker's own machine); the state legend | nothing: no distance there; a comment | reading |
| `acc_of` in scanedge.c | nothing: used only after `same_shape` compared the distances | reading, S888 |

Forward walks: the later accept wins whatever its distance, so "the next one accepts" is the right question there and `acc_next_covers` keeps it.

## The sweep
`tests/lookaround/k277_run_sweep.py` (opt-in): 60,000 generated patterns (seed 1), lookarounds of 1 to 5 characters, required or
optional, before, after, between and around counted runs; `$ \z \Z \b \B`; default, `-fno-rev-end`, `--engine=vm`; 9,000 or so searches each,
all texts over two letters to length 9.

| | patterns wrong | default | -fno-rev-end | vm |
|---|---|---|---|---|
| before | 87 | 87 | 49 | 0 |
| after | 0 | 0 | 0 | 0 |

The "before" run counted 96 / 96 / 50 / 9: nine patterns were libpcre2's fault, not ours. Eight are U30 (auto-possession before a possessive
group), so the sweep now asks with it off. The ninth is libpcre2's JIT alone, under UTF with UCP:
`(?:(?!abaa[ab])a|)(?:ab){2}\w{2,3}$` on `ababaa` has no match there, 0..6 by its interpreter, by its byte mode and by pcrec.
The sweep now lets the interpreter decide. **For main: that JIT fault has no U entry**; not looked for upstream, no other version tried.

## Tests
`tests/lookaround/lookbehind_run_start.rxt` (spec beside it, libpcre2 10.46): both witnesses and 18 relatives in both encodings, the sweep's 85
finds, two U30 patterns, the JIT one, and hunt3's 21 patterns. 968 cases: 272 fail on the old build, 0 on the new. Row S5848 (the fix undone).

## What moves
`k277_evidence/movers.py`: 7,303 distinct patterns, five settings each. 111 move, all in the new file; **0 of the patterns committed before**.
That is why no test saw it. They must move: each has a run whose landing accepts for a lookbehind two or more bytes to the right. The cost is one
compare and at most one store each time a run reaches its bound; no shipped pattern gets slower.

## STATE AT HANDOFF
Rulings applied: R-1 to R-4 (last read R-4). R-1 (a): hunt3's cause and mine are one, and its trial condition is the same test as
`acc_next_covers`; (b) the second table; (c) the helper. R-2: hunt3's patterns are in the suite. The load window: no check failed on a limit in it.
R-4: **nothing was dispatched to the cloud.** Not run, for main's combined run: test, recidentity, asan, axes, mech (whole).
FILEPIN and ABASEPIN are `db51f44c2`, the lane's one src commit; main re-pins them on the stack. Only `recidentity` checks them.
Local, logs in `/var/tmp/pcrec-pcrec/scratch/k277/`: strict, codegen, lookaround, rxtsource, startset,
plan-lint, spec-history, doc-lint, claudemd-size rc 0; the new file 968 of 968; compound admitted population green; S5848 DETECTED (272 fail / 696 pass).
The `--engine=dfa` axis ran on the file before hunt3's patterns came in (0 mismatches, 0 undocumented refusals, 8 documented).
`regen_pins.py --note k277` lost 0. The pcre2-only guard of test-lookaround went 242 to 244 for two of hunt3's blocks python cannot judge.
`summary_lint.py --drift` names 5 summaries, none through this lane's files.
No borrowed copy stands.
