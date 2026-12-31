# r442 checks

## Findings

### CK-1 CONFIRMED (maintenance): the order of rows 1 and 2 is unguarded, plant 3 survives
src/opt/select_engine.c:1880-1881. Input `'^\b(?:a+&aa)' --features all,bool-ops -e utf8 --ucp`: subject refuses with `'&' beside a word boundary ... restrict the boundary's word set, as (?aW:\b) (pattern offset 1)`; MUT=3 with `a start anchor ... beside a word boundary ... (pattern offset 0)`. Base: the same text as the subject.

Seen by nothing: `mut 3` over the 359 `&` patterns (`-e utf8 --ucp --features all,bool-ops`) moves 2, the other is `(?>a+)(?:(?:a&a)\b|x)c`.
Fix (one row, tests/reject/run_reject_tests.sh, beside the r439 rows; run through the suite's own `reject_char_step`: OK on MUT=0, BAD on MUT=3; effort XS):
```
reject_char_step "an '&' and a start anchor beside a Unicode boundary: the '&' refusal is first" "R:'&' beside a word boundary over the Unicode word set is not supported yet; restrict the boundary's word set, as (?aW:\\b) (pattern offset 1)" '^\b(?:a+&aa)' --features all,bool-ops --ucp
```

### CK-2 CONFIRMED (maintenance, XS): the one-writer check sees one spelling of the fault
tests/core/run_core_tests.sh:1013-1018. Six second writers, each put after `pcrec_finisher_settle(&cx);` in a copy of compile.c, leave it green: `fit.search |= X`; `fit.chosen =` with the value on the next line; `fit.by[1] = NULL`; `&fit.search` through a pointer; `memcpy(&cx.job->fit, ...)`; `cx.job->fit = (EngineFit){ 0 }`. The third matters most: `by[]` decides the walk (`pcrec_finisher_walks`) and the strike, and internal.h's comment says "all four are written by its `finisher_set` alone", but only two of the four are held. BASE had no check.
Replacement, checked: green on the subject tree, red on all six (checks/fw/row.sh):
```
fw="$(cd "$ROOT_DIR/src" && { grep -rnE '(\.|->)[[:space:]]*(chosen|search|by\[[^]]*\])\)?[[:space:]]*(/\*[^*]*\*/)?[[:space:]]*([-+*/%|&^]|<<|>>)?=([^=]|$)|(\.|->)(chosen|search)(\+\+|--)|&[A-Za-z_>.()-]*(\.|->)(chosen|search)\b' .
      grep -rnE 'job->fit = |^[[:space:]]*\*[a-z_]+ = \(EngineFit\)|mem(cpy|move|set)\([^;]*\bfit\b' .; } | grep -v '^\./core/ksrc\.c:[0-9]*: *p\.chosen = ' | sed 's/:[0-9]*: */: /' | LC_ALL=C sort)"
[ "$fw" = "./opt/select_engine.c: cx->job->fit = fit;
./opt/select_engine.c: cx->job->fit = fit;
./opt/select_engine.c: else                    fit->chosen = row->finishes;
./opt/select_engine.c: fit->by[entry == FE_SEARCH] = row;
./opt/select_engine.c: if (entry == FE_SEARCH) fit->search = row->finishes;
./opt/select_engine.c: memset(&fit, 0, sizeof fit);" ] &&
```
(the `ok`/`bad` line stays). A smaller form: add `by\[[^]]*\]` and `|=`/line end to today's pattern.

### CK-3 CONFIRMED (maintenance, XS): S6012's reach probe cannot tell that the pattern reaches the row
tests/mech/sabotages/S6012_empty_row_deleted.sh, SAB_REACH greps `^#define RX_DFA_SCAN`, and answers REACH-NEVER-MATCHES. That stamp is on `(a)b` ("cover") and on `abc` too, so a witness that stopped being a never-match would still read reached. Fix: grep `'^#define RX_DFA_SCAN "empty"'` (what `(a)\b(b)` prints on the clean tree).

### CK-4 CONFIRMED (maintenance, XS): `ir_needs_vm`'s second half is dead
src/opt/select_engine.c:649, `|| pcrec_capv_tracked(...)`, added by this diff. Table order: `groups` takes every tracked verdict with no `node_why`; with a `node_why`, a node-derived row fired, and such a row fires only where its mask lacks the DFA (`captures` is not node-derived), so `!fin_hosted(q)` holds already. MUT=42 survives and no input can show it. Drop the half, or say it is the text's own statement.

### CK-5 CONFIRMED (doc, XS each): sentences that still mean the old thing, or are not true
- src/core/internal.h:5602-5604 "excludes ENGM_DFA from the very fixpoint `forces_captures`/`forces_registry` already drive": the twin of compile.c:4298. `forces_captures` excludes nothing now, and there is no fixpoint. Fix both.
- src/opt/select_engine.c:28-30 "WHAT FORCES THE VM TODAY ... TWO rows: capturing group with captures REQUESTED, and `\K`": the captures row no longer forces (its own new comment: "THE ROW DOES NOT VOTE"). In BASE it was already short of rows.
- src/opt/select_engine.c, the `dfa_overflow` row's comment (edited by the diff): "`node_derived` is `false`: it is never actually read ... `refuse_dfa`, the reader". The analysis loop reads it on that very retry (`node_fired`), and `fit.dfa_over_limit` comes from it. The reason was already wrong in BASE.
- tests/core/run_core_tests.sh:890-891: "These rows cover the first two readers". After the rewording the first two are `--emit-ir` and `finisher_rows[]`; the rows cover `--emit-ir` and `--engine=dfa`'s refusal, the third.
- tests/assertions/run_kreset_diff.sh:30-32 and :525 "that branch of the override", "second override branch": there is no override; it is `refuse_dfa`'s second text. tests/codegen/run_trie_identity.sh:157 "captures-first override", the same word.
- S5602's header "is split, and the search writes no place for it": the plant (MUT=21) gives "internal error: finisher row 'split' leaves the groups unwritten", a refused compile. Still detected.

### CK-6 SUSPECTED (maintenance, by reading): a row that writes the groups in the scan itself is not "a row and its `when`"
Settled by writing such a row. It needs, beside a fourth `FILL_*`: (1) `fill_serves`, which allows one fill per verdict (MOVING: the walk only); (2) the success writer: `group_fill_rows[]`' `per-group` and `emit_fixed_group_fill` (emit_dfa.c:2207, :2271) never read `fills`; they go by the verdict and by whether `job->finish` exists, and stop with "group N moves and the artifact has no walk to find it"; (3) if it is for match-here with captures by default, its `when` cannot ask about the prefilter (`fit->prefilter` is false and `pflw` NULL until match-here is answered), and a match-here-only row cannot be struck (`pcrec_finisher_strike` reads `by[1]`). All are refusals or internal errors, never a wrong artifact. No code now (D77); the design's G3 should say that its "0 edits" is for a row with an existing `fills`.

### CK-7 NOTED (maintenance): emit_vm.c:14509 is reached by no pattern
`if (job->finish) pcrec_emit_finish(...)`: a finish exists only under `group-step`, which is asked for both entries, so the artifact is the DFA's. The design says so (section 5); the code comment does not. No test can hold the line before T3; T3 must bring one.

## PROBED-AND-HELD

### The surviving plants: twelve are equivalent, by the code
Also run: 12 survivors (10 24 26 28 30 32 37 39 40 42 44 50) against the unplanted compiler, C + messages compared, over 359 `&` patterns (all,bool-ops, utf8 --ucp), 1,726 (utf8 --ucp), 1,847 (default), 1,036 (--engine=dfa), 1,036 (--engine=vm -fprefilter): 0 moved. 33 never-match spellings x 14 option sets: 0 moved.
- 10 (`empty` above `vm-asked`): under --engine=vm a prefilter exists only by -fprefilter (`would_prefilter` needs engine != VM; `forced-on` is the one PFV_ON row), and `fin_empty` excludes that flag. The design says so too.
- 24 (`split` above `no-groups`): FIXED against NONE/DEAD, disjoint. By the same column `no-groups`/`addition`, `addition`/`group-step` and `group-step`/`split` are free too.
- 26 (`dfa-refused` above `split`): under --engine=dfa match-here was answered by rows 5 to 7 or refused; the search meets the same row of those before either.
- 28 (`fill_serves` always true): a guard; each DFA row's `when` fixes the verdict its fill serves. It is live as a guard: plant 21 is stopped by it.
- 30 (settle leaves `prefilter`): each reader left after the settle asks `chosen`/the VM route first, or `chosen == DFA || prefilter`; only the CANDPATH trace line differs.
- 32 (`t < by` dropped): the one built row needs `prefilter`, true only where match-here is row `vm` and the search `split` or `vm`, all below `empty`. Needed again with a second built row.
- 37 (`fit.why` kept on a DFA artifact): every reader of `fit.why` is in emit_vm.c.
- 39, 40 (one half of `pcrec_finisher_walks`): `group-step` is asked for both entries with the same inputs. T3's row needs the `by[1]` half.
- 42: CK-4. 44 (DEAD counted as fired): that exit's `why` is NULL, and the row is not node-derived, so nothing is recorded.
- 50 (`split` for both entries): at match-here `fit->prefilter` is still false.
34, 55 are seen by `finish` only, 45 by `vmfree` only. 3 is not equivalent: CK-1.
`split` without its prefilter conjunct (no plant number; built apart): `-fno-prefilter '(a)b'` crashes (exit 139); split_cases.tsv's `c3-prefilter` rows compile that input, so vmfree should go red (not run).

### Sabotage rows
- All 263 rows anchored in select_engine.c, compile.c, mark_finish.c, internal.h: anchor count matches on the subject, 0 bad.
- S5601 (plant 20): vmfree red, 13 checks.
- S5605 (plant 5): vmfree is red on exactly one check, `c5-asked-vm --engine=vm -fprefilter (a)b`, its header's fault. (The plant also makes `--engine=vm abc` an internal error, which vmfree does not ask.)
- S5602 (plant 21): vmfree red, 13 checks, `c2-fixed` among them. S5607 (45): vmfree red, 3. S5601, S5604 (20, 19): the witness compile stops at "a search with no VM behind it runs a scan that accepts more than the pattern". S5600 (17) and S6011 (43): the witness's stamp moves as the header says.
- S5606, S5988, S5918, S5953, S5445, S40, S6013: read, plant and header agree; suites not re-run by me.
### The table
- Nothing else decides who finishes: every `ENGM_`/`engine`/`caps_verdict`/`product.dfa` site in src/ read; the rest ask who finishes, or refuse a flag (`prefilter_decision`). Who fills: CK-6.
- Old names (`split_open`, `split_denied`, `dfa_but_captures`, `span_refuse`, `island_refuse`, `fit.engines`): 0 hits in src, cli, lib, tests, docs/spec, docs/guide, docs/summary; what remains is design and history, architecture.md row 62 naming them as deleted. (docs/design/wide_class_arch.md, accepted and not built, still sends its builder to `EngineFit.engines`; the field is `hosts` now.)
- The offset row: plant 36 red in reject.

## End
CRITIC COMPLETE
