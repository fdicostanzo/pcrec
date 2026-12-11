# DFA minimization in n log n, as the one partition-refinement primitive ([DFA-MIN-FAST] step 2, PR-1): design
STATUS: PROPOSED rev 1 (lane minfast2, 2026-12-01; rev 0 lane minfast). Design only; the build of B1+B2 is the next lane (no further design round: manager ruling on r128), followed by a CODE round with a soundness lens on the primitive's contract. Build go: owner 2026-12-01, "min-fast-go: go".
TREE: rev 0's base B = 6460ba642; rev 1 re-checked at d8fb0df66 (`git diff --stat 6460ba642 d8fb0df66 -- src cli lib tests scripts Makefile` is empty, so every rev 0 `path:line` still holds unless a `[r128 ...]` mark corrects it). Every number carries its command; scratch under `$PCREC_TMPDIR/scratch/minfast/` (rev 0) and `.../minfast2/` (rev 1); evidence committed in `docs/design/dfa_engine/min_fast/` (its CLAUDE.md lists it). Review: `docs/dev/reviews/2026-12-01-r128-minfast.md` (critic texts and repros in its directory).

## REVISION 1 (2026-12-01, lane minfast2: review r128 applied, every "Manager rulings" disposition)

Read this block first. Each change is marked inline `[r128 <ID>]`.
- **Scope**: B3 (`refine_by` through the primitive) is SPLIT OFF to sub-row [REFINE-BY-PRIM]. Its text stays below, marked "not in this build". Its required shape is the DEDUPE of repeated sets (COMPLEXITY-2). Its prerequisites are the island fix (SOUNDNESS-1/-2) and S-c's red net (READINESS-5). Rev 1's buildable scope is B1 + B2. Goal 3 is restated for that scope.
- **The primitive's contract** (SIMULATE-1, -2, -3, READINESS-4): three cases now have a stated rule, and B1's check covers each one:
  - a block whose every element is marked does not split;
  - a cord is a NONEMPTY label class;
  - `mark` is idempotent.
  The tie rule is pinned (SIMULATE-4). The allocation shape is stated so that `scratch_builder_check` L4 holds (READINESS-6). S-a is reworded to the mechanism actually planted. S-c moves to B1, where its red net is `partition_check`.
- **Budgets** (READINESS-2): every K7_CPU and SIZECAP_CPU cell was re-timed on a build of today's tree AND on the B1+B2 prototype, with the command (§"Budgets, re-timed").
- **Witnesses**:
  - sized at 30000 (READINESS-3), with S-b's measured CPU in the row;
  - the reach probe is `RX_ENGINE_SEL "forced"`, which `[a-z]{0,30000}` reaches (READINESS-11).
- **The gate**:
  - two emit_sweep invocations over all eight streams, plus the variant leg (READINESS-7);
  - runs the new sabotage rows by id and reads DETECTED (READINESS-10);
  - the readers the rev 0 table missed: K25, alloc_check W7, stale comments, dfa.c's own `has_end`, src/opt/CLAUDE.md's 7 bytes (READINESS-8, -9).
- **Text**:
  - goal 2's bound and measurable form (COMPLEXITY-1, -3);
  - the refiner table gains `pcrec_clskit_atoms`, and ctx_atoms' reason is corrected (COMPLEXITY-5);
  - Unlocks get triggers (COMPLEXITY-6);
  - owner-quote and cite fixes (READINESS-1, -10);
  - rev 0's READINGS T1-T6 are brought into this note with their status (COORD-1);
  - kset's non-merging quadratic is noted, and it joins [KSET-QUAD] (COMPLEXITY-4).
- **Premise test (rev 1)**: on a build of this worktree (`nice make -j2` under `scripts/boxlock run`, box free), `build/pcrec -p rx --features all -e utf8 --engine=dfa --emit-main -o ucp.c --pattern '(*UCP)\bé\b'` compiles (rc 0, `RX_ENGINE_SEL "forced"`, island segment tables present). `gcc -O1` of that file, run on subject " é", prints `match 1 3`; on "xé" it prints `nomatch`. SOUNDNESS-1 is therefore a hazard of the B3 TEXT, not a bug today.

## Architecture note (paragraph form)

Below the trigger (`.claude/skills/pcrec-architect/SKILL.md` §2, §5 last part).

**The site.** There is ONE decision site: the refinement loop inside `pcrec_minimize_dfa` (`src/opt/minimize.c:75`, loop :140-182). `grep -rn "pcrec_minimize_dfa" src cli lib` finds it and names one caller, `pcrec_build_min_dfa` at `src/opt/dfamemo.c:156`. Beside it sits one shared primitive, which the ACCEPTED graph-form architecture note already proposes.

**Class and register.** Class: SHARED, register row PR-1 (`docs/design/checkers/checkers_arch.md` site S10, "Register rows looked up" row PR-1: "one partition-refinement primitive ... rides [DFA-MIN-FAST]"). Register rows matched in `docs/dev/guide/architecture.md`'s ride-along register: NONE. `grep -n "minimize\|refine_by\|partition\|dfa.c\|PR-1" docs/dev/guide/architecture.md` hits no register row 1-51. PR-1 is a PROPOSED row that lives in the graph-form note until the manager registers it.

**No remodel lands first.** The site is one function in one file. Its only input is a built `Dfa`, and its only output is the same `Dfa` with fewer states. The primitive is added beside it, the loop is replaced in place, and the renumber-and-rebuild code after the loop (:184-237) is kept verbatim. The arch note's own ruling agrees: "Remodels that land first: None" (RM-1 became PR-1, riding this row).

**Rev 1.** [r128 rulings] This build has ONE production caller of the primitive (minimize.c). The second, `refine_by` in `src/ir/dfa.c`, is [REFINE-BY-PRIM], a later unit. The primitive's home stays `src/ir/` for that caller's sake, and the layer direction is unchanged (opt calls down into ir).

## Goals (ranked; the first wins a conflict)

1. **Zero movers.**
   - Who: every user, every pin.
   - The goal: every emitted byte is identical to the unit's base over the whole sweep population.
   - Measurable form: the two `scripts/emit_sweep.py` invocations of §"THE GATE" report `movers=0 asymmetric=0` on every stream they run, and `make test-axes` is answer-identical.
   - No abi event, no spec hunk.
2. **Minimization stops being quadratic.**
   - Who: users compiling large counted repeats. Frank 2026-11-13: "It should be microseconds or at least under a second".
   - The bound [r128 COMPLEXITY-1]: `pcrec_minimize_dfa` costs O(n·ncls + m log m), with n states and m defined transitions (counting the EOL and END labels, so m >= 2n).
     - The first term is the cost of READING the dense `tr[ncls]` table (and of the kept rebuild). It is capped by `PCREC_MAX_TABLE_ENTRIES` = 2,000,000 states x classes (`build/pcrec --list-limits`), so it is at most a few ms.
     - The second term is [Val12]'s refinement bound.
     - Rev 0 stated two different bounds (O(m log n) and O(n + m log m)); this one replaces both.
   - Measurable form [r128 COMPLEXITY-3], three parts:
     - (a) On the witnesses below, the whole compile is under 1 s CPU, where the base takes 13.6-20.8 s. The B/new ratio is at least 50x (measured 270-415x).
     - (b) The minimizer's own perf self-samples grow at most ~9x per 8x of n. That is n log n: COMPLEXITY-4 measured 5.7-8.9x, against 64x for quadratic.
     - (c) The share form is pinned to B2: minimization's self share falls from 98% to under 15% of the compile on B2's tree (measured 8.1-12.1% on the prototype). [REFINE-BY-PRIM] RAISES that share (17-20% measured), because it shrinks the denominator, so the share is not a criterion after it.
3. **One partition-refinement primitive** [r128 rulings, COMPLEXITY-5].
   - Who: maintainers. "One question, one primitive, from the second caller"; arch note PR-1.
   - The goal: one plain function over a plain partition, private to neither dfa.c nor minimize.c.
   - In THIS build (B1+B2) it has one production caller, the state minimizer, plus B1's own check. The second caller, the byte-class refiner `refine_by`, is [REFINE-BY-PRIM].
   - Measurable form: count the hand-written refinement loops in `src/`, by this note's definition (split a universe by a family of sets or signatures, numbered by lowest member). There are 3 at base: Moore's loop, `refine_by`'s remap (dfa.c:122), and `pcrec_clskit_atoms`' signature interning (src/gen/clskit.c:492-523). B2 leaves 2. [REFINE-BY-PRIM] leaves 1, namely `pcrec_clskit_atoms`, excluded by name for the reason in the refiner table.
4. **The seam takes a per-transition operation list without a rebuild.**
   - Who: [ENG-TDFA] / checkers U5.
   - Source [r128 READINESS-10]: `docs/design/checkers/checkers.md` rev 1 :357: "YES, the refinement takes a per-transition operation list: the signature of a state becomes (accept record via `accept_same`, for each class: (target block, op-list id))".
   - Measurable form: the primitive's input names transitions as (tail, LABEL, head), with the label an opaque int the caller interns. Adding op lists changes only how minimize.c interns labels, and zero lines in the primitive.
5. **Each slow phase gets a compile-time witness.**
   - Who: Frank 2026-11-13; source [r128 READINESS-1]: plan.md row [DFA-MIN-FAST] body.
   - Measurable form: a tests/resource section that FAILS on the base code and passes on the new code with at least 10x headroom each way. It is load-guarded like its neighbours. Its reach proof (S-b) also fails it: by 5.7x and 8.6x on the two rows, and the section reds on either.

Non-goals:
- minimizing island machines (a mover: §"Unlocks");
- trimming unreachable or dead states (a mover);
- the other census phases (NP-2..NP-6, their own rows; kset's quadratic is [KSET-QUAD]);
- [AUTOMATON-KIT]'s plain automaton type, product, complement or reachability;
- building tag op lists;
- **[r128 rulings] rewriting `refine_by`/`eqclasses` (B3, now [REFINE-BY-PRIM])**.

## Standing questions

### 1. Measurement regime: RELEVANT

- **The regime.** Every number is single-threaded compile CPU: user+sys of the child, from `/usr/bin/time -f %U+%S` or rusage. The setting:
  - the Linux dev box (Ryzen 7700X);
  - a gcc 15.2 `-O2 -g` build, glibc;
  - load average 1.2-3.5 from other sessions, noted per run.
- **Why CPU, not wall.** Load moves CPU little. tests/resource's `load_guard.sh` records a measured >2x inflation only under a real `make -j12` mix.
- **No regime flips a decision here.** The effect is 50-300x on the witnesses, and the identity goal is not a measurement.
- **Where a regime does matter** is the budgets and bounds (§"Witnesses", §"Budgets, re-timed"). Both are CPU, watchdog-enforced, and INCONCLUSIVE rather than FAIL under load.
  - [r128 READINESS-2] The slowest box the suite runs on is ubuntubudu: 2.3-2.6x slower single-core than the dev box (tests/resource's own record). The CI runner is unmeasured here. Every budget below is set against the dev-box measurement multiplied by that ratio, plus a load margin.

### 2. The independent control: RELEVANT

- **(a) Byte identity.** It is checked against a REF binary that `emit_sweep.py` builds from `git archive` of the unit's base.
  - That is Moore's code. It shares nothing with the new refinement except the kept rebuild block (:184-237).
  - That block is exactly what the identity argument says is a function of the final partition alone.
- **(b) The primitive's own check.** `tests/core/partition_check.c` (unit B1) compares against a pair-table reference.
  - The reference is written from the DEFINITION of the coarsest stable partition: mark every pair distinguishable until fixpoint, O(n^2 k) on n <= 64.
  - It shares no code with Moore or with the new algorithm.
  - [r128 SIMULATE-1..3, READINESS-5] It also asserts the contract's three edge cases and the canonical numbering on literals, so S-c has a red net.
- **(c) The witnesses' bound** is a fixed CPU number checked by `scripts/watchdog -c`, not a number the code under test reports.
- **Population (K35).**
  - The sweep counts its own population: 7,599 pattern rows and 468 composition files at B; reach 7,023 rows, plus 38 producing composition files.
  - The MINIMIZATION population inside it is counted by `docs/design/dfa_engine/min_fast/reach.py`: 14,911 calls, 1,248 of them merging states.
  - [r128 READINESS-7] That is the INPUT population. Byte identity checks only the calls whose machine reaches the emitted artifact. A minimize call on a machine that is later abandoned (an auto DFA attempt over budget falling back to the VM, an optional machine dropped, a refusal after minimizing) is counted by reach.py but invisible to the sweep. The number of merging calls that the sweep actually compares is unmeasured.
  - What covers the algorithm itself is (b), plus r128's self-checking binary, which compared Moore and the design form on every call (15,045 of 15,045 equal; simulate.md).
  - reach.py is re-run by the build lane and recorded, not gated (harness minimal).
- **Sabotage reach.** Each new row names the suite that goes red. [r128 READINESS-10] There is no §"Pins": the rows and their measured plants are in §"THE GATE". r128 ran S-a, S-b and S-c as plants (readiness.md READINESS-3/4/5).

### 3. What moves when data is regenerated: NOT RELEVANT

- No table, calibration, stamp or generated file is added or read. The change is an algorithm with a proved-identical output.
- The only numbers that move are tests/resource's CPU budgets. §"Budgets, re-timed" re-measures them and decides each one by measurement, under their own recorded revisit rule.
- No emitted byte moves, so there is no abi event and no docs/spec hunk (`grep -rni "moore\|minimiz" docs/spec` is empty at B).

## TODAY

### How `pcrec_minimize_dfa` works (src/opt/minimize.c)

- **Input**: one built `Dfa` (`src/core/internal.h`: `Dfa` ends :3071; `DState` :2806-2903; `DView` :2800-2804). Read fields:
  - `n`, `ncls`, `natoms`, `tagged` (indirectly);
  - per state, `tr[ncls]`: a target, or -1 = dead. It is a PARTIAL function;
  - `eolvar`: -1 = "this state";
  - `endvar`: -1 = "same as the EOL view", the two-link chain at :2840-2852;
  - `up[natoms].accept`: a `uint8_t` VALUE. It is 0/1 on untagged machines, and a distance-bit set on D164 B3 tagged machines.
  The NFA lists in `up[].list` are dead here and dropped by the rebuild. Island machines are never passed in (`dfamemo.c:156`, `if (!d->island)`).
- **Initial partition** (:93-138): states are keyed by their accept VALUE vector over the atoms. Ids are handed out in first-occurrence order through a linear list of seen keys: O(n x keys x natoms).
- **Refinement** (:140-182, Moore).
  - Each ROUND re-signs every state as: [own block, block of each `tr[c]` or -1, block of the resolved EOL view, block of the resolved END view].
  - The END column is present only if some state has an `endvar` (`has_end`, :79-82). Otherwise it is omitted, a cost decision (:49-60).
  - It hashes the signature: FNV-1a, open addressing, a `keys` copy of every signature, and plain int loops instead of libc memcmp (per lane rps3c's dTLB finding, :148-157).
  - It stops when the block count stops growing.
  - Cost: rounds x n x (ncls+3). Rounds grow with chain depth.
- **Rebuild** (:184-237).
  - Classes are renumbered by FIRST OCCURRENCE over state index (`seq`, :190-192). So each class gets the rank of its LOWEST member.
  - Each new state is copied from its class's lowest member, with targets mapped through `seq[part[]]`.
  - `eolvar`/`endvar` are re-canonicalized against the resolved targets ([r128 READINESS-10] :214-218).
  - `s0`, `s1u[]`, `s1g[]` are remapped (:223-235).
  - The tables are scope-owned ([r128 READINESS-10] `pcrec_scope_open` :84, `pcrec_scope_close` :238; [ARENA-SCOPES] F1).

**Readers of its output.**
- `pcrec_build_min_dfa` (dfamemo.c:126) memoizes the minimized machine. Its callers are `src/core/compile.c:405` (attempt machine), :442 (`nedfa`), :462 (optional machines), :3235/:3238 (forward and reverse), and :3303.
- `pcrec_scanedge_dfa` then runs on every machine immediately after (internal.h:8115: "it needs the canonical state set").
- The emitters read the tables.

Every one of them reads state NUMBERS, so numbering is part of the contract.

### Census numbers (docs/dev/lanes/mincensus_report.md, commands there)

- NP-1, `(?:a|b){1,n}` byte, n = 2048/4096/8192/16384:
  - 0.103/0.258/1.010/4.035 s, p -> 2.0;
  - perf self 97.6% `pcrec_minimize_dfa` (+1.5% its memset) at n=8192, and 98.4% at `[a-z]{0,16384}`.
- `[a-z]{0,n}`: p = 2.0, up to 6.05 s at 16384.
- `((a)|ab){4000}c`: 1.47 s (59% minimize).
- tests/resource's own header (`run_resource_tests.sh:92-106`): `a{0,25000}` spent 15.3 of 15.4 s in `pcrec_minimize_dfa`. K7_CPU = 45 s was set by that cost: "WHEN THE MINIMIZATION COST IS FIXED THIS SHOULD COME BACK DOWN".
- This is **K25** [r128 READINESS-9 (1)], `docs/dev/known_issues.md` "## K25 — OPEN": Moore needs O(n) rounds on chains. The K7_CPU battery-red entry in the same file ("riding K25") rides it. B2 closes K25.

### Premise test (rev 0, at B)

- `nice make -j2` (box free per `scripts/boxlock status`), then `/usr/bin/time -f %U+%S build/pcrec -o $S/o.c --pattern '(?:a|b){1,8192}'` = **0.98+0.00 s**; `[a-z]{0,16384}` = 6.07 s.
- `perf record -F 1000 ... '(?:a|b){1,8192}'; perf report --no-children`: **98.08% `pcrec_minimize_dfa`**, 1.20% memset, 0.38% `refine_by`.
- PREMISE HOLDS. (Rev 1's premise test is in the REVISION 1 block.)

### What the machines look like (measured, `docs/design/dfa_engine/min_fast/mkprobe.sh` then `reach.py`)

An instrumented scratch copy of minimize.c prints one line per call (`MINPROBE n ncls natoms has_end tagged keys0 rounds final defined cells`).
- **The quadratic witnesses are chains that are ALREADY minimal; Moore spends n rounds proving it:**
  - `(?:a|b){1,2048}`: three machines, each n=2049, ncls=2, rounds=2048, **final=2049 (nothing merges)**;
  - `[a-z]{0,4096}`: n=4097, rounds 4096-4097, final=n;
  - `((a)|ab){1000}c`: n=2002, rounds 1000-1002, final=n.
- **Defined transitions are sparse:**
  - `(?:a|b){1,2048}`: 2,048-2,049 defined of 4,098 cells;
  - `((a)|ab){1000}c`: 3,001 of 8,008 on its second machine.
  The transition function is partial in practice, not only in type.
- **Over the corpus** (`python3 -I docs/design/dfa_engine/min_fast/reach.py TREE OUT/pcrec_probe OUT`, under `scripts/boxlock run`; `reach.log`):
  - 7,599 pattern rows;
  - **14,911 minimize calls, 1,248 of them merging states**;
  - max rounds 4,002;
  - 230 calls on tagged machines;
  - 757 with an END column;
  - 508 with more than two initial keys;
  - 38 with n >= 1000.

## The algorithm, and why this one

**Choice: Valmari's partition refinement for PARTIAL transition functions** ([VL08], in the short program form of [Val12]).
- There are two refinable partitions: one of states (blocks), and one of transitions (cords, initially grouped by label). Each is split by the other.
- Only the smaller half of every split is processed.
- Hopcroft's algorithm [Hop71] is the same idea for a COMPLETE function over a fixed alphabet.

Three facts about pcrec's `Dfa` decide between them.

1. **The function is partial, and the partiality is semantic.**
   - `tr[c] == -1` is its own signature value (minimize.c:47). A state with a dead edge never merges with a state whose edge goes to an explicit non-accepting sink.
   - Hopcroft needs a completion. Completing with one shared sink would merge exactly such pairs (a MOVER), unless the sink gets a private initial block.
   - Valmari's algorithm takes the partial function as it is: a state with no `a`-transition is simply absent from every `a`-cord.
   - [r128 COMPLEXITY-1] This fact alone is the discriminator.
2. **The refinement work scales with defined transitions** [r128 COMPLEXITY-1: reworded].
   - [Val12] bounds the refinement at O(n + m log m) in m defined transitions.
   - It does NOT separate the two algorithms on pcrec's input: the input is a dense `tr[ncls]` table, and both pay Θ(n·ncls) to read it (goal 2's first term).
   - It matters only where m is much smaller than n·ncls. That is the case for `(?:abc...XYZ){1,50}`: n=3101, ncls=63, 3,100 defined of 195,363 cells (complexity.md).
3. **Labels are opaque.**
   - Cords start as "all transitions with this label", and a label is just an int.
   - The EOL and END views are two more labels, their targets resolved first, as today.
   - A future per-transition operation list is a LABEL = (column, op-list id) pair that the caller interns (§"The op-list seam").
   - Hopcroft's per-symbol inverse tables have no such slot without widening the alphabet by hand.

Not chosen:
- Moore with fewer rounds: still O(n^2) on chains.
- Brzozowski: exponential worst case.
- Paige-Tarjan: a general relational coarsest partition, more than a function needs.
- Online/incremental minimization (`docs/dev/dfa_online_minimization_study.md`, [NF25]): a different problem, still ending in a full pass.

**Two adaptations of the published program, both required by goal 1:**

- **No trimming.** [Val12]'s program first removes states unreachable from the start, and states that cannot reach a final state.
  - pcrec keeps every state: it has several roots (`s0`, `s1u[]`, `s1g[]`), and dead-end states are real rows that the emitter numbers. The build omits that step.
  - The algorithm's correctness does not depend on it (reading T2, now tested: below).
- **A keyed initial partition, not {final, non-final}.**
  - The initial blocks are the accept-VALUE classes. Under D164 B3, two different distance sets on a tagged machine are two outputs.
  - They are built with the primitive itself: start from one block, and refine by the set {states whose `up[u].accept` has bit b} for every atom u and every bit b that occurs in the machine. That is at most 8 x natoms sets, O(n) each.
  - Equal vectors <=> equal on every bit of every atom. So this is exactly today's key equality, with no key list and no hash table.
  - Processing then starts at block index 1: all blocks but one are splitters. [Val12] states this for a two-block start; reading T3 covers k blocks.

### Readings (rev 0's T1-T6, from the minfast lane report), now with their status [r128 COORD-1]

| reading | claim | status after r128 |
|---|---|---|
| T1 | [Val12]'s bound is O(n + m log m) | holds for the refinement; the minimizer as a whole is O(n·ncls + m log m) (goal 2) [r128 COMPLEXITY-1] |
| T2 | omitting trimming leaves the algorithm correct | TESTED: the simulate model (no trimming; ~13.9M runs, exhaustive to n = 6, 0 mismatches) and 15,045 of 15,045 real calls equal to Moore (simulate.md) |
| T3 | starting the block loop at index 1 with k initial blocks is correct | PROVED and TESTED (soundness, simulate; a start at block 2 aborts on 5 of 5 merging patterns, the control that the check is not vacuous) |
| T4 | always including the END label moves no byte | TESTED: design-text sweep movers 0; 15,045 of 15,045 real calls equal (soundness, simulate) |
| T5 | the bit-set initial partition equals today's key partition on tagged machines | TESTED: 230 tagged calls and 510 calls with more than 2 initial keys (simulate) |
| T6 | B3 cuts the class step's share | the SHARE holds (36.9-44.5%), but the form as designed REGRESSES wide sets (`[^a]{0,31000}` +26%) [r128 COMPLEXITY-2]; moved to [REFINE-BY-PRIM] with the dedupe shape |

### Why the output is byte-identical (the proof the sweep confirms)

1. **The rebuild depends on the final partition only.**
   - `seq` ranks classes by their lowest member (:190-192), and each new state is copied from the lowest member.
   - Every field it copies is equal across a stable class:
     - accept: the initial key;
     - `tr[c]`, mapped through `seq[part[]]`: equal by stability on label c, including -1 by partiality;
     - `eolvar`/`endvar`: their resolved targets are equal by stability on the EOL/END labels, and the "== own class" tests at :214-218 compare blocks.
   - `s0`/`s1u`/`s1g` map through `seq[part[]]`.
   - Block NUMBERS during refinement never reach the output; only the set partition does. The rebuild block is kept verbatim.
2. **The final partition is unique.**
   - Both algorithms compute the COARSEST partition that refines the initial key partition and is stable under every label with partial semantics: p ~ q implies, for every label a, that both are undefined, or both are defined with equivalent targets.
   - Stable partitions are closed under join, so the coarsest is unique (the Myhill-Nerode/bisimulation argument).
   - Moore reaches it as the limit of its rounds; [VL08] proves that their algorithm reaches it.
3. **The END column needs no special case.**
   - With no `endvar` anywhere, the END label's targets equal the EOL label's. A duplicate label splits nothing.
   - So the new code always includes it, and minimize.c:79-82 and :49-60 (`has_end`) are deleted.
   - That cost decision was right for Moore and is noise at O(m log m) (+n transitions). Simplification is a benefit on its own.
   - [r128 READINESS-9 (6)] Do NOT touch `src/ir/dfa.c`'s own `has_end` field (:1647, "a `pos == n`-only view must be computed") or sabotage row S1159 (`S1159_has_end_ignores_absent_next.sh`). It is an unrelated name in another file.

**Measured, not only argued.**
- The prototype (`docs/design/dfa_engine/min_fast/vl_prototype_block.c`, built by `mkprobe.sh` into a scratch compiler) was compared against `build/pcrec` at B:
  `scripts/boxlock run --label minfast-protosweep -- python3 scripts/emit_sweep.py --ref-bin build/pcrec --bin $S/probe/pcrec_vl --streams c-default,composition --jobs 4 --out $S/sweep`
  - self-check PASSED;
  - real run: **c-default population 7,599, reach 7,023, movers 0, asymmetric 0; composition 468 files, 38 producing, 88 artifacts, movers 0** (`protosweep.log`, 67.6 s).
- [r128 READINESS-7] The sweep's INPUT population contains all 1,248 merging calls, the 230 tagged and the 757 END-column machines (reach.py, same corpus, same `--features all`). What it COMPARES is the subset whose machine reaches the artifact (Standing question 2).
- r128 independently confirmed the design TEXT, not only the prototype:
  - the soundness critic relinked the text's minimizer (END always, bit-set init): c-default movers 0;
  - the simulate critic's self-checking binary compared the two forms on every real call: 15,045 of 15,045 equal, n = 2..27,706.

## The primitive (PR-1)

**Home**: `src/ir/partition.c`, declared in `src/core/internal.h`'s ir section.
- It is `ir` because its lowest caller is `ir`: dfa.c's `refine_by`, which is [REFINE-BY-PRIM] after r128.
- The layer order is `lib -> core(base) -> enc -> parse -> ir -> facts -> opt -> gen` (src/facts/CLAUDE.md). minimize.c (opt) calls down to it.
- minimize.c itself stays in `src/opt/`. The arch note: "minimize.c moves to `ir` only when an ir-level caller exists". The ir-level caller is of the primitive, not of minimization.

**Two layers, one file, plain data:**

```c
/* A refinable partition of the elements 0..n-1 ([VL08] §3; [Val12]'s `partition`).
 * Invariant: no block is empty, so nb <= n. */
typedef struct {
    int  n, nb;          /* elements; blocks in use */
    int *elem, *loc;     /* elements grouped by block; each element's position */
    int *blk;            /* each element's block */
    int *first, *past;   /* each block's [first, past) range in elem */
    int *nmark, *touched; int ntouched;   /* marks per block; blocks with marks */
} PcrecPartition;

size_t pcrec_partition_words(int n);                        /* ints of storage for n elements AND n blocks */
void   pcrec_partition_init(PcrecPartition *p, int n, int *storage);   /* one block */
void   pcrec_partition_mark(PcrecPartition *p, int e);      /* IDEMPOTENT until the next split */
void   pcrec_partition_split(PcrecPartition *p);            /* see the contract below */
void   pcrec_partition_refine_by(PcrecPartition *p, const int *members, int k);  /* mark all, split */
int    pcrec_partition_canon(const PcrecPartition *p, int *out);  /* out[e] = block ranked by LOWEST element; returns count */

/* The coarsest partition of 0..n-1 that refines `init` and is stable under the labelled
 * partial function given as m transitions (tail, label, head); labels are opaque ints
 * 0..nlabel-1 that the caller interns. Writes the canonical (lowest-element) numbering. */
typedef struct {
    int n;  const int *init;  int ninit;           /* initial block of each element, 0..ninit-1 */
    int m;  const int *tail, *label, *head;  int nlabel;
} PcrecRefineIn;
int pcrec_refine_coarsest(Scope *sc, const PcrecRefineIn *in, int *block_of);
```

**The contract** [r128 SIMULATE-1, -2, -3, -4, READINESS-4]. B1 builds every clause below, and B1's `partition_check` covers every clause.

- **(a) An all-marked block does not split.** On `split`, a touched block whose every element is marked keeps its index, and its marks clear. Read literally, rev 0's "the marked part splits off" made an EMPTY block here. That happens on the first cord of any total column, so it is the normal case, not an adversarial one.
  - The model overflowed n-sized block storage on 1,306,624 of 1,310,720 exhaustive n=3 machines, and the answer stayed right. So an answer check cannot see the defect; only a bound can.
  - With (a), no block is ever empty, so `nb <= n`. That is the bound `pcrec_partition_words(n)` sizes `first/past/nmark/touched` by.
  - B1 drill: `refine_by` with a block's whole membership leaves `nb` and every element's block unchanged.
  - B1 assertion: `nb <= n` after every split, in every drill.
- **(b) A cord is a NONEMPTY label class.** In `pcrec_refine_coarsest`, a label with no transition makes no cord, so the cord partition has `nb <= m`. This is the prototype's `lab_start[a] == lab_start[a + 1]` skip, now in the contract.
  - Without it, a label that no state defines adds one empty cord each. Examples: a byte class reached by no state, or an op-list label that was interned but never used. The cords then exceed m.
  - B1 drill: an input whose `nlabel` exceeds the labels used (unused labels in the middle and at the end) gives the same partition as the compacted input, with `nb <= m` asserted.
- **(c) `mark` is idempotent.** Marking an element already marked since the last split is a no-op. It costs one compare: the element is marked iff `loc[e] < first[blk[e]] + nmark[blk[e]]`.
  - [Val12]'s `mark` and the prototype's `RP_MARK` lack this compare. A second mark there advances the block's mark count past the element and mis-splits: the model's `mark(2); mark(2); split()` puts an unmarked element 1 in the split-off part. The literal one-cord S-a plant SIGSEGVs on every DFA compile.
  - With (c):
    - `pcrec_partition_refine_by` is defined for a member list with duplicates;
    - `pcrec_refine_coarsest` is MEMORY-SAFE for any input;
    - its RESULT is the coarsest stable partition only when the input is a function, that is, at most one transition per (tail, label). That is the stated precondition. minimize.c meets it by construction (one `tr[c]`, one EOL view, one END view per state).
  - B1 drills:
    - `mark(e); mark(e); split()` equals `mark(e); split()` on literals;
    - `refine_by` with a duplicated member equals it without;
    - an input with a duplicate (tail, label) pair runs to completion with `nb <= n`.
    The last one is memory safety only, no answer asserted; `make asan` runs it.
- **(d) The tie rule.** On `split`, the SMALLER part takes the new index. On a TIE, the MARKED part takes it. That is the prototype's `M[s] <= P[s] - j`. Either tie choice is correct (Hopcroft's argument needs only "new index <= half"), but B1's literal drills pin intermediate block numbers, so the text fixes one.
- **(e) Canonical numbering** (`pcrec_partition_canon`): blocks ranked by LOWEST element. B1 drill (i) asserts it on literals. This is S-c's red net (READINESS-5).

**Storage is the caller's.**
- `pcrec_partition_init` takes a caller array of `pcrec_partition_words(n)` ints. So a 256-element byte partition (the later `refine_by` caller) can live on the stack, exactly as `refine_by`'s `remap[256][2]` does today.
- `pcrec_refine_coarsest` allocates its arrays from the CALLER's open `Scope`; it has no scope of its own.
- [r128 READINESS-6] **The allocation shape**: each scope allocation goes into a PLAIN LOCAL (`int *st = pcrec_scope_malloc(sc, ...)`), and the local is then handed to `pcrec_partition_init(&B, n, st)`. Never write `p->field = pcrec_scope_malloc(...)` or `(R).E = pcrec_scope_malloc(...)` (the prototype's `RP_ALLOC` shape). `tests/core/scratch_builder_check.py`'s L4 rule is a line regex (`SCOPE_STORE`, :376) that flags ANY scope result stored into a struct field, so the prototype's shape reds core.
- **No comment or string in partition.c may contain the text `malloc(`, `calloc(`, `realloc(` or `strdup(`.** tests/resource Section 0's raw-allocation census greps `\b(malloc|calloc|realloc|strdup)\s*\(` over comments too, and a hit would add partition.c to its file set. (`pcrec_scope_malloc(` does not match: there is no word boundary inside it.)
- Consequences:
  - no new raw allocation site (Section 0's file-set manifest unchanged);
  - no new `pcrec_scope_open` (scratch_builder_check.py's `MIN_SCOPE_OPENS` site list unchanged, and S3595's `SAB_REACH_POP` `src/opt/minimize.c|pcrec_scope_open\(|1` unchanged);
  - S3599 still anchored at minimize.c's one `pcrec_scope_close`.

**Canonical numbering is the primitive's, and it is ONE rule for every caller**: blocks ranked by lowest element.
- It is today's minimizer rule (`seq`).
- It is today's `refine_by` rule ("refine_by renumbers in byte order", dfa.c:338: a class's id is the rank of its lowest byte).
- It is `pcrec_clskit_atoms`' rule (clskit.c:492-496: "numbered by first occurrence over bytes 0..255").
- So canonical output is a property of the primitive, and "the ids are first-occurrence" stops being a comment in each caller.
- In B2, the kept rebuild's `seq` re-ranks the primitive's output and gets the same numbering, so B2's bytes do not depend on (e). B1's drill is what binds (e).

**Seam as text** [r128 READINESS-1: rev 0 put a paraphrase in quotation marks].
- The owner's words (Frank 2026-11-04): "act (even if we never actually implement) as though we create an intermediate text format that this is sent to and reread by a different process".
- `PcrecRefineIn` is four int arrays and three counts, and the output is one int array. B1's test feeds it from a literal.

**Which alphabet refiners it serves** (arch S10 asks):

| refiner | today | served? | why |
|---|---|---|---|
| `refine_by` (dfa.c:122; called :352 NFA class sets, :355 live context sets, :362 island high half) | per call: a 256-byte loop and a `remap[ncls][2]` table, renumber by lowest byte | **YES, LATER: [REFINE-BY-PRIM]** [r128 rulings] (not in this build) | the same operation (split every block by one member set) with the same canonical numbering; after B1+B2 it is 37-45% of the remaining compile on the witnesses (r128 COMPLEXITY-2 re-measured rev 0's 41-42%). But through the primitive each call still pays its 32-byte bitmap enumeration plus |set| marks, so the naive form REGRESSES wide sets (`[^a]{0,31000}` 75.0 -> 94.7 ms); the required shape is the DEDUPE of repeated sets (below) |
| `ctx_atoms` (:381) | groups classes by context membership vector, atoms SORTED by vector value, with the empty vector present even when unrealized | NO | [r128 COMPLEXITY-5: reason corrected] its numbering contract is by key VALUE (sorted), not by lowest element, and its `atomvec` values are themselves output; expressing it through the primitive needs a key sort after, a second rule beside the primitive's. (Rev 0's "universe at most 16 atoms" was wrong: the elements are the ncls byte classes plus the island's nchr atoms; 16, PCREC_MAX_CTX_ATOMS, bounds the BLOCKS.) Cost Θ((ncls + nchr)·(nctx + 16)), nothing superlinear |
| `island_atoms` (:504) | segments of the code space between cut points, grouped by set-membership vector; the vectors are themselves output (`chrvec`) | NO | its universe is intervals over 0x80..0x10FFFF, not elements; the vectors must be computed anyway for `chrvec`, after which grouping is a lookup; the primitive would add work, not remove it |
| `pcrec_clskit_atoms` (src/gen/clskit.c:492-523) [r128 COMPLEXITY-5: added] | the shared byte->atom table over `nset` byte sets: an atom is a distinct per-byte SIGNATURE, interned by `intern_records`, numbered by first occurrence over bytes 0..255 | NO | the per-byte signatures are needed anyway to build each class's 64-bit atom mask (clskit.c:517-521), so grouping is a by-product of work it must do (island_atoms' reason); the primitive would add work. Same canonical rule, so a future change of mind is answer-free |
| a checker's own sets (../checkers/checkers.md §3.5's "fourth `refine_by` call kind") | not built | YES when built, through [REFINE-BY-PRIM] | it is a `refine_by` call; the checker's sets are exactly the repeated-set multiset the dedupe serves (r128 "Freeze drift") |

### The op-list seam (../checkers/checkers.md "The refinement input"; [ENG-TDFA]; not built)

**What a label is.** A transition's LABEL is whatever makes two transitions interchangeable.
- Today minimize.c interns label = column: 0..ncls-1, EOL = ncls, END = ncls+1.
- When transitions carry operation lists, minimize.c interns label = (column, op-list id). That is a dense id from a small table, or `column * nops + opid` when that fits.

**Why partiality is enough.** Take two states whose `a`-transitions reach equivalent blocks with different operations. They then sit in different `(a, ops)` cords, and neither has the other's label, so partiality splits them. That is exactly ../checkers/checkers.md's rule (verbatim): "Two states with equal targets and different operations never merge".

**Accept-side operations.** Final ops, and the accept record compared via `accept_same` (../checkers/checkers.md rev 1 :357), enter the INITIAL partition the same way the accept value does: as further refining sets, or a caller-built `init`. They never need a primitive change.

**The contract clauses still hold.** By contract (b), an interned but unused (column, op) label makes no cord.

Zero lines in `partition.c` change for tags; that is goal 4's test.

## THE GATE and every check that binds the replaced code

Found by `grep -rn "minimize\|pcrec_minimize_dfa" tests scripts`, by the arch note's PR-1 row (critics.md rule A3 anchor map), and [r128 READINESS-9] by `grep -rlE "K25|rps3c|state_sig|has_end|refine_by|Moore|minimize.c" docs src tests scripts tools`.

| binding | what it reads | effect of this change |
|---|---|---|
| `scripts/emit_sweep.py`, two invocations [r128 READINESS-7], both on COMMITTED unit tips: (1) `python3 scripts/emit_sweep.py --ref <B1-tip> --tree-rev <B2-tip>` (default `--streams` = all EIGHT: c-default, c-vm, emit-ir, composition, dumps, facts, emit-ir-auto, stderr; the tool's own `--help` still says "six"); (2) the same with `--variant all` (needs `--ref` and `--tree-rev`, excludes `--bin`; runs `--bases byte,utf8` by default; composition is not run per variant) | emitted bytes, refusals, notes on stderr | THE GATE: movers 0, asymmetric 0, every floor met, on both. Rev 0's prototype passed c-default + composition |
| `make test-axes` | answer identity under every deny/force flag and the engine axis | must pass unchanged |
| `tests/codegen/run_codegen_tests.sh`, section "DFA minimization (src/opt/minimize.c)" | `(?:get|post|put|delete|patch)` table <= 200 entries; the VM prefilter's same check | unchanged numbers; rerun |
| S3599 (`tests/mech/sabotages/S3599_minimize_scope_left_open.sh`) | `SAB_BEFORE='    pcrec_scope_close(&sc);'` in minimize.c | stays valid if minimize.c keeps its one scope and its close line text; `python3 scripts/m6read_check_sab_anchors.py` after the edit; [r128 READINESS-10] RUN by id (its detection, `check_closed` refusing, now runs through the new code) |
| S3595 (`SAB_REACH_POP="src/opt/minimize.c|pcrec_scope_open\\(|1"`) | count of scope opens in minimize.c | stays 1 (the primitive opens none); `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` (C-58: the anchor checker does not read REACH_POP). REACH_ONLY is right for THIS row only: it plants nothing |
| `tests/core/scratch_builder_check.py` | scope-open site list (comment :684-687), `MIN_SCOPE_OPENS = 4`; L4 `SCOPE_STORE` (:376) | unchanged site list (no new open); partition.c and the new minimize.c use the plain-local allocation shape (contract §"Storage", [r128 READINESS-6]) |
| `tests/resource/run_resource_tests.sh` Section 0 | file-set manifest of raw allocation sites (comments included) | unchanged: partition.c holds no raw allocation TEXT, comments included |
| `tests/core/alloc_check.c` W7 (`make test` via test-alloc) [r128 READINESS-9 (2)] | fault-injection trial points "in minimize's scope" (:1058-1062), `W7_SCOPE_STRIDE 4` justified by "the scope window's points all fail inside the same few minimize tables" (:277-283), `min_total` from a measured 528 (D110) | B2 replaces Moore's 6 scope allocations with ~17 (the prototype's count); each is a new fault point whose unwind must be clean (pcrec_refine_coarsest returns on a NULL from the scope and minimize.c's existing failure path unwinds the scope). A FLOOR, so it cannot go red by rising; the build re-reads the stride comment's "same few minimize tables" claim and updates it if the measured trial count moves |
| tests/resource K7_CPU (:92-106) and every cell under it, SIZECAP_CPU (:431-476) and every cell under it | CPU budgets calibrated BY Moore's cost | decided by §"Budgets, re-timed" [r128 READINESS-2] |
| the new witness section (§"Witnesses") | CPU per compile + `RX_ENGINE_SEL "forced"` | added in B2 |
| S337 / S3034 | `ctx_atoms` / `island_atoms` | untouched (those refiners are not served) |
| `run_wordctx_identity.sh` + S71, the `PCREC_NO_WORDCTX` knob in eqclasses [r128 READINESS-9 (3)] | eqclasses' per-set refinement | untouched by B1+B2; a binding reader of [REFINE-BY-PRIM] (the knob stays at the per-set call) |
| K25 (`docs/dev/known_issues.md` "## K25 — OPEN") and the K7_CPU battery entry "riding K25" [r128 READINESS-9 (1)] | the defect this row fixes | B2 CLOSES K25 in the same change, with the witness numbers; re-reads the riding entry and closes or re-files it by its own text |
| comments naming deleted code [r128 READINESS-9 (5)] | prose | B2 updates: `src/core/internal.h:2392-2397` (FNV-1a "open-coded at 9 sites in two files (dfa.c's dhash, minimize.c's signature hash)": minimize.c no longer hashes); `src/opt/dfamemo.c:152-155`; `src/opt/scanedge.c:199`, `:746` (minimize.c as a comparison); `docs/testing.md` (its minimization/K25 mentions; found by the grep above); `tests/cli/run_cli_tests.sh:2216` and `scripts/cls_identity.py:353` (K25 as a reason: prose, updated to say it is closed). `tools/review/out/*.tsv` list `state_sig`: generated, left to their next regeneration |
| `src/opt/CLAUDE.md` [r128 READINESS-8] | prose; **7 bytes of headroom** (12,281 of 12,288, `make test` test-claudemd-size) | B2 SHORTENS the minimize.c entry (detail moves to `src/opt/NOTES.md`); `src/ir/CLAUDE.md` (8,394 B) gains partition.c's line in B1 |
| no row binds `refine_by` or `eqclasses` (arch C-69) | | [REFINE-BY-PRIM] adds its rows |

### Sabotage rows (ids "the next at landing")

[r128 READINESS-4, -5, -3, -10]

- **S-a (B1 primitive half + B2 minimize half): labels ignored.**
  - The plant: `pcrec_refine_coarsest` initialises the cords as ONE cord [0, m) instead of one per nonempty label.
  - Mechanism, with contract (c) built: tails repeat inside that cord, idempotent marks absorb the repeats, and the result UNDER-REFINES. States with different per-column targets merge.
  - Measured by r128 (readiness.md READINESS-4, plant 2, the prototype with mark made idempotent): `ab|cd` gives subject `cd` -> nomatch (want match) and `cb` -> match 0 2 (want nomatch); 5 of 6 small patterns' emitted C differ.
  - Red: the harness corpus (answers, `make test`), plus `partition_check` drill (ii) (pair-table mismatch).
  - Without (c), the same plant SIGSEGVs on every DFA compile. It would still be red, but for the wrong reason: the row then certifies the mark guard, not the labels.
- **S-b (B2): larger half processed.**
  - The plant: `pcrec_partition_split` gives the new index to the MARKED part regardless of size.
  - It is still correct, so no answer moves, but the cost goes quadratic on chains.
  - Red: the new tests/resource witness section. This row is the witness's reach proof ([MECH-REACH]): without it, a witness that stopped reaching minimization would pass forever.
  - Its measured CPU is in the witness table (rev 1 re-measured; r128 measured 6.09 s / 8.99 s at 30000).
  - RUN SOLO: under mech a load-guard INCONCLUSIVE does not count as "checks failed" (run_sabotage_matrix.sh's `score_arm`), so a contended box would score it not-DETECTED.
- **S-c (B1): canonical numbering by highest element.**
  - The plant: `pcrec_partition_canon` ranks blocks by HIGHEST element.
  - Red: `partition_check` drill (i), which asserts lowest-element numbering on literals (core arm, `make test`).
  - Not codegen and not emit_sweep: in B2, the kept rebuild's `seq` re-ranks, so no byte moves. r128 ran the dfa.c analogue: codegen 352/352 pass and answers 216/216 unchanged, so those nets cannot score it. emit_sweep is still the GATE that would catch a numbering change at [REFINE-BY-PRIM], but a mech row needs a `make test` arm.

The gate RUNS the rows [r128 READINESS-10]:
- B1: `bash tests/mech/run_sabotage_matrix.sh S<a> S<c>`.
- B2: `bash tests/mech/run_sabotage_matrix.sh S<a> S3599`, then `bash tests/mech/run_sabotage_matrix.sh S<b>` alone on a quiet box.

Each row's verdict is read as DETECTED. `REACH_ONLY=1` is additionally run for S3595's reach population only.

## Witnesses (tests/resource)

**What tests/resource does today.** It sets absolute CPU budgets per compile through `scripts/watchdog -c`. `tests/lib/load_guard.sh` turns a 123/124 kill into INCONCLUSIVE when the 1-minute load / nproc ratio exceeds `LOAD_GUARD_RATIO` (default 2.0). The new section uses exactly that shape, with no new mechanism.

[r128 READINESS-3] Witnesses are sized at 30000, near the DFA state cap (`--engine=dfa` refuses at 32768: ">32000 states"). That size keeps the S-b plant over the bound by at least 6x. All CPU figures below are rev 1 measurements on this box (§"Budgets, re-timed" for the commands); S-b is the readiness critic's one-line plant of the prototype, relinked against this tree.

| witness | flags | base (Moore) CPU | prototype CPU | S-b plant CPU | bound | reach probe |
|---|---|---|---|---|---|---|
| `[a-z]{0,30000}` | `--engine=dfa` | 20.76 s | 0.05 s | 8.64 s | 1 s CPU | `RX_ENGINE_SEL "forced"` (no `rx_forward_next_state`: scan edge collapsed the chain) |
| `(?:a|b){1,30000}` | `--engine=dfa` | 13.60 s | 0.05 s | 5.66 s | 1 s CPU | `RX_ENGINE_SEL "forced"` |
| `(?:get|post|put|delete|patch){1,1000}` reverse machine MERGES (28,001 -> 26,001 at k=2000) | `--engine=dfa` | 1.84 s (rev 0, auto, k=1000) | 0.36 s (rev 0) | | none: see below | |

Medians of 3 (`docs/design/dfa_engine/min_fast/wit_r1.tsv`, its header has the command; load 2.5-3.6). At 16384 (rev 0's size) S-b took only 1.71-1.80 s on `(?:a|b)`, the 1.85x margin r128 flagged.

- **The bound is 1 s CPU**, Frank's "at least under a second".
  - The fixed code is 20x under it on both rows (0.05 s), so even ubuntubudu's 2.6x slower core leaves about 7.7x.
  - Moore is 13.6-20.8x over it.
  - The S-b plant is 5.7x over it on `(?:a|b)` and 8.6x over it on `[a-z]`. The SECTION reds if either row fails, so S-b's reach margin is the larger one, 8.6x. That holds even on a box 2x faster single-core than the 7700X, which is the case r128 READINESS-3 raised.
  - It is not a growth ratio. Post-fix compiles of 20-70 ms are dominated by process start and page faults, so a doubling ratio is noise. An absolute CPU bound under the load guard is what the section already trusts.
  - Unmeasured default label: none needed; the bound is the owner's sentence.
- **`--engine=dfa`** keeps the witness from drifting to the VM. Auto abandons the DFA past `--max-auto-dfa-elems` (census NP-3).
- **The reach probe** [r128 READINESS-11] is the artifact's `#define RX_ENGINE_SEL "forced"` line: the DFA route was taken, and minimization runs on every DFA built.
  - Rev 0's probe, the artifact carrying `rx_forward_next_state`, FAILS on `[a-z]{0,16384}`, before and after the change. [OPT-5] scan edge (internal.h:8115, right after minimization) deletes the single-class chain, so no transition table is emitted. tests/cli/run_cli_tests.sh:2220 records the same collapse.
  - That minimization is ON THE PATH is S-b's job, not the probe's.
- **The merging shape is NOT a witness** here. After the fix, its compile is 75% `wdrain`/`wclose` (src/facts/kset.c, perf on the prototype), a separate quadratic. It is the B1/B2 identity drill's large case instead.
  - [r128 COMPLEXITY-4] kset is quadratic on a NON-merging shape too: the quoted-string idiom `(?:[^"]|\\"){1,n}` (3.7x per doubling, 60% `wdrain`). Both shapes are [KSET-QUAD]'s witnesses, not this row's.
- The census's other witnesses (`((a)|ab){4000}c`, `(?:\d{1,64}){1,64}`) stay over 0.2 s after the fix, because of subset construction (NP-2). They belong to [SUBSET-WIDE]'s witness, not this one.

## Budgets, re-timed [r128 READINESS-2]

Rev 0 said: lower both budgets to "~3x the slowest legitimate case" (~0.2-0.3 s). That would red the suite. The slowest K7 cells are already ~0.29-0.43 s, and they are not minimization: they are the auto route's budget fallback. Rev 1 re-timed EVERY cell under each budget, on a build of today's tree and on the B1+B2 prototype.

**Command.** A timing wrapper (`twrap.sh`: `/usr/bin/time -f '%U %S %x'` around `TWRAP_REAL`, appending the CPU and argv to a log) is passed as `PCREC`:
- `PCREC=$S/bin/twrap.sh bash tests/resource/run_resource_tests.sh`, under `scripts/boxlock run --label minfast2-retime`;
- once with `TWRAP_REAL=build/pcrec` (this worktree, `nice make -j2`, tree d8fb0df66), and once with `TWRAP_REAL=$S/probe/pcrec_vl` (`mkprobe.sh` against the same build);
- the REFCAP cell is built inside the script from sources, so the wrapper does not see it. It was timed separately: the same `gcc -O1 -DPCREC_MAX_EMIT_BYTES=100000` build of the tree's sources, and of the sources with the prototype's minimize.c.

**Results.**
- Both runs: 42 PASS, `checks failed: 0`, `checks inconclusive: 0`.
- Load 2.1-4.2 (16 cores).
- Every call is in `docs/design/dfa_engine/min_fast/retime_r1.tsv`, with its budget.

| budget | cells | slowest today (Moore) | slowest after (prototype) | which cell is slowest after |
|---|---|---|---|---|
| K7_CPU (45 s) | 33: Section 1's 11 shapes, k59premul, sizecap-default x3, opt42-tripwire, pfdrop x12, wording x2, auto fallback, wording state-cap, sizecap-fprefilter (REFCAP) | 20.45 s `[a-z]{0,30000}` | **0.43 s** `a{65535} --engine=dfa` (the wording cell; it was 0.43 s today too: it is not minimization) | then 0.28 s `a{65535}`, `a{20000}` (auto fallback); every minimization cell is 0.02-0.12 s |
| SIZECAP_CPU (180 s) | 4: size_moved rows 1-2, refusal + `--max-emit-bytes` raise | 13.55 s | **0.11 s** `(?:[a-z][0-9]){1,13000}` (refusal path) | |
| REFCAP cell (under K7_CPU) | 1 | 2.14 s (3 runs: 2.13-2.15) | 0.02 s | |

Not under either budget, and not changed: the two k67 cells (`K67_CPU`, 0.12-0.20 s both sides), and the four enomem cells (wall `K7_SECS` only).

**The decisions.** None of them fires the STOP rule: each lowered budget holds with a wide margin on every cell.

- **K7_CPU: 45 s -> 10 s** in B2, the SAME commit as the new minimizer. Under Moore, 10 s would red five cells (`[a-z]{0,30000}`, `a{0,25000}` and three `(a|b){1,30000}` deny-flag cells).
  - 10 s is the file's own revisit target: "SHOULD COME BACK DOWN to ~10 s, which is what the construction side alone would need" (`run_resource_tests.sh:104-105`).
  - Margin over the slowest cell after (0.43 s):
    - 23x on the dev box;
    - about 9x on ubuntubudu (0.43 s x 2.6 = 1.1 s);
    - still about 4x under the >2x `make -j12` inflation the header records.
    That is above the file's ~3x convention on the slowest box the suite runs on. The CI runner is unmeasured; 10 s tolerates a runner 8x slower than the 7700X before the convention is breached.
  - K7_CPU stays a RUNAWAY ceiling (Section 1's feature under test), not a performance budget. The performance assertion is the new witness section's.
- **SIZECAP_CPU (180 s) and SIZECAP_SECS: DELETED.** Its loop uses K7_CPU/K7_SECS again.
  - The separate budget exists for one reason, recorded in its [SIZECAP-CPU] comment (`run_resource_tests.sh:431-476`): row 1's refusal path does "two minimizations, not one", and that is Moore's cost.
  - After B2 the slowest of its four cells is 0.11 s: 90x under 10 s on the dev box, and about 35x on ubuntubudu.
  - The comment's own scoping argument ("The fix is scoped to this loop rather than raising K7_CPU itself") is moot once the shared budget is lower than the special one was.
  - Deleting a special case is the benefit; that comment block moves to the file's history as the record of why it existed.
- **Readers of the two numbers**, found by `grep -rn "K7_CPU\|SIZECAP_CPU\|45s\|45 s" tests/resource tests/lib docs/testing.md`. B2 updates every one:
  - `run_resource_tests.sh`: the header usage lines :51-53, the K7_CPU comment :92-105 (rewritten with this measurement), the [SIZECAP-CPU] block :431-476, and the REFCAP cell's margin comment :1070-1100 (its "3.99x to 24.6x" becomes this cell's 0.02 s against 10 s);
  - `tests/lib/load_guard.sh` :7 and :33;
  - `docs/testing.md` :3292 ("45s compile-CPU cap"), :3301 and :3337.
- **K7_SECS (120 s wall) and K7_MEM are unchanged.** They were not set by minimization.

## Build units (in order; each its own commit set, each gated alone)

### B1. The primitive, dark

**Adds**:
- `src/ir/partition.c` (both layers, with the contract clauses (a)-(e) and the allocation shape of §"The primitive");
- its declarations;
- `tests/core/partition_check.c`, wired into `run_core_tests.sh`.

**`partition_check`'s drills**:
- (i) refinable-partition drills (mark/split/canon on literals): the tie rule (d), canonical numbering (e), an all-marked block (a), and mark idempotency (c), with `nb <= n` asserted after every split;
- (ii) `pcrec_refine_coarsest` vs the pair-table reference:
  - every partial DFA over n <= 6 with labels <= 2, exhaustive where it fits;
  - seeded random machines up to n = 64, with multi-block initial partitions, self-loop (view) labels, and unused labels (b);
- (iii) a duplicate-(tail, label) input that runs to completion with `nb <= n` (memory safety only; `make asan` covers it);
- (iv) one large chain (n = 20,000) answered in under 0.1 s CPU.

No caller yet. Deletes nothing. Adds S-a's primitive half and S-c.

**Gate**: `make strict`, `make test`, `bash tests/mech/run_sabotage_matrix.sh S<a> S<c>` (DETECTED each), and `python3 scripts/m6read_check_sab_anchors.py`.

### B2. Minimization through the primitive

**In `pcrec_minimize_dfa`**:
- build the initial partition by bit-set refinement (deletes the key list :93-138);
- build the transition list: labels are the columns, EOL, and END always. This deletes `has_end` :79-82 and the END-omission comment :49-60, and not dfa.c's own `has_end`.
- call `pcrec_refine_coarsest`;
- keep the rebuild block :184-237 verbatim; its `part`/`nparts` are now the canonical output.

**Deletes**:
- Moore's loop :140-182;
- `state_sig` :39-62;
- the signature hash table and the `keys` copy;
- the rps3c plain-int-loop comment (no key compare remains; it is the only rps3c reader in src/).

Same `Scope`, with the plain-local allocation shape.

**Adds**:
- the tests/resource witness section (§"Witnesses");
- rows S-a (minimize half) and S-b;
- the budget changes of §"Budgets, re-timed", with the measurement written in each comment.

**Closes** K25 and updates the readers in the gate table's READINESS-9 rows (comments, src/opt/CLAUDE.md, src/opt/NOTES.md).

**Gate**:
- the two emit_sweep invocations of the gate table (REF = B1's commit), movers 0 on both;
- `make test-axes`;
- `make test`;
- `bash tests/mech/run_sabotage_matrix.sh S<a> S3599`, then S<b> solo, DETECTED each;
- `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` for S3595;
- `python3 scripts/m6read_check_sab_anchors.py`;
- the reach count re-run (`reach.py`), recorded in the report;
- tests/resource re-run on the B2 build, with every cell's CPU recorded against §"Budgets, re-timed".

### B3. `refine_by` through the primitive: NOT IN THIS BUILD; see [REFINE-BY-PRIM] [r128 rulings]

Rev 0's text, kept as the starting point of that row:

> `eqclasses` keeps ONE `PcrecPartition` over the 256 bytes (stack storage) for the whole function, calls `pcrec_partition_refine_by` with each set's member list, and writes `clsmap`/`ncls` from `pcrec_partition_canon` once at the end; the island's high-half split is the same call. Deletes `refine_by` (dfa.c:119-133). Adds S-c. Gate: as B2 (REF = B2's commit), plus perf on the witnesses showing the class step's share fall from 41-42%.

Its **prerequisites**, stated here and not designed in full:

- **The required shape is the DEDUPE of repeated sets** [r128 COMPLEXITY-2].
  - As written, B3 REGRESSES wide byte sets: `[^a]{0,31000}` goes from 75.0 to 94.7 ms (+26%). Every call still pays its 32-byte bitmap enumeration plus |set| marks.
  - The general form: skip a set identical to one already applied, since refinement is idempotent. In the eqclasses caller, or as a caller contract ("callers pass distinct sets, or the primitive dedupes").
  - r128 measured -22% to -27% on all four shapes, with identical output.
  - The no-regression gate names a wide-set witness, `[^a]{0,16384}` (and `[^a]{0,31000}`): no regex slower.
- **The island fix** [r128 SOUNDNESS-1, -2].
  - Under "write clsmap once at the end", `d->isl_na = d->clsmap[0x80]` (dfa.c:363) and the `rep[]` build (:366) would read a stale clsmap. That miscompiles every island machine: `(*UCP)\bé\b -e utf8 --engine=dfa` on " é" gives `nomatch` against today's `match 1 3` (this rev's premise test confirms today's answer).
  - The row's text must say that `isl_na` and `rep` are read AFTER `pcrec_partition_canon`. It must also grep every in-function reader of the deferred field.
  - Its gate must name a sweep that can SEE island machines: the default `--ref-bin/--bin` sweep is byte-base only and was blind to it; the `--variant` leg runs `--bases byte,utf8`.
  - Add a sabotage row "isl_na read before canon", whose red is that leg.
- **S-c's red net** [r128 READINESS-5] is B1's `partition_check` (already built by then), not codegen or emit_sweep.
- **Binding readers**: `run_wordctx_identity.sh` + S71, and the `PCREC_NO_WORDCTX` knob (src/ir/CLAUDE.md: a knob sits at the analysis's ACTION, the per-set call).

**Order rationale**: B1 comes before B2, so the primitive is proved against its definition before any machine depends on it. B2 alone meets goals 1, 2, 4 and 5, and goal 3's B2 count. [REFINE-BY-PRIM] is a separate site whose identity proof, island hazard and cost shape are its own.

## Unlocks (filed with triggers, not built) [r128 COMPLEXITY-6]

- **Island machines minimized** (dfamemo.c:156, ../ucp_design.md §3.1 GEN-3).
  - The primitive takes any label count, so an island machine's `ncls + nchr` columns are just labels.
  - It MOVES bytes (island machines shrink), so it is not this row.
  - Trigger, a named measurement: mincensus's method run over the `-e utf8` corpus rows, counting island machine states before and after a scratch minimization (`mkprobe.sh`'s MINPROBE line on a copy that drops the `!d->island` guard). Its abi bump goes by ritual.
- **Dedupe of repeated refining sets**: this is [REFINE-BY-PRIM]'s required shape (above), not a separate unlock.
  - It serves every refiner fed a multiset of sets: eqclasses, the checker's fourth call kind, and clskit's `nset` sets.
  - Trigger: [REFINE-BY-PRIM]'s wide-set witness, which is already measured as regressing without it.
- **Equivalence of two machines** (the checker mechanism's equivalence tool).
  - The coarsest partition of the disjoint union, with the two start states compared, is a classic use of the same call.
  - Trigger: the tool row's own measured need. The tool's design is a schedule event, not a trigger, and this note does not file one for it.

Cross-reference (not an unlock): [AUTOMATON-KIT]'s "ONE partition refinement" is this primitive, and the kit's Hopcroft entry is satisfied by `pcrec_refine_coarsest`.

## Prototype (how the measured claims were made)

`bash docs/design/dfa_engine/min_fast/mkprobe.sh TREE $S/probe` builds two scratch compilers from TREE's `build/obj`. No file under TREE is written.
- `pcrec_probe`: B's minimizer plus the MINPROBE line.
- `pcrec_vl`: the prototype block spliced in before Moore's loop. `MINFAST_MOORE=1` runs the old loop in the same binary.

**Timings**: `/usr/bin/time -f %U+%S $S/probe/pcrec_vl [--engine=dfa] -o $S/v.c --pattern P`, with and without `MINFAST_MOORE=1` (`timings.tsv`). Output files were compared with `cmp` after normalizing the header name: identical on all five witness patterns.

**The prototype's B partition** uses [Val12]'s split rule and starts at block 1. [r128 SIMULATE-4] It diverges from the rev 1 TEXT in nine ways, all answer-neutral (simulate.md). The ones that matter for the build:
- it lacks mark idempotency (c);
- it keeps `has_end`;
- it uses Moore's key list for the initial partition;
- it shares one mark array between the two partitions.
The build follows the TEXT.

## References

[Hop71], [VL08], [Val12] (entries in REFERENCES.md, added with rev 0); [NF25] (existing).
