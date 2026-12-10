# memstruct findings — round u2e2b1 (r170)

## Findings

started 2026-12-04: memstruct lens reading the diff (memory on exits + plain structure).

### MEMSTRUCT-1 (CONFIRMED, PRE-EXISTING, severity maintenance, effort small, blast radius pcrec-harness only)
R3's valued lever `measures=` has no owner for its parsed value: `lever_parse_measures` (cli/main.c:646-650)
stores `harness_measures_load`'s calloc'd set (cli/main.c:99-103 + its rows) into `PcrecHarnessOptions.measures`
and nothing frees it; a repeated `--harness=measures=` overwrites the pointer. The lever table
(src/core/harness_levers.def) has KIND BIT/VALUE and a `parse` column but no release column, so the value lever's
lifetime is unstated. Also `lever_parse_measures` never returns 1 (its loader `exit(2)`s inside the parser on a bad
path, main.c:102), contrary to the parser contract comment at main.c:~641 ("0 on success, 1 after its diagnostic").
Repro: `valgrind --leak-check=full --error-exitcode=9 build/pcrec-harness -p rx -o X.c --pattern 'abc[0-9]+x'
--harness=measures=measure_store/zen4-grid1/1/set.tsv` -> rc 9, definitely lost 60 B in 3 blocks + 10,497 B
indirect; twice-given: 120 B + 20,994 B. BASE pcrec-harness: byte-identical valgrind summary (so not the subject's
regression; R3 moved the code into the table unchanged). Fix shape: either state "process-lifetime, never freed" in
the .def's VALUE kind comment, or free in the CLI's teardown; and make the measures parser return 1 instead of exit.

### MEMSTRUCT-2 (CONFIRMED by reading, severity maintenance/design, effort small, blast radius select_engine.c WHY only)
R2's ONE WHY WALK special-cases one row by FUNCTION-POINTER IDENTITY instead of a column of the declared table:
src/opt/select_engine.c:1689-1690 `const bool walked = analyses[i].node_derived && analyses[i].forces !=
forces_product_unemitted;`. `EngineAnalysis` (select_engine.c:~70-89) is a declared table with a `node_derived`
column; "this node-derived row keeps its own WHY instead of the walk's" is a per-row fact and belongs in a column
(e.g. `why_from_walk`), not a hand compare against one function's address in the driver loop. With it come three
interlocking flags (`why_nd`, `node_fired`, `node_walk`, select_engine.c:1675) whose meaning is spread over the
loop and the post-loop block (1699-1715). House rules: "decisions are declared first-match tables, one table per
slot" and memory pcrec-general-mechanisms-not-special-cases. The comment says the exception dies at (f), which
lowers the cost but does not change the shape: a row-identity test in the reader is the hand branch the table
exists to prevent. Fix shape: a column on `EngineAnalysis` (the `product-unemitted` row false), read in place of the
pointer compare; then `forces_attempt_look`'s ignored `why`/`why_pos` parameters (select_engine.c:~628, `(void)why_pos;
(void)why;`) are also a column fact ("this row names no WHY; the walk does"), not an unstated convention.

### MEMSTRUCT-3 (CONFIRMED by reading, severity maintenance (nit), effort small, blast radius forces_island only)
R10's island exclusion table (src/opt/select_engine.c:502-529, `island_excls[]`) has a fallback row
`{ NULL, ix_none }` whose two cells are DEAD: PCREC_FIRST_ROW takes the last row "without asking" (internal.h:466-471,
"the fallback's test never runs"), so `ix_none` (select_engine.c:520-524) is never called and its NULL `why` is never
read. The fallback's real answer -- ISLAND_WHY at the island node `n`, mask ENGM_DFA -- is re-spelled as three hand
ternaries on `x` after the table (select_engine.c:538-540: `*why_pos = x ? x->reg_at : n->reg_at; *why = x ? e->why
: ISLAND_WHY; return x ? 0u : ENGM_DFA;`), so the table does not answer its own slot: the mask (0 vs ENGM_DFA) is
not a column at all, and the reader branches on the out-parameter rather than reading the returned row. Not a wrong
answer (x is NULL exactly when the fallback is returned, since the last TESTED row `product` wrote it). Fix shape:
give the row a `mask` column and the fallback its WHY (`{ ISLAND_WHY, ENGM_DFA }`), take the node as `x ? x : n`,
and read `e->why`/`e->mask`; delete `ix_none`.

### MEMSTRUCT-4 (CONFIRMED by reading, severity maintenance, effort small, blast radius select_engine.c R2 row)
R2's `attempt-look` row is built from two ad-hoc walks with a type-punned closure, where the same file already has
the plain shapes:
(i) `product_lb_seen` (select_engine.c:621-626) receives its context as `void *ud[2] = { cx, &al }`
(select_engine.c:634) and unpacks it with `((void **)ud)[1]` / `((void **)ud)[0]` -- an untyped positional array as
a visitor closure. Forty lines above, the same file's `ProductSeen { Ctx *cx; const Ast *first; }` (select_engine.c
~489) is the house's typed closure for exactly this `pcrec_ast_visit` use; a `{ Ctx *cx; bool lb; }` struct is the
plain form. `AttemptLook.bot` (select_engine.c:586) is written once and read once on the next line, so the struct
exists only to be the punned slot's target.
(ii) `bot_outside_looks` (select_engine.c:591-619) is a THIRD hand-rolled AST descent in this file with the same
skeleton as `earliest_dfa_excluding` (281-372: CAP/REP/ATOMIC descend `a->l`, CAT/ALT recurse `a->r` and iterate
`a->l`, leaves return), differing only in skipping A_LOOK bodies and in its leaf test. coding.md / internal.h offer
`PCREC_SPINE_EACH` for the spine part, and a "visit every node outside lookaround bodies" walker would serve both;
as written, a new AKind must be classified in two parallel switches of identical shape (both -Wswitch-held, so
not a silent hole). Fix shape: typed closure struct; spine via PCREC_SPINE_EACH (or one shared outside-looks
visitor). Not a correctness issue: strict compile of select_engine.c (-Wall -Wextra -Wshadow -Werror) is clean.

### MEMSTRUCT-5 (CONFIRMED by reading, SUSPECTED as a live leak, severity maintenance (nit), effort small, blast radius tests/core/product_check.c only)
K174 (2)'s two new pool-bound helpers in product_check introduce the file's FIRST raw heap calls (BASE
product_check.c: 0 `malloc(`/`calloc(`; SUBJECT: 2 lines, 4 calls): `primed_witness_len` (product_check.c:906-930,
malloc at :910) and `dist_witness_len` (:933-972, malloc at :936). Both run inside `run_case`, i.e. inside
`pcrec_compile_driver`'s hook, and between malloc and free they call `pcrec_dfa_seed_of`, whose DFA_INVARIANT
(src/ir/dfa.c:3889) is a `pcrec_ctx_fail` longjmp: a refusal there strands both blocks (coding.md 1.6: "a refusal's
longjmp is not a return"; the house's temporary heap table is a Scope on `&cx->arena`, which product_check already
has as `cx`). The mallocs are also unchecked (NULL -> write through NULL). The invariant is not known to fire (the
two row bounds `x->nprime ? x->nprime : 1` and seed_of's `d->seedcol ? d->nprime : 1` agree whenever seedcol is set
with nprime), so no leak was observed: valgrind --leak-check=full on `build/product_check 'ab(?=cd)$|abcd'
$'abcd\n'` and on `build/product_check optdecline` (the setjmp-memory gate) both: 0 errors, 0 bytes definitely/
indirectly lost. Fix shape: `Scope sc = pcrec_scope_open(&cx->arena)` + `pcrec_scope_malloc` + close, as
`dist_accept_reachable` (src/ir/dfa.c:3296-3350) does for the same BFS shape in the same change.

### MEMSTRUCT-6 (CONFIRMED by reading, severity maintenance (nit), effort trivial, blast radius cli/main.c harness build + tests/core/product_check.c)
Two small control-flow shapes against the owner's frame-unwind direction ("I'd rather not have custom gotos
everywhere") and the plain-structure rule:
(a) cli/main.c:1616-1621: the lever arm is an `else if` whose CONDITION calls the parser that SETS the lever
(`(hl = harness_lever_arg(a + 10, &st->harness)) >= 0`), with `hl` declared under its own `#ifdef PCREC_HARNESS` at
the loop top (main.c:1359-1361) only to carry that side effect out of the condition; and the comment says "one loop
over src/core/harness_levers.def" where `harness_lever_arg` (main.c:690-708) is an X-macro-UNROLLED `if (...) return`
chain, not a loop. The unrolled chain is defensible (BIT rows are bit-fields: no offsetof table), but then the
comment should say so; the side-effecting condition is avoidable by testing the `--harness=` prefix in the else-if
and dispatching on the answer inside the arm (-1 -> the unknown-option path). Note also `make strict` compiles
cli/main.c WITHOUT -DPCREC_HARNESS (Makefile:2000-2001), so this arm and the three `lever_parse_*` functions are
never under -Werror -Wshadow in the gate (I compiled it with -DPCREC_HARNESS by hand: clean) -- pre-existing gap,
newly larger.
(b) tests/core/product_check.c:1077-1092: K174 (2)'s "extra subject, once, last" is spliced into the pool generator
as a second `goto have` (BASE had one) from inside the length-overflow branch, jumping past the index enumeration
into the loop body; `extra_done` doubles as the loop's exit flag. A small `next_subject()` helper returning the
subject (enumerated, random, extra, or none) would replace both gotos and the flag. Test code; no wrong answer.

## PROBED-AND-HELD

- (a) MEMORY, valgrind --leak-check=full --error-exitcode=9, 0 errors / 0 bytes lost on every one of these
  (SUBJECT build/pcrec-harness unless said): 4 K174/dist witnesses (`ab(?=cd)$|abcd` under product, product+emit;
  `z(?=ab)`; `^a(?<=a)b`); 3 attempt-look (`^ab(?<=ab)c` -> VM, WHY "(?<=...) at offset 3"; `(?m)^ab(?<=ab)c|\Gx`;
  `--engine=dfa` refusal = a pcrec_ctx_fail longjmp past the WHY walk); 8 island (R10 product refusal, start-anchor
  refusal, default refusal, `(?<=ab)\bc -e utf8 --ucp`); the 6 R5 decline-set rows of run_core_tests.sh (landmark
  primed adfa, rev-end primed rdfa, the two erasure-conjunct rows, the two controls); 6 growth/cap witnesses (DFA
  overflow >32000 states under both levers -> VM decline; a 411 KB product DFA build `[ab]*a[ab]{10}(?=cd)$` so
  `dist_accept_reachable`'s Scope runs on a large machine; a capture-forced VM); 7 lever-parse exits (bad span-head
  x2, bad restore, missing measures file (exit 2), unknown lever, duplicate levers, build/pcrec refusing
  --harness=product); 40 random lookaround-population rows under both levers (36 compile, 4 refuse; 21 dfa/15 vm);
  30 random unique-population rows on SUBJECT build/pcrec default (29 compile, 1 refuse); product_check on one
  product case (13 pass) and `product_check optdecline` (the setjmp-memory gate: 3 pass, arena +0). Total ~105
  valgrind runs. Only finding: the measures lever leak, identical on BASE (MEMSTRUCT-1).
- (a) by reading: `dist_accept_reachable` (dfa.c:3296-3350) opens its Scope after the only early return and closes it
  on the only return; its sole longjmp source (`pcrec_dfa_seed_of`'s DFA_INVARIANT) is covered by the arena
  teardown / frame `pcrec_scope_unwind_to` per the [ARENA-SCOPES] rules (internal.h:610-640); it is reached only on a
  completed (non-overflowed) build, inside `decline_framed`. `pcrec_nfa_side_reach` allocates nothing; its m != NULL
  precondition is asserted by prime_walk_body's DFA_INVARIANT before the call (dfa.c:1654-1662), and product_check's
  two callers run after the checker builds. `revend_build_one`'s erasure test returns BEFORE any build (nothing to
  release; the zeroed Dfa is the same state an overflow leaves); the three `goto out` sites are pre-existing, not
  new. `pcrec_select_engine` allocates nothing (no Scope/StrBuf/malloc in select_engine.c), so the new
  "node-derived exclusion with no node" pcrec_ctx_fail strands nothing. `cand_decline_machine`: CDR_SEL may be NULL
  and is guarded (`dm &&`); CDR_JOB_DFA/RDFA are Job members (never NULL); a declined (overflowed) machine answers
  `primed` false without reading its released column (dfa.c:3960-3964), and lmwalk_admits' `adfa` read is after
  build_anchored_dfa (compile.c:3324 then 3330). R9 bound strings: arena `dfa_fragf` once per `dfa_form_derive`;
  every DfaForm is made by dfa_form_derive or copied from one (no reader of `dir->at_bound`/`dir->scan_more` remains:
  grep 0), and every DfaDir (5 static + the one copy at emit_dfa.c:15617) carries `bound`.
- (b) STRUCTURE held: harness_levers.def + `pcrec_harness_lever_on`/`_name` exhaustive switches (no default:);
  `acc_value_kinds[]` and `decline_rows[]`/`dfact_rows[]` are declared tables walked by PCREC_FIRST_ROW / one bit
  loop; `cand_rows[]`'s `.decline` column replaces three hand predicate tests and one slot special case; scanedge
  twin conjunct is one term. Strict compile (-Wall -Wextra -Wshadow -Werror) of select_engine.c, dfa.c, emit_dfa.c,
  compile.c, nfa.c, ctxnode.c, scanedge.c, and cli/main.c WITH -DPCREC_HARNESS: all clean. No new setjmp, no new
  goto in src/ (the 3 `goto out` lines are re-wrapped pre-existing ones). The public build/pcrec refuses
  `--harness=product` (unknown option): no test-only lever reachable from the public CLI.
- Witness length: product_check pool longest subject 14 on the one case run; sampled population patterns 3..53 chars (escaped form).

## End

CRITIC COMPLETE
