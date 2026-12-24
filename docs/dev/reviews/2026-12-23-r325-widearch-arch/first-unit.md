# r325 widearch: first-unit critic

## Read

COMMON.md, the note (whole), D227, kit/anchors.tsv; select_engine.c, compile.c, nfa.c, dfa.c island sites.

## Findings

VERDICT: RM-1 and RM-2 as worded ARE answer-identical and separable (prototype, below). Two of their sentences would
put a reader or the question in the wrong place, and that stays silent until the feature lands (FU-1, FU-2). The
claim that the feature then "adds only rows" is not yet true (FU-5).
Line numbers are tree/. Prototype diff: first-unit/proto.diff. Variant B edits: first-unit/editB.py.

### FU-1 (CONFIRMED; answer of a diagnostic; effort S; blast: `--emit-ir` on every pattern the feature moves)
RM-1 assigns `irr_island` to the FORM half. Its question is the other half. `ir_refusals[]` row 1 (compile.c:2600-2630)
says "which the VM cannot read yet", advises `(?aW)`, and its comment says it comes first "since --engine=vm is refused
on that route". That is "no VM can host this". This is RM-1's own hazard ("a reader left on the wrong half is silent
until the feature lands"), committed by the note.
- Run: a toy `preferred` row on the prototype, `--emit-ir -e utf8 --features all --pattern '\p{L}+'`: "compiles to the
  character-stepped DFA because it has a word boundary over the Unicode word set, which the VM cannot read yet" (false).
  Today's compiler: "compiles to the DFA engine because it promises no capture slots and nothing in it needs the VM.
  Pass --engine=vm" (true, and still true after the feature).
- Consequence: S17's "`ir_refusals[]` needs its own row" and design item 8's "today's text is false" follow from the
  misassignment. On the VM half, `preferred` falls through to `irr_none`, whose reason and advice stay true.
- Variant B (reads the VM half) is identical to today on its sweep.
- Fix: RM-1 lists `irr_island` under the VM exclusion; the driver is the form's only reader.

### FU-2 (CONFIRMED; design; effort S; blast: `--engine=vm` with `-fprefilter`)
RM-2 asks the table "once, after the engine mask is final"; "Who answers for each limit" says `--engine=vm` is known
"after all `analyses[]` rows are ANDed" and that "the DFA must already be possible" covers it. `--engine=vm` is never in
the mask: it is applied later, in the `switch (cx->opt->engine)` that sets `fit.chosen`, after `fit.engines = mask`
(select_engine.c:1795). For `\p{L}+ --engine=vm` the mask still holds the DFA.
- Run: the toy row asked at the note's place, with the note's condition (mask holds the DFA), `--engine=vm -fprefilter
  '\p{L}+'`: a VM artifact stamped `RX_DFA_SCAN "char-step"` (54,190 bytes); today the same command gives a VM with a
  byte pre-filter, "unanchored" (571,573 bytes). That is the pre-filter the open question `hybrid-prefilter` leaves alone.
  I did not test that artifact's answers.
- The note's general form ("Given that the DFA runs this pattern") is right; its place is not. `forced` hides the
  difference today because `island_refuse` refuses `--engine=vm` first.
- Fix: ask the table after `fit.chosen` is set, with `chosen == DFA` as input. `island_refuse` stays before the
  `mask == 0` internal error: a start anchor or a product gives mask 0, so moving it turns named refusals into that error.

### FU-3 (CONFIRMED; design/maintenance; effort S; blast: the [SEL-1] ladder rows)
RM-1's second fact already has a home: `EngineFit.engines` ("ENGM_* mask: which engines CAN compile this",
internal.h:3867), written at select_engine.c:1795. Grep `fit\.engines|\.engines\b|->engines\b` over src, cli: that write
is its only use for `EngineFit`; every other hit is a registry row's own `engines`. A new `Ctx` field is a second home, and leaves
`fit_sel1_eligible` (compile.c:1632-1637) with two terms for one question (`!island_route && !span`: `forces_span`
excludes the VM through the same mask).
- Variant B replaces both terms by `engines & ENGM_VM`: identical over 283 rows, including both state-cap refusals
  under auto and dfa and an `&` over the state cap (`.*&.*a.{15}`).
- One thing to state: the field is zero until selection finishes, so a failure before it reads "no VM"; the reader must
  also test `cx->job`, as `fit_decline_dfa_applies` does.
- Fix: RM-1 adds ONE field, the form; the VM exclusion is `!(fit.engines & ENGM_VM)`, and the `span` term is deleted.
  S5086 then needs a new edit, since it deletes that term.

### FU-4 (SUSPECTED, by reading; design; effort S; blast: [UCP] U4)
RM-2's `forced` row "reads that record [the engine row's result] and does not ask again". The result is an engine mask
(`IslandVerdict`), so the form is still inferred from an engine verdict, one step later: the thing RM-2 says it deletes.
"Planned rows shown to fit" says that at U4 "`forced` loses its VM exclusion and only RM-1's second fact changes". Not
so as worded: once the VM reads the set the engine row excludes nothing, its record reads "both engines", and `forced`
stops firing though the set still has no byte form. Would confirm: the U4 edit on the prototype.
- Fix: record the FACT (the node `pcrec_island_needed` found, nfa.c:1411); the engine row and `forced` both read it.

### FU-5 (CONFIRMED by reading; design; effort S-M; blast: the size claimed for the feature)
"The feature is then one preferred row in that table, plus one internal key" is not what the note's own map lists:
S4 `island_ascii_only` is WIDEN, S10 is a new fact, S3 is WIDEN. RM-2 also calls `island_excls[]` "the one list of what
the form cannot take". It is not one yet:
- `&` is not in it (`span_refusals[]` row `island`, select_engine.c:746, and dfa.c:4138), so my toy row had to test
  `cx->span` by hand;
- its walk is inside `forces_island` (select_engine.c:480-491), behind the "is it needed" test, and its last row is an
  ANSWER for the forced case (mask DFA, the word-boundary text), so a second reader cannot call it as it stands.
- Fix: RM-2 also splits out one accessor, "the first exclusion that applies, or none" (no mover). The note says
  plainly that S4 and S10 are feature work and not rows.

### FU-6 (CONFIRMED; maintenance; effort S; blast: checks that go stale or are never looked at)
The `Binds` lists. By location (anchor_map.py on the whole tree against the prototype) exactly THREE rows go stale:
S5086 (named by RM-1), S4022 and S4428 (named nowhere). The last two anchor on the text of `analyses[]` rows, which
a new column edits; leaving the new cell out instead draws -Wextra's missing-field-initializers warning, which
`make strict` makes an error.
- RM-1 names tests/codegen/run_ir_listing.sh. It binds nothing here: its "islands" are the VM's alternation islands,
  and `aW|UCP|--ucp` has 0 hits in it. The real pin of `irr_island` is tests/core/run_core_tests.sh:837 (row "F3"),
  which is not in "tests/core's exclusion rows" (651-680).
- RM-1's S3802 anchors in nfa.c's builder (line 1372), which RM-1 does not touch. S3032 anchors at the driver, S5086
  at the ladder.
- RM-2 omits S3896 (same line as S4006); S40, S4530 (inside `pcrec_select_engine`; they survive the prototype);
  tests/core/first_row_check.py (it reads every `PCREC_FIRST_ROW` table and wants the last row's test to be
  `return true;`); tests/core/decline_refusal_check.c (its six "island" rows); run_axes.sh:606-626 (the refusal texts).

### FU-7 (CONFIRMED; maintenance; effort S; blast: the feature's re-aim list)
Design item 10's 13 sabotages. Twelve do concern this route. S4538 does not: it anchors in the shared DFA success
writer (`PCREC_SUCC_GUARD_FILL`, emit_dfa.c), and its witness is `(x){0}(?:|a)`. Missing by location on sites the
note's own map says the feature edits: S4954, S5104, S5105 (`sr_island`, S3); S4022, S4428 (`analyses[]`); S40 (the line
"auto: prefer the DFA", which D134's measured row, S5, would change); S4390 (`fit_decline_dfa_applies`); and the
`fit_rungs[]` rows beside the new ladder row: S4425 to S4427, S4429, S4431 to S4434, S4441, S4442 sit on
`decline-product`, the row S6 copies.
- Fix: replace the hand list by the anchor_map.py command over the site map's functions.

### FU-8 (CONFIRMED by reading; maintenance; effort S; blast: RM-1's and RM-2's gate)
"Byte identity over the corpus" can be empty for this route. scripts/emit_sweep.py's corpus streams run
`-p rx --features all` with no `-e`, and under `byte` no set is above `onebyte_max` (0xFF), so `pcrec_island_node` is
false for every pattern: the changed branch is never taken. Only an `-e utf8` arm reaches it. The refusals, which are
half of what RM-2 moves, are compared only by the `stderr` and `emit-ir-auto` streams.
- Fix: the gate names the `-e utf8` arm, those two streams, and a floor on `char-step` artifacts AND on
  `island_refuse` refusals.

### FU-9 (CONFIRMED by prototype; doc; effort S) what the prototype had to do that the note does not say
1. The loop's special case also has a `continue`, which keeps the island row's reason out of `why`/`node_why`. Dropping
   the pointer test drops that too. It is safe today only because an island row that excludes the DFA has mask 0 and
   `island_refuse`'s first branch fails before `why` is read. RM-2 should say so.
2. Register row 54's `captures` half cost one three-line function. Leaving it "the design's" keeps one pointer test
   and leaves row 54 open. Take both halves.
3. The form needs a home on `Ctx` or `EngineFit`; the note names none.

## PROBED-AND-HELD

- **Identity of RM-1 + RM-2 as worded.** Prototype against tree: 334 rows (123 distinct patterns), one worker; emitted
  files, exit code, stdout and stderr all identical, 0 differences. Main sweep: 204 exit 0, 130 exit 1.
- **Reach.** 239 rows are boundary patterns. 97 rows (39 distinct patterns) shipped a `char-step` artifact and 112 more
  were refused with one of the route's own texts, so 209 rows take the changed code. The other 125 are controls.
- Refusals seen, all identical: start anchor 37, product lookaround 22, `--engine=vm` 16, captures 11, `\K` 10,
  backreference 4, `--emit-ir` 7, sets 2, states 2 (auto and dfa), atoms 1.
- A fault of mine, repaired: 11 of the 334 rows passed `--emit-ir` with `-o` and compared only a usage error. I re-ran
  them properly, with two more (`&` beside a boundary; an `&` over the state cap), on all three builds: 13, identical.
- **Variant B** (the second fact read from `fit.engines`; `irr_island` on the VM half): 270 + 13 rows, identical.
- No abi event: no stamp moved. Refusal order: `span_refuse`, then `island_refuse`, then the mask-0 error, kept as is.
- RM-1's named hazard is real (FU-1 is an instance). Both units are needed: RM-1 for the ladder, RM-2 for the row.
- "A shape to refuse" (widening `pcrec_island_node`) holds: `sr_island` and `forces_island` both read it.
- "Not a unit" holds for the ladder row; for the exclusions see FU-5.
- S3030, S3031, S3033, S3034, S3035, S3685, S3896, S4006, S4926: descriptions read; each concerns this route.

**Not covered by the prototype:** compiling or running any emitted C (identity of text only); the trace build
(`PCREC_CAND_TRACE`); `make strict`; no test suite; `--source` compiles and definitions; `-fno-*` and `--harness` keys;
raised limits; the size ladder on a char-step pattern; memory failure; thread use. The toy `preferred` row (7
patterns) was a probe of FU-1 and FU-2, not a proposal. Compiles run: 999 of 1000 (7 toy and 3 tree ones wasted on
patterns a shell `read` had stripped of their backslash; re-run).

## End

CRITIC COMPLETE

