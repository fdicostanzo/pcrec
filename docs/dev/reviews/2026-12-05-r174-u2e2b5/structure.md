# structure: critic round r174, u2e2b5

## Findings

### STRUCTURE-1 (maintenance; CONFIRMED by reading; effort small; blast radius emit_dfa.c table emitters only, lever-only text)
`emit_edge_table` (src/gen/emit_dfa.c:14262-14284 at ed307c247) is the THIRD hand copy of one per-state table loop:
`emit_acc_table` (:4456-4470) and `emit_twin_table` (:14225-14240) have the identical body (`rep_n = r->acc_wide ? d->ncls : 1`,
`[d->n * rep_n]`, the `k % 16` line break, `" %d,"` cells, the `"\n    };\n"` close); the three differ ONLY in the element
type (acc_cell_type / r->cell_type / pcrec_tbl_type over the cells) and the cell function (acc_cell / twin -> cell_of /
acc_edge_cell). The house rule (memory "forest for the trees": propose the unified form at ~3 members; coding.md's
one-derivation discipline) says this is the moment: one `emit_state_table(c, f, name, type, cell_fn)` that also derives the
type from the same cell walk would delete two loops and the SECOND walk this subject adds (`acc_edge_cell` is called twice per
state, :14266 span pass and :14277 emit pass -- the same split `avk_type_cells` + `emit_acc_table` already have; one int
scratch array of n cells, or the type derived inside the one loop before printing, removes it). Not answer-moving; cost of
the second walk is O(n) and negligible (see PROBED-AND-HELD). Fix shape: the shared emitter taking a cell callback (or a
pre-filled `int *cells`), type = `pcrec_tbl_type(cells, n)` for value tables, `r->cell_type` for state tables.

### STRUCTURE-2 (size + compile cost, lever-only; CONFIRMED; effort small; blast radius every RESOLVE artifact with no edge-only accept)
The EDGE table is emitted unconditionally on every `f->resolves` form (emit_dfa.c:14339-14342), even when every cell equals
the scalar accept table's, and the floor-0 arm then re-records, at the same position and state, the cell the probe just
recorded. Repro: `build/pcrec-harness --harness=product --harness=product-emit --engine=dfa --features all -p rx -o sub.c
--pattern '(?<=ab{64})b*'` (SUBJECT): `rx_reverse_is_accepting` and `rx_reverse_is_accepting_at_edge` are both
`unsigned char[5910]` and cell-for-cell EQUAL (python compare of the two arrays: equal True); the edge table is 20,744 bytes of
emitted text (artifact 139,673 -> 160,618 bytes BASE->SUBJECT, +15%). Same on `(?<=ab)c+` (28 cells, equal). Compile cost
`taskset -c 7 perf stat -e instructions:u -r 5`: `(?<=ab{64})b*` 189,039,505 -> 199,079,446 (+5.3%, +-0.00%);
`(?<!x{300})c+` 91,770,969 -> 98,905,620 (+7.8%, +-0.01%; there the table is needed). A positive-only lookbehind can never
add an accept at the edge (product_resolve.rxt's own header: "positive lookbehinds never accept at the subject's edge"), so
the table and the arm's record are dead weight there. Expected: the edge table FOLDS like the accept table does
(`fold_acc` / `acc_fold`, emit_dfa.c:14327): when every edge cell equals its scalar accept cell (`pcrec_dfa_view_edge ==
accept-as-cell` for all states) emit neither the table nor the arm's record (the arm keeps its `break`). Lever-only today,
but it is the shape every default artifact inherits at (f). Not a correctness issue.

### STRUCTURE-3 (doc; CONFIRMED by grep; effort trivial; blast radius test-file headers + CLAUDE.md)
The deleted resolve floor survives in present tense in the RESOLVE test file's prose: tests/lookaround/product_resolve.rxt
lines 5-8 and 11-14 (and the generator it is produced from, product_resolve.gen.py lines 7 and 13): "walks on down to the
resolve floor (`search_from - before`)" and "(its resolve floor is never position 0)"; tests/lookaround/CLAUDE.md:46 -- a
line this subject EDITED (its tail now says "the resolve floor was deleted by lane u2e2b5") -- still opens "takes the phase
switch at `search_from` and walks to the resolve floor". Since the subject the twin walks on until it dies or reaches 0
(checkers.md (d) AS BUILT, "The floor decision ... DELETE"). Also emit_dfa.c:14286-14298's [M6-READ] rule ("each [table]
gets a block comment") is not met by the new edge table (nor by the pre-existing twin table): `emit_machine_tables` opens a
NONESSENTIAL comment for the class map, transition and accept tables but `emit_twin_table`/`emit_edge_table` emit none, so a
reader of the emitted C with comments on meets `rx_reverse_is_accepting_at_edge` undocumented. Fix: reword the three
headers/CLAUDE.md line ("walks on down until the twin dies, at most one byte below `search_from - before`, or to 0"); add the
two tables' one-line block comments (an emitted-text change: lever-only today, so no default byte moves).

## PROBED-AND-HELD

- QUOTES (a): both owner directions verified word for word in `git show 3a152f5d9:docs/dev/decisions.md` line 7594 (r163
  addendum: "If you're putting another setjmp path be sure the memory management is solid" and "I'd rather not have custom
  gotos everywhere"); line 7592 carries the second inside its longer original ("... unwrap the arenas to that point. I'd
  rather not have custom gotos everywhere"). HELD.
- NO NEW GOTO / LABEL / EXIT PATH (a): emitted C of `(?<!ab)c+`, `(?<!ab)c*\z`, `(?<![a-z]{2})\b\w+` under both levers +
  `--engine=dfa`, BASE vs SUBJECT: goto 4/4, 5/5, 4/4; labels 4/4, 5/5, 4/4; `break;` 7/7, 9/9, 7/7; setjmp 0. The full
  diff per artifact is exactly: the edge table added, the `reverse_resolve_floor` declaration removed, the arm's
  `if (reverse_floor == reverse_resolve_floor) break;` becoming `if (reverse_floor == 0) { <edge record>; break; }` (the SAME
  break, the loop's existing exit, now preceded by one MIN record), and `reverse_floor = reverse_resolve_floor;` ->
  `reverse_floor = 0;`. The switch adds no exit; by-class tail keeps its one `else` exit (emit_dfa.c:7308-7319). HELD.
- SANE (the NEW `pcrec_ctx_fail` in `emit_edge_table`, a longjmp), ASan+LSan+UBSan+arena poison: CLI under the levers,
  `--engine=dfa` and auto, on `(?<![\s\S]{2})c+`, `(?<![\s\S]{3})c*\z`, `(?<![\s\S]{2})\b\w+`: each refuses with the
  internal-error text, rc=1, no ASan/LSan/UBSan report; `(?<!ab)c+`, `(?<!x{300})c+` succeed clean (5 compiles + 2).
  IN-PROCESS (my driver `structure/inproc/ip.c` linked to plants/SANE/tree/build-asan/libpcrec.a via the internal
  `pcrec_harness_compile`, product+product_emit levers, PCREC_ENGINE_DFA, features "all"): 6 reference artifacts compiled
  first (the 5 lookbehind shapes above + `a(?:b|c)+d`), then 120 iterations of {a refusing compile, a succeeding compile
  compared byte-for-byte to its pre-refusal reference, a no-lever default compile of the refusing pattern}: refused=120,
  identical=120, bad=0, no LSan leak at exit, and ASan's live heap `__sanitizer_get_current_allocated_bytes` 414,578 at
  iteration 10 AND at iteration 120 (no per-refusal growth). LSan control: an earlier driver version leaking its own 5
  strdup's was reported (302,513 bytes), so LSan is live under the watchdog. 486 in-process compiles. HELD: the new refusal
  path's memory management is solid by the r163 frame mechanism (no code of its own at the landing).
- SAN0 over the subject's witness list (product_edge.rxt's 9 patterns) x {default, `-fno-premul-table`, `-i` (oracle `i`)},
  kit `mx.sh plant:SAN0` (ASan compiler AND ASan+UBSan matcher, exact-size malloc'd subjects, every start, _search/_match/
  find-all vs libpcre2 10.46): 27 runs, 5,923,422 cells total (per run 13,440-1,601,991), diff=0 everywhere, no compiler
  stderr, no sanitizer line; every artifact contains the edge table read (2 hits each). Subjects: alphabets abcx / bc\n /
  abc1 / ab1-space / ab\n / abc\n to maxlen 6 (8 for `\d{4}`), and a 34-line file for `(?<!x{300})c+` (lengths 1..304).
  MIN subject length 0, MAX 304. HELD.
- COMPILE COST BOUND (b): `dr_reads` (src/ir/dfa.c:3291-3297) adds one O(1) `pcrec_dfa_view_edge` (:3998-4003, a field read)
  per call; `dist_accept_reachable` visits each (state, mode) at most once (`seen[n*DR_N]`, :3280-3285), so the walk stays
  O(n * DR_N * ncls). `emit_edge_table` is two O(n) passes plus O(n*rep_n) printing (:14265-14283), the same order as
  `emit_acc_table`. No superlinear term. Measured (instructions:u, -r 5, taskset -c 7, levers + --engine=dfa):
  `(?<!x{300})c+` 91.77M -> 98.91M (+7.8%), `(?<=ab{64})b*` 189.04M -> 199.08M (+5.3%), tracking the added table text
  (+18.8 KB, +20.9 KB): linear printing, filed only as STRUCTURE-2's size point. 4 perf calls.
- TYPE CHOICE (b): `pcrec_tbl_type(span, 2)` over `{0, max cell}` matches `avk_type_cells` (emit_dfa.c:4240-4253), the
  accept table's rule for value cells; `(?<!x{300})c+` emits `static const short ..._at_edge` (cell 300), the others
  `unsigned char`. Twin keeps `r->cell_type` (state-valued). Consistent. HELD.
- Decisions as rows / side effects in predicates: the record rule rides `acc_record`'s `rec_of` row (no new if-chain);
  `emit_edge_table`'s refusal reads the value-kind row's `dist` fact; `dr_reads` and `acc_edge_cell` are pure. HELD.
  Nit only, not filed: dr_reads' new disjunct is redundant with `dr_dist_read(d, v, 0)` whenever `v->edge == 0` (the accessor
  falls back to `accept ? adist`, and UPC_PLAIN == 0), so on forward machines ("the forward edge column is 0") it re-asks the
  same question rather than contributing 0, as its comment reads.
- Stale-name grep (`resolve_floor`, `resolve_before`, `dfa_resolve_before`, `S4171`, `emit_resolve_floors`) over src/,
  tests/, docs/ (lane reports and reviews excluded as history): src hits are only the new `emit_resolve_floor` and
  emit_dfa.c:6223/7209 (accurate); checkers.md:904-934 is the (b) record under its "FLOOR SUPERSEDED" header (accurate);
  the only stale prose is STRUCTURE-3's. HELD otherwise.

## End

Budget used: about 45 compiles via the kit (27 mx + 7 SANE CLI + 7 cc + a few), 486 in-process, 4 perf stat calls.

CRITIC COMPLETE
