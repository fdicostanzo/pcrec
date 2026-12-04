# u2e2design: [CHECKERS] U2e-2, the product machine's emitter (DESIGN)

Lane u2e2design (opus), 2026-12-04. Branch lane/u2e2design off main b8bc11baf. Design only: no `src/` edit, no build go. Deliverable: docs/design/checkers.md REVISION 5 (the header block at the top and the section "U2e-2: the emitter (REVISION 5)" after the carried table), plus pointers in the U2e-2 and PROJECTION-NONMONOTONE carried rows.

## Premise test

The brief's: `git -C <worktree> grep -n product-unemitted -- src` -> `src/opt/select_engine.c:525` (the `analyses[]` row) and two comments (`src/ir/dfa.c:3532`, `src/parse/ctxnode.c:186`). Expected true: TRUE. Under the lever today (`build/pcrec-harness --harness=product`, this worktree's build) `(?<=ab)c`, `bar(?=baz)`, `(?<=ab)c+`, `z(?=ab)` are `RX_ENGINE "vm"` with that row's WHY, and `PCREC_DFA_BUILD_TRACE` shows only the ERASE prefilter pair: no product machine reaches an emitter (the section's E-0).

Stronger premise, run (E-1): in a SCRATCH copy of the base with only that row removed (`$PCREC_TMPDIR/scratch/u2e2design/tree/`, never committed), today's emitter ships the product machines with WRONG answers: `(?<=ab)c` on `abc` nomatch and on `abcabc` `5 6` (libpcre2 `2 3`), `bar(?=baz)` on `barbaz` `3 6` (`0 3`), `z(?=ab)` on `zab` `2 3` (`0 1`), `(?<=ab)c+` on `abcc` nomatch (`2 4`); `_match` of `(?<=ab)c` emits an all-dead seed table. Each wrong cell maps to one unbuilt site ((a) the one-byte seed at the handoff, (c) `adist` unread).

## Design summary

(Full text: checkers.md, section "U2e-2: the emitter (REVISION 5)". Runs E-0..E-6 there.)

- **(a) PRIME.** One new AXIS D row `primed`, FIRST in `dfa_seeds[]`, applying on `!formw && pcrec_dfa_seed_rows(d) > 1` (the machine fact `primed`): after the range guard it walks the priming window (forward `[from - before, from)`, reverse `[e, e + before)`) through the direction's pooled table and reads the machine's own column `row * ncls + class(prev)`. Every machine through `dfa_form_derive` gets it with no per-site code: the search at its form's `from` (handoff and window included), the next search, `_match`, `__retry`, the reverse start, the landmark's verify. The priming table is emitted once per artifact through the existing TABLE POOL (`pcrec_tbl_ref`). Default identity: `primed` never applies without a checker. Declared delta: `--list-axes` `seed 1 primed`, seeded/constant renumbered, its `AXIS_DESC[]` entry, D80 hunk.
- **(b) RESOLVE.** One reverse loop with a moving `reverse_floor` (search_from, then `max(0, search_from - before)`); the bound arm records, then takes `SW` once from the POSITION VIEW's state (r162 SIMULATE-2) and steps at once (no `goto`, no second probe); a second reverse `DfaDir` spelled on `reverse_floor` so the stay skip and scan-edge chain stop at the floor with no site of their own. Keyed on `resolves`.
- **(c) The accept value.** The accept cell carries `1 + adist` on a `dist_accepts` machine (a declared `acc_value_kinds[]`: tagged / dist / plain); forward through B3's existing `accv` slot with ONE decode after the scan (every RECOVER row reads the decoded end), reverse through a MIN record (3.9's scan rule). The census of record sites is a table (AXIS E's three forms, both bound accepts, the stay skips, the scan-edge chain, `emit_attempt`'s nine direct writes through one helper, the post-scan readers). Cell type widens past 255 only on dist machines.
- **(d) EDGE.** A scalar `is_accepting_at_edge` table (cell `1 + edge`) read at subject position 0 (the scalar bound arm and RESOLVE's floor 0); recorded beside the plain accept, the MIN being the edge's. Keyed on `resolves`.
- **(e)** `attempt-look` and the ONE WHY walk built before the deletion, as 3.10/r135 ruled; NEW: under the lever the nine declined shapes' artifacts must `cmp` byte-identical to their default artifacts, a check available at U2e-2.
- **(f)** `product-unemitted` and its helpers deleted last; `git grep 'product-unemitted\|product_unemitted' -- src` -> 0.
- **(g) DECIDED (answer-free):** rev-end's decline row names the SET `primed || resolves` (rows become fact masks; today's are singletons), and `revend_build_marked` takes the landmark's `erased` conjunct (its `tagged` swap would otherwise replace exact product machines with ERASE ones when the reverse column is constant).
- **(h)** One lever table (`harness_levers.def`) read by the argv parser, the lowering row's gate, the `--list-axes` cell (bytes unchanged) and the compile entry's "any lever set" test, which fixes K172 by construction.
- **(i)** Eight deletion plants with hand-picked candidate witnesses; unwitnessable sites reported, never silent.
- **(j) The first ACCEPT-UNIFORM witness, FOUND AND RUN:** `abcd\b|ab(?=cd)`, product_check NOTE "3 states agree in accept and differ in distance" (E-3); joins product_check, NOTE -> `> 0` pin.
- **PROJECTION-NONMONOTONE: fixed FIRST** (R1), measured (E-4): the search grows linearly in COPIES of a lookbehind (k = 13, R = 250: rep 1/2/5/10 -> 3,265 / 6,515 / 16,187 / refused; one copy `*x` 3,515; `{3}` 9,752), so the cause is the carried row's (1). The fix: the content-keyed checker list keyed by the `A_LOOK` node (copies share one checker; exact by lockstep), NESTED-LOOP-GROWTH's general form, closing that row and PRIME-WALK-WIDTH too. Stop rule: if the r161 family still refuses after R1, the lane reports and stops (cause (2) is a manager question). E-4 also shows `+`/`*x` refusing at the REVERSE build (the RESOLVE k-alternated family, r162), a separate bound left as 3.11 states it.
- **Gate** (section "The gate a build lane must pass"): identity (emit_sweep REF = base, declared `seed` delta, test-axes, `instructions:u` within 1%); the answer gate `run_lookaround_diff.sh` under `LOOK_FLAGS=--harness=product` with §4 gaining the lookbehind files, PLUS the `.rxt` corpus under `RXTFLAGS=--harness=product` (for `_match` and find-all), which needs (h) or K172 first; the 51-row count check; the PROJECTION pin; the (e) `cmp`; 22 plants with REACH; asan/ubsan; a cost table.
- **Remodels first:** R1 content-keyed checkers, R2 attempt-look + WHY walk, R3 lever table, R4 `pcrec_nfa_side_reach`, R5 decline fact sets + marked `erased`, R6 `acc_value_kinds[]`; then (a), (c), (b), (d), (f) with plants.
- **Register rows:** 1 RIDES, 2 RIDES, 6c JOINS, 19 RIDES, 8 NOTED sibling; r165 R-11 NOT fired (no new `Dfa` field).
- **Found, for the manager (E-5):** product_check's one-pattern mode FAILS `ab(?=cd)$|abcd` and `x(?=ab)$|x(?=a)` on the facts line (`dist_accepts 1 (nonzero adist reads 0)`), outside its pinned population: `dist_accepts` is "some view has `adist != 0`" with no accept or reachability term. Answer-free (an over-approximate fact only declines more), but (c) keys emission on it, so it is the build lane's first binding check.

## Open questions

For the owner: none. Every choice is answer-free (selection, declines, emitted spelling behind a test-only lever); no default caller sees a change until U3.

For the manager (word slugs; lean; RUN):
1. **projection-first**: land NESTED-LOOP-GROWTH's general form now as R1 (its own trigger was U3's admission) because PROJECTION-NONMONOTONE's fired trigger says "before or with U2e-2" and E-4 measures copies as the cause. Lean: accept. RUN: the r161 13-alternative family `{10}` under the lever: refused today, predicted to build after R1.
2. **dist-fact-fail**: E-5's two product_check FAILs: the build lane's first binding check, or a K entry now. Lean: binding check; file a K only if the fact is wrong beyond an over-approximation. RUN: `product_check 'ab(?=cd)$|abcd' abcd` -> `FAIL ... dist_accepts 1 (nonzero adist reads 0)`.
3. **k172-order**: the gate's `.rxt` arm needs levers to reach `--include-block` compiles; let (h)'s table be K172's fix unless K172's lane is already running. RUN: `pcrec-harness --harness=product FILE.rxt` drops the lever today (r164 R-10).

## Answer-free choices made

1. The priming table is found by MACHINE ROLE (`Job.nfa`/`Job.rnfa`), not stored on `Dfa`: no new start field (r165 R-11 not fired; a declined machine has `nprime` 0, so never reads it).
2. One `pcrec_nfa_side_reach(nfa, side)` for the priming `before` and the RESOLVE floor (three spellings today: dfa.c's walk, the floor, product_check's `rev_before`).
3. RESOLVE as a moving floor in the one reverse loop, a second reverse `DfaDir` on `reverse_floor`; no second loop, no label, no `goto`.
4. The priming table through the table pool at file scope; each machine's column its own.
5. The accept value rides the accept cell (`1 + adist`): forward via B3's `accv` slot and one decode after the scan, reverse via a MIN record; selected by a declared `acc_value_kinds[]`.
6. The EDGE as its own scalar table, recorded beside the plain accept at position 0.
7. rev-end declines on `primed || resolves`; the marked build takes `erased`.
8. PROJECTION-NONMONOTONE fixed first by content keying on the `A_LOOK` node; cause (2) left to the stop rule.
9. `emit_attempt` keeps 3.10's ruled scope (a product lookahead moves) and routes its nine records through one helper, rather than widening `attempt-look`.
10. The lever table covers the one-bit levers; valued levers stay hand arms (trigger: a third valued lever).

## Runs and artifacts

- Worktree build: `make -C <worktree> -j8 build/pcrec build/pcrec-harness` (nice 19), rc 0.
- Scratch probe tree: `git archive HEAD` into `$PCREC_TMPDIR/scratch/u2e2design/tree/`, the one `analyses[]` line removed by sed, `make build/pcrec-harness` there; artifacts in `.../pr/`. Never committed; the worktree's `src/` is untouched.
- product_check built in scratch from the worktree's `tests/core/product_check.c` and `build/libpcrec.a` (`gcc -O1 ... -ldl`); one-pattern mode `product_check PATTERN ALPHABET`.
- E-4 grid: the scratch harness under `PCREC_DFA_BUILD_TRACE=1`, `/usr/bin/time`, one pattern per call, timeout 120 s.
- No make test, no suite, no queue job.

## STATE AT HANDOFF

STATE: done. Design committed on lane/u2e2design (docs/design/checkers.md REVISION 5; this report; the history index line). Rulings file `docs/dev/lanes/u2e2design_rulings.md`: empty at every read (last applied: none). OWED: none. Next: the manager's critic round on REVISION 5's U2e-2 section, then a build go; the build lane starts with E-5's binding check and R1.
