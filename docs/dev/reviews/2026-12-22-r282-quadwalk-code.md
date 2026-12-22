# r282 quadwalk-code (code): the two quadratic compile-time walks

DRAFT by the coordinator; dispositions are PROPOSED.

**Subject.** lane/quadwalk 9e665bdb5 against its parent 7308e92ac (on main as e41db1c8f). `kn_walk` (src/gen/known.c) keeps rows that stay;
`pcrec_width_walk` (src/facts/kset.c) is a shortest path plus a longest path over components; `pcrec_scc` (src/ir/scc.c) moved out of callgraph.c;
PCREC_WALK_TRACE; tests/resource Section 1f; three kitproof rows; S4821-S4824 new, S1136, S3505, S3541 changed.
Contract: emitted bytes, refusal texts and `--emit-facts` unchanged. Its own suites and sabotage rows were queued and unread at the round.

**Verdict.** The identity claim HOLDS. The named witnesses are now linear. The cover walk is still quadratic on loops of two or more bytes,
and three decision points of the new code have no check that would see them break. Lands after F3-F8 (all small; none moves an emitted byte).

## Lenses as run
| lens | model | question | why |
|---|---|---|---|
| IDENTITY | opus | is each new walk's result the old one's on every graph? | an algorithm replaced under an identity claim |
| COMPLEX | opus | what bound now, and what still grows faster? memory, failure paths | the subject is a complexity claim |
| CHECKS | opus | can each check fail for its defect; what is unseen? house rules, the environment variable | seven sabotage rows, a new section, a trace |
Coordinator: a dual compiler (old walks beside new) and a BASE-vs-SUBJECT sweep.

## Findings
**F1. The cover walk stays quadratic on a loop of period 2 or more** (COMPLEX-1, COMPLEX-2, CHECKS-1, and the coordinator before launch). Speed, in BASE too.
`kept` needs F(j) inside F(j+1); a two-byte loop alternates disjoint rows, so it never starts. `(?:bc)*ac` x 1360: 1,852,320 expansions over 2,722 states
(x4.0 per doubling); whole compile 9,419M instructions BASE, 2,881M SUBJECT. The anchored machine's 4,096-state ceiling bounds it.
A general form is built and measured (plants/COMPLEX-depths, about 45 lines): merge DEPTHS by union-find, since a row met at depths i and j makes S_i = S_j
and then S_(i+1) = S_(j+1). It replaces `kept`/`fresh`, takes 5,439 expansions at 1360 and 2,514M instructions (-13%). C, exit code, messages and facts equal the subject's on the 6,000 generated patterns (default arm only; the corpus was not run).
PROPOSED: PLAN (one row holding F1 and F2, with the prototype diffs, copied under review/), because about 0.37G instructions at the ceiling is the whole prize;
FIX-NOW for the text: Section 1f's title and comment and the [COVER-WALK-QUAD] row say "each state once" without the one-byte-loop condition.

**F2. `kn_liveness`, beside the walk, is quadratic** (COMPLEX-3). Speed, in BASE, unchanged. known.c:119 rescans every state per popped state.
Reverse edges, one visit (plants/COMPLEX-live, about 20 lines): 2,881M -> 2,656M at the same witness (-8%). PROPOSED: PLAN, same row as F1.

**F3. Section 1f passes when its witness stops at once** (CHECKS-2). Maintenance, new. It requires `n >= N` but no floor on steps:
`(?:a|bc)` + `.*a` x 512 reads PASS with 3 steps over 515 states, on the subject AND under S4821. PROPOSED: FIX-NOW: also require `steps >= n`.

**F4. The component code decides `bmax` and no facts check or 1f sees it break** (CHECKS-3). Maintenance, new exposure. With `low[u] = low[v]` dropped from scc.c,
`(?:a\B\B)+` lists width [1,2] and exact stretch 1 (right: [1,inf) and none), the unsound direction; facts-sl1, width-cpu, width-bounded and 1f stay green.
Whether the recursion or codegen suites catch it through callgraph.c was not run. PROPOSED: FIX-NOW: that pattern in [facts-sl1], and a sabotage row on the line.

**F5. No row reaches a view-gated newline or an eol view on a row that arrives after the rows are kept** (CHECKS-4). Maintenance, new.
Planted, the first makes the compiler never end on `[ab\n]*a$\n` and `(?s).*a.*b$\n`; the second turns `no-eol-view` into `end-at-k`. kitproof and 1f stay green on both.
PROPOSED: FIX-NOW: facts rows `[ab\n]*a$\n` = `no-eol-view|2|-|` and `.*a$|.*b.*c` = `no-eol-view|1|-|` (both read so on BASE), and one sabotage row.

**F6. The near miss of `kn_rows_kept` is unseen** (CHECKS-5). Maintenance, new. `kept = nnext > nrow` passes kitproof 258/258 and 1f, yet `ac[de]x|bc[de]y`
loses a position of its exact stretch (2, right 3). PROPOSED: FIX-NOW: facts row `ac[de]x|bc[de]y` = `exact/machine-inexact|-|3|[2],99,[2]`.

**F7. PCREC_WALK_TRACE** (CHECKS-6). House rule, new. It breaks no spec sentence, and an environment trace in the release library has a ruled precedent
(PCREC_DFA_BUILD_TRACE, r135: writes nothing unless set). It departs from that precedent: `=0` prints records, where the precedent treats `=0` as unset;
and the writer is spelled twice, in kset.c and known.c. PROPOSED: FIX-NOW: one shared writer with the `=0` rule, named in tests/resource/CLAUDE.md's Env section.

**F8. Prose that still describes the removed mechanism** (CHECKS-7, COMPLEX-2). Doc, new. run_facts_checks.sh:641 and the FAIL text at :662 ("lost its repeated-frontier stop");
known_issues.md K159 "Still quadratic" (`q(?:a|bc){N}`, now false); cover_cap.md "steps 256 BYTES per row" and "No constructed witness";
plan row [WIDTH-PATH-BOUND], `not-started`, asks for the path form this change builds, so it closes with this landing. PROPOSED: FIX-NOW (text only).

**F9. 1f's blind spots** (CHECKS-8, by reading). It counts hand-placed `steps++`, so it cannot see the step-by-class half of the change or a rescan that does not count.
PROPOSED: DOC, one sentence in the section comment, with F1's.

**F10. The width walk costs about twice BASE's on small finite lookaround bodies** (COMPLEX-4). Speed, new, linear. 64 x `(?!X[a-c]{1,200}.)`: whole compile
122.3M -> 127.2M instructions (+4%). PROPOSED: NOTED.

**F11. Outside the subject: `pcrec_cpset_add` is quadratic or worse** (COMPLEX, under held). An alternation of 500/1000/2000 CJK letters under `-e utf8`:
0.22G / 1.44G / 10.9G instructions, both trees alike. PROPOSED: PLAN, its own row (no plan row names it).

## Probed and held
- Cover proof read against the code: the step is a union over rows, so containment carries; at the turn `fresh` is 0 and `mark` is the value the new rows carry;
  `next` aliasing `row` is safe; every byte class has a byte, so stepping by class adds no row. Kept rows come in another ORDER; C10 is an all-rows test and C11 passes only on agreement.
- Width: `width_succ` matches `wdrain` for all ten node kinds; the old stops fire exactly where a reachable cycle consumes. `pcrec_scc` is `cg_tarjan` unchanged.
- Synthetic graphs, old and new functions called directly under ASan and UBSan: 300,000 NFAs and 200,000 machines, 0 result differences; three planted faults seen.
  The set at a branch depth can differ (14 machines); nothing reads it.
- Old and new walks side by side in one compiler, 12,262 patterns (6,262 corpus, 6,000 generated) x 7 arms: 62,032 cover walks (10,762 in the kept mode) and
  111,941 width walks, 0 disagree. BASE vs SUBJECT, C, exit code, messages and facts, the same patterns x 5 arms: 0 moved, 0 timeouts.
  Control, 782 corpus patterns: plant S4823 moves 75, S4822 moves 149. The corpus and generated patterns never gave the "no accept" width; the synthetic graphs did.
- Sabotage rows: all seven restore their named defect and turn their named detector red for that reason. Reach probes of S1136 and S4824 were not run through the matrix runner.
- Recursion none; new memory 49 bytes per NFA state in the arena; peak memory within 336 KB of BASE on 7 patterns; the same refusals under a lowered memory limit.
- Merges onto main b1544b5d1 without conflict; the four new rows are in the cloud shard table.

## Which lens caught what
IDENTITY none (a clean proof); COMPLEX F1 F2 F10 F11, part of F8; CHECKS F3-F9 and F1.

## Verified by the coordinator
F1, F2, F10, F11 by instruction counts; F3 by running the section's own function on the subject and on S4821; F4, F5, F6 by facts on BASE, SUBJECT and the plant;
F7 by running with `=0`; F8 by quoting the lines. F9 is by reading only.

## Lessons for the guide
- A witness that counts work needs a floor as well as a ceiling: "few steps" also describes a walk that stopped early.
- A walk made fast by "the state stays" needs a loop of period 2 in its witness set.

## Freeze
main b1544b5d1 at the freeze, c49c9b93b at hand-back (one ledger commit); decisions.md and plan.md unchanged; the lane head is still 9e665bdb5; the merge is still clean.
By id: IDENTITY none; COMPLEX-1 F1, -2 F1 and F8, -3 F2, -4 F10; CHECKS-1 F1, -2 F3, -3 F4, -4 F5, -5 F6, -6 F7, -7 F8, -8 F9.

## Rulings (main, 2026-12-22)

- **F1, F2: PLAN**, one row ([COVER-WALK-DEPTHS]) with the prototype diffs beside this review; the ceiling bounds the loss and about 0.37G instructions is the whole prize. F1's TEXT is FIX-NOW: say the one-byte-loop condition wherever "each state once" stands.
- **F3 to F8: FIX-NOW** as proposed (lane quadwalkfix). F9: DOC, one sentence. F10: NOTED.
- **F11: PLAN**, its own row ([CPSET-ADD-QUAD]).
- The delivered lane's red `sweep-dfa` was a floor set for the default engine applied under `--engine=dfa`: 0 movers, the same reach on both sides. It counts as green.
- Lands after the fixes, the local suites, the mech rows and a cloud `make test` + recidentity on the merged tree.
- Process change accepted: a work-count witness has a floor and a loop of period 2.
