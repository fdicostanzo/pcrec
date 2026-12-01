# vlbrev54 report: [VLOOKBEHIND] stage 2 design rev 5.4 (review r127 vlb6 applied)

Lane vlbrev54 (opus), 2026-12-01, branch lane/vlbrev54 cut from main c47b241c7. Design text only:
no edit under src/, cli/, lib/, memfn/src/ or tests/. The deliverable is `docs/design/vlookbehind.md`
rev 5.4: a REVISION 5.4 block, inline `[r127 <ID>]` marks, and §16i.

## STATE AT HANDOFF

- DONE: every disposition in `docs/dev/reviews/2026-12-01-r127-vlb6.md`'s "Manager rulings" is
  applied to `docs/design/vlookbehind.md` and committed on lane/vlbrev54. This report is indexed
  in docs/dev/history/claude_md/docs__dev__lanes.md in the same change.
- Rulings file `docs/dev/lanes/vlbrev54_rulings.md`: empty at every re-read (start, before each
  commit, before this report). Last R-n applied: none.
- STOP RULE (a nontrivial followed-column component that does not end in a refusal): NOT
  triggered. The argument is written in §6.2.1 ("Why saturating a followed component is exact").
  Every route from a deferred lookbehind into a nontrivial component reaches no CLEAN group (by
  the invariant), and a group on a cycle cannot return without a stop, by (F1)/(F2) and the
  enclosure and on-path tests. It rests on two stated dependencies: D1, the column's edges are a
  subset of the walk's, and D2, every deferred lookbehind is walked. This is reasoning, not a run
  (OPEN QUESTIONS).
- PREMISE TEST: HOLDS. `python3 -I docs/dev/lanes/vlbrev53_evidence/ora1.py <worktree>
  '(?<=(x(?<=\2)))(b\1)y'` printed `ERR pcre2_compile failed at offset 6: length of lookbehind
  assertion is not limited` (err 125 @6), run here at c47b241c7.
- Other runs here (libpcre2 10.46 through the same ora1.py; output in
  `$PCREC_TMPDIR/scratch/vlbrev54/ora_r127.out`):
  - `(?<=(x\2(?<=c+)))(b\1)y` gives 125 @0;
  - `(?<=(?|(a)|(b+))(?1))x` gives 125 @0;
  - `(?<=(?|(a)|(b(?<=c+)))d+(?1))x` gives 125 @13;
  - `(?<=(?|(a)|(b{40000}))c{30000}(?1))x` gives "lookbehind assertion is too long" @0 (187);
  - SV14's opaque witness gives COMPILE OK.
- HEAD runs. The worktree was built once (`scripts/boxlock run --label vlbrev54-build -- nice make
  -j16 build/pcrec`, rc 0), and each pattern ran under `scripts/watchdog -s 30 -m 2g`:
  - `(?<=(x(?<=\2)))(b\1)y` gives the shape-5 sentence @6;
  - `(?<=(x\2(?<=c+)))(b\1)y` gives the unbounded sentence @8.
- COST-4(a) recount at c47b241c7: counting `pcrec_sat_add(`/`pcrec_sat_mul(` occurrences gives 6 + 1
  in `pcrec_cwmin` and 7 + 2 in `cwmax_walk` (`awk` over each function's line span in
  src/opt/mrl.c, then `grep -o | uniq -c`). `grep -n pcrec_callgraph_index src/gen/emit_vm.c` gives
  5 hits.
- OWED RUNS: none. The validation for a text lane is the pre-commit staged checks (52 passed) and
  `scripts/lanecheck`.
OWED: none

## FINDINGS APPLIED

- COST-1 + COST-2 (ruled: the shortcut): applied in §6.2.1 "The iteration".
  - A followed-column nontrivial component is saturated after Tarjan in O(|S|). Beside it is the
    argument: (1) the pattern is refused; (2) no `lo`/`hi` of a row reaching S is read; (3) `hs`
    is UNBOUNDED, its exact fixpoint. So any iteration order gives the same answer.
  - The two dependencies are stated as facts, with V1 and V3 named as each other's readers.
  - The in-component loop stays for the opaque columns only, and that term goes to K164 (PLAN).
  - "Is not known" is WITHDRAWN, and the worst case is stated as reached.
  - "Termination and cost" is updated.
  - Gate 10(b) gains a fifth family, run under watchdog.
  - V1 and V6 are updated, and so is the REVISION 5.4 block.
- SOUNDNESS-1: applied in §6.2.2 "Why at return", which now has the new witness with hand-worked
  traces both ways.
  - The new witness also replaces the old one in the §6.2.5 cell row, the gate 7 note and the
    SV21 row.
  - The old cell is kept as a plain @0 row and labelled non-discriminating.
- SOUNDNESS-2 (ruled: node key): applied.
  - "The mark" is keyed by NODE: the region root for a reference or call, the written `A_CAP` for
    inline descent.
  - The invariant reads per node, and case 1 is qualified.
  - The mark is added as a reader of the duplicate-number PLAN row, with three cells (§6.2.2,
    "The `(?|` rule"). V3 is updated.
- SOUNDNESS-3: applied as the inline-descent clause in §6.2.2 step 2, with "The mark"'s third
  bullet pointing at it.
- COST-3: applied in §6.2.2's cost bullets.
  - The whole walk is iterative.
  - Frame kinds and frame fields are stated. There is no cap, and the reason is given.
  - Gate 10(a) is the stack witness; run_compile_stack.sh's families are not.
  - V3 is updated.
- COST-4: all four parts applied in §6.2.1, §6.2.2 and V1.
  - (a) 7 sites in `pcrec_cwmin`, 16 in all, re-counted here.
  - (b) the site-list sentence.
  - (c) O(D·N + R + C), D ≤ 125.
  - (d) the index array lives in `struct CallGraph`; `pcrec_callgraph_index` and its five
    emit_vm.c callers are on V1's reader list.
- COST-5: applied in §6.2.1 "The iteration" and V1's reader list.
  - The per-column truncation direction is stated: `lo`/`minw` unsafe, `hi`/`hs`/`cwmax` safe.
  - callgraph.c's `minw` round comment is on V1's reader list, with its wrong direction quoted.
- COST-6 (NOTED/DOC): applied.
  - The sibling (`CF_BUSY`/`CF_DONE`) is named in §6.2.1's family paragraph.
  - The general form and unlocks (10)-(13), each with its trigger, are in §16f's G21 row.
- lb-budget: applied in §6.2.2. The interim is stated as ruled: refuse as today, with no new
  acceptance past libpcre2's budget. It takes side B's shape and cells, as the conservative,
  reversible default. Gate 10(a) names these as the interim's cells.
- PLAN (opaque minw → K164) and the process change (watchdog): recorded in §16i. The plan row is
  the manager's.

## OPEN QUESTIONS

- **lb-budget interim quantity (for the manager).** "Refuse as today, no new acceptance past
  libpcre2's budget" needs a cap whose quantity refuses everything err 135 refuses. Review r124's
  1500-groups × 1000-lookbehinds cell is refused at the FIRST lookbehind, while 100 lookbehinds
  compile. So neither path depth nor a per-lookbehind entry count under the CLEAN mark is that
  quantity: with the mark, per-lookbehind entries are shared, so such a cap would ACCEPT that
  cell, a new acceptance.
  - The D181 question ("what does err 135 count, per lookbehind or per pattern?") was to be asked
    only under side B, but the interim needs it now, or a stated conservative proxy.
  - Leaning: ask the pcre2-reader question before the build starts V3's cap row. Until it is
    answered, the build cannot write the interim's limits.def row honestly.
- **Readings for the build's code round (reasoning only, not run):**
  - the saturation argument's (1)-(3), especially that no reader of the followed column runs
    outside or before the judging walk's pass. `pcrec_facts_seal_e1` and `pcrec_select_engine`
    run between `pcrec_callgraph_build` and `pcrec_postresolve`; the design says the column is
    published nowhere, and the code must keep that;
  - that the describe path (`pcrec_count_groups` via the front half) still runs the judging walk
    on any pattern whose table it fills, under the manager's stop-before-select_engine choice;
  - D1 (column edges ⊆ walk edges) at the code level, including `{0}` and definition-only nodes
    and the READS restriction;
  - the node-keyed mark's equivalence to the number key without `(?|`. This is the review's
    model result (0 diffs over 23,444), not re-run here;
  - the hand-worked traces of the new SV21 witness (correct walk @6 order 3; at-entry mutant
    silent accept);
  - the frame-field list of COST-3 being complete.
- **Not added (no IDs were allowed):** a sabotage row for the shortcut itself, "saturation applied
  to an opaque column too". It would fail on SV14's opaque witness, because a TOP `minw` is
  published. Gate 10(b)'s fifth family is the shortcut's only detector (time only), and the
  design says so. The manager may want an SV id for the plant at build time.
- The register paragraph's STATUS line still says rev 5.3; rev 5.4 adds no mechanism, so it was
  left as written.

## SELF-CHECK

- Scope: only `docs/design/vlookbehind.md`, this report and the lanes history index were edited,
  all in the worktree. Scratch lives under `/var/tmp/pcrec-pcrec/scratch/vlbrev54/` (apply54.py,
  ora_r127.out, build.log). /tmp was not used. No `cd` into the worktree.
- Text only: `git -C <worktree> diff --stat c47b241c7` touches no file under src/, cli/, lib/,
  memfn/src/ or tests/.
- Cites: no docs/spec line cites and no plan.md line cites. Plan rows are cited by tag ([VLOOKBEHIND],
  K164); code is cited by file and function or comment phrase.
- Every `[r127 <ID>]` disposition in the rulings maps to a §16i row. Each of the four SV21
  readers was moved, checked by `grep -nF '(x\2(?<=c+))'`: the remaining hits are the relabelled
  @0 row and the "did not discriminate" sentences.
- Numbers: each run number above carries its command. Numbers quoted from review r127 are
  labelled "the review's". Hand-worked claims are labelled.
- Generated families: none were run by this lane (the only compiles were two single patterns
  under watchdog).
