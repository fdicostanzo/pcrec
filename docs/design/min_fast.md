# DFA minimization in n log n, as the one partition-refinement primitive ([DFA-MIN-FAST] step 2, PR-1): design
STATUS: PROPOSED rev 0 (lane minfast, 2026-12-01). Design only; the build is a later lane after a design critic round. Build go: owner 2026-12-01, "min-fast-go: go".
TREE: base B = 6460ba642 (main at the lane's start). Every `path:line` below is at B. Every number carries its command; scratch under `$PCREC_TMPDIR/scratch/minfast/`; evidence committed in `docs/design/min_fast/` (its CLAUDE.md lists it).

## Architecture note (paragraph form)

Below the trigger (`.claude/skills/pcrec-architect/SKILL.md` §2, §5 last part): ONE decision site, the refinement loop inside `pcrec_minimize_dfa` (`src/opt/minimize.c:75`, loop :140-182; found by `grep -rn "pcrec_minimize_dfa" src cli lib`, which names one caller, `pcrec_build_min_dfa` at `src/opt/dfamemo.c:156`), and one shared primitive the ACCEPTED graph-form architecture note already proposes. Class: SHARED, register row PR-1 (`docs/design/graph_form_arch.md` site S10, "Register rows looked up" row PR-1: "one partition-refinement primitive ... rides [DFA-MIN-FAST]"). Register rows matched in `docs/dev/guide/architecture.md`'s ride-along register: NONE (`grep -n "minimize\|refine_by\|partition\|dfa.c\|PR-1" docs/dev/guide/architecture.md` hits no register row 1-51; PR-1 is a PROPOSED row that lives in the graph-form note until the manager registers it). No remodel lands first: the site is one function in one file whose only input is a built `Dfa` and whose only output is the same `Dfa` with fewer states; the primitive is added beside it, the loop is replaced in place, and the renumber-and-rebuild code after the loop (:184-237) is kept verbatim. The arch note's own ruling agrees: "Remodels that land first: None" (RM-1 became PR-1, riding this row).

## Goals (ranked; the first wins a conflict)

1. **Zero movers** (who: every user, every pin). Every emitted byte identical to B over the whole sweep population: `scripts/emit_sweep.py` against REF = the unit's base reports `movers=0 asymmetric=0` on every stream it runs, and `make test-axes` is answer-identical. No abi event, no spec hunk.
2. **Minimization stops being quadratic** (who: users compiling large counted repeats; Frank 2026-11-13, "It should be microseconds or at least under a second"). `pcrec_minimize_dfa`'s cost is O(m log n) in the machine's defined transitions m and states n. Measurable form: on the witnesses below the whole compile is under 0.1 s CPU where B takes 4-20 s (B/new ratio at least 50x), and minimization's own self share falls from 98% to under 15% of the compile (perf self, the census's method).
3. **One partition-refinement primitive** (who: maintainers; "One question, one primitive, from the second caller"; arch note PR-1). One plain function over a plain partition, not private to dfa.c or minimize.c, with at least TWO callers at the end of the build: the state minimizer and the byte-class refiner `refine_by`. Measurable: `grep -c` of hand-written refinement loops in `src/` goes from 2 (Moore's loop, `refine_by`'s remap) to 0.
4. **The seam takes a per-transition operation list without a rebuild** (who: [ENG-TDFA] / graph form U5; `docs/design/graph_form.md` "The refinement input": "PR-1 takes op lists as input"). Measurable: the primitive's input names transitions as (tail, LABEL, head) with the label an opaque caller-interned int; adding op lists changes only how minimize.c interns labels, zero lines in the primitive.
5. **Each slow phase gets a compile-time witness** (Frank 2026-11-13). A tests/resource section that FAILS on B's code and passes on the new code with at least 10x headroom each way, load-guarded like its neighbours.

Non-goals: minimizing island machines (a mover: §"Unlocks"); trimming unreachable or dead states (a mover); the other census phases (NP-2..NP-6, their own rows); [AUTOMATON-KIT]'s plain automaton type, product, complement or reachability; building tag op lists.

## Standing questions

1. **Measurement regime: RELEVANT.** Every number is single-threaded compile CPU (user+sys of the child, `/usr/bin/time -f %U+%S`), Linux dev box (Ryzen 7700X), gcc 15.2 `-O2 -g` build, glibc, load average 1.2-2.3 from other sessions. CPU, not wall, so load moves it little (tests/resource's `load_guard.sh` records a measured >2x inflation only under a real `make -j12` mix). No regime flips a decision here: the effect is 50-300x on the witnesses, and the identity goal is not a measurement. The one place a regime matters is the witness bound (§"Witnesses"): it is CPU, watchdog-enforced, and INCONCLUSIVE rather than FAIL under load.
2. **The independent control: RELEVANT.** (a) Byte identity is checked against a REF binary built by `emit_sweep.py` from `git archive` of the unit's base: Moore's code, which shares nothing with the new refinement except the kept rebuild block (:184-237), and that block is exactly what the identity argument says is a function of the final partition alone. (b) The primitive's own check (`tests/core/partition_check.c`, unit B1) compares against a pair-table reference written from the DEFINITION of the coarsest stable partition (mark every pair distinguishable until fixpoint, O(n^2 k) on n <= 64), sharing no code with either Moore or the new algorithm. (c) The witnesses' bound is a fixed CPU number checked by `scripts/watchdog -c`, not a number the code under test reports. Population (K35): the sweep counts its own population (7,599 pattern rows, 468 composition files at B; reach 7,023 + 38 producing); the MINIMIZATION population inside it is counted by `docs/design/min_fast/reach.py` (14,911 calls, 1,248 of them merge states; below), recorded here and re-run by the build lane, not gated (harness minimal). Sabotage reach: each new row names the suite that goes red and was run red in this design's prototype where it could be (§"Pins").
3. **What moves when data is regenerated: NOT RELEVANT.** No table, calibration, stamp or generated file is added or read; the change is an algorithm with a proved-identical output. The only numbers that move are tests/resource's CPU budgets (K7_CPU, SIZECAP_CPU), which the build re-measures and LOWERS by their own recorded revisit rule (§"Build units" B2); no emitted byte moves, so no abi event and no docs/spec hunk (`grep -rni "moore\|minimiz" docs/spec` is empty at B).

## TODAY

### How `pcrec_minimize_dfa` works (src/opt/minimize.c)

- **Input**: one built `Dfa` (`src/core/internal.h`, `Dfa` ends :3071; `DState` :2806-2903; `DView` :2800-2804). Read fields: `n`, `ncls`, `natoms`, `tagged` (indirectly), and per state `tr[ncls]` (target or -1 = dead, a PARTIAL function), `eolvar` (-1 = "this state"), `endvar` (-1 = "same as the EOL view", the two-link chain at :2840-2852), `up[natoms].accept` (a `uint8_t` VALUE: 0/1 on untagged machines, a distance-bit set on D164 B3 tagged machines). The NFA lists in `up[].list` are dead here and dropped by the rebuild. Island machines are never passed in (`dfamemo.c:156`, `if (!d->island)`).
- **Initial partition** (:93-138): states keyed by their accept VALUE vector over the atoms, ids handed out in first-occurrence order through a linear list of seen keys (O(n x keys x natoms)).
- **Refinement** (:140-182, Moore): each ROUND re-signs every state as [own block, block of each `tr[c]` or -1, block of the resolved EOL view, block of the resolved END view only if some state has an `endvar` (`has_end`, :79-82; the column is omitted otherwise, a cost decision, :49-60)], hashes the signature (FNV-1a, open addressing, `keys` copy of every signature, plain int loops instead of libc memcmp per lane rps3c's dTLB finding, :148-157), and stops when the block count stops growing. Cost: rounds x n x (ncls+3). Rounds grow with chain depth.
- **Rebuild** (:184-237): classes renumbered by FIRST OCCURRENCE over state index (`seq`, :190-192), i.e. each class gets the rank of its LOWEST member; each new state copied from its class's lowest member with targets mapped through `seq[part[]]`, `eolvar`/`endvar` re-canonicalized against the resolved targets (:212-216); `s0`, `s1u[]`, `s1g[]` remapped (:223-235). Tables are scope-owned (`pcrec_scope_open` :87, `pcrec_scope_close` :238, [ARENA-SCOPES] F1).

**Readers of its output**: `pcrec_build_min_dfa` (dfamemo.c:126; memoizes the minimized machine), whose callers are `src/core/compile.c:405` (attempt machine), :442 (`nedfa`), :462 (optional machines), :3235/:3238 (forward and reverse), :3303; then `pcrec_scanedge_dfa` runs on every machine immediately after (internal.h:8115: "it needs the canonical state set") and the emitters read the tables. Every one of them reads state NUMBERS, so numbering is part of the contract.

### Census numbers (docs/dev/lanes/mincensus_report.md, commands there)

- NP-1: `(?:a|b){1,n}` byte, n = 2048/4096/8192/16384: 0.103/0.258/1.010/4.035 s, p -> 2.0; perf self 97.6% `pcrec_minimize_dfa` (+1.5% its memset) at n=8192, 98.4% at `[a-z]{0,16384}`; `[a-z]{0,n}` p = 2.0 to 6.05 s at 16384; `((a)|ab){4000}c` 1.47 s (59% minimize).
- tests/resource's own header (`run_resource_tests.sh:92-106`): `a{0,25000}` spent 15.3 of 15.4 s in `pcrec_minimize_dfa`; K7_CPU = 45 s was set by that cost, "WHEN THE MINIMIZATION COST IS FIXED THIS SHOULD COME BACK DOWN".

### Premise test (this lane, at B)

`nice make -j2` (box free per `scripts/boxlock status`), then
`/usr/bin/time -f %U+%S build/pcrec -o $S/o.c --pattern '(?:a|b){1,8192}'` = **0.98+0.00 s**; `[a-z]{0,16384}` = 6.07 s.
`perf record -F 1000 ... '(?:a|b){1,8192}'; perf report --no-children`: **98.08% `pcrec_minimize_dfa`**, 1.20% memset, 0.38% `refine_by`. PREMISE HOLDS; the stop rule does not fire.

### What the machines look like (measured, `docs/design/min_fast/mkprobe.sh` then `reach.py`)

An instrumented scratch copy of minimize.c prints one line per call (`MINPROBE n ncls natoms has_end tagged keys0 rounds final defined cells`):
- `(?:a|b){1,2048}`: three machines, each n=2049, ncls=2, rounds=2048, **final=2049 (nothing merges)**; `[a-z]{0,4096}`: n=4097, rounds 4096-4097, final=n; `((a)|ab){1000}c`: n=2002, rounds 1000-1002, final=n. The quadratic witnesses are chains that are ALREADY minimal: Moore spends n rounds proving it.
- Defined transitions are sparse: `(?:a|b){1,2048}` 2,048-2,049 defined of 4,098 cells; `((a)|ab){1000}c` 3,001 of 8,008 on its second machine. The transition function is partial in practice, not only in type.
- Over the corpus (`python3 -I docs/design/min_fast/reach.py TREE OUT/pcrec_probe OUT`, under `scripts/boxlock run`; `reach.log`): 7,599 pattern rows, **14,911 minimize calls, 1,248 of them merge states**, max rounds 4,002, 230 calls on tagged machines, 757 with an END column, 508 with more than two initial keys, 38 with n >= 1000.

## The algorithm, and why this one

**Choice: Valmari's partition refinement for PARTIAL transition functions** ([VL08], in the short program form of [Val12]): two refinable partitions, one of states (blocks) and one of transitions (cords, initially grouped by label), each split by the other, processing only the smaller half of every split. Hopcroft's algorithm [Hop71] is the same idea for a COMPLETE function over a fixed alphabet. Three facts about pcrec's `Dfa` decide between them:

1. **The function is partial, and the partiality is semantic.** `tr[c] == -1` is its own signature value (minimize.c:47): a state with a dead edge never merges with a state whose edge goes to an explicit non-accepting sink. Hopcroft needs a completion; completing with one shared sink would merge exactly such pairs (a MOVER) unless the sink gets a private initial block. Valmari's algorithm takes the partial function as it is: a state with no `a`-transition is simply absent from every `a`-cord.
2. **Cost scales with defined transitions, not cells.** O(n + m log m) in m defined transitions ([Val12]'s bound, READINGS T1) against Hopcroft's O(k n log n) over all k columns. The machines above define about half their cells or fewer.
3. **Labels are opaque.** Cords start as "all transitions with this label", and a label is just an int. The EOL and END views are two more labels (their targets resolved first, as today), and a future per-transition operation list is a LABEL = (column, op-list id) pair the caller interns (§"The op-list seam"). Hopcroft's per-symbol inverse tables have no such slot without widening the alphabet by hand.

Not chosen: Moore with fewer rounds (still O(n^2) on chains); Brzozowski (exponential worst case); Paige-Tarjan (a general relational coarsest partition: more than a function needs); online/incremental minimization (`docs/dev/dfa_online_minimization_study.md`, [NF25]: a different problem, still ending in a full pass).

**Two adaptations of the published program, both required by goal 1:**

- **No trimming.** [Val12]'s program first removes states unreachable from the start and states that cannot reach a final state. pcrec keeps every state (several roots: `s0`, `s1u[]`, `s1g[]`; dead-end states are real rows the emitter numbers). The build omits that step; the algorithm's correctness does not depend on it (READINGS T2).
- **A keyed initial partition, not {final, non-final}.** The initial blocks are the accept-VALUE classes (D164 B3: on tagged machines two different distance sets are two outputs). Built with the primitive itself: start from one block and refine by the set {states whose `up[u].accept` has bit b} for every atom u and every bit b that occurs in the machine (at most 8 x natoms sets, O(n) each). Equal vectors <=> equal on every bit of every atom, so this is exactly today's key equality, with no key list and no hash table. Processing then starts at block index 1 (all blocks but one are splitters), which [Val12] states for a two-block start; READINGS T3 for k blocks.

### Why the output is byte-identical (the proof the sweep confirms)

1. **The rebuild depends on the final partition only.** `seq` ranks classes by lowest member (:190-192); each new state is copied from the lowest member, and every field it copies is equal across a stable class (accept: initial key; `tr[c]` mapped through `seq[part[]]`: equal by stability on label c, including -1 by partiality; `eolvar`/`endvar`: their resolved targets are equal by stability on the EOL/END labels, and the "== own class" tests at :212-216 compare blocks). `s0`/`s1u`/`s1g` map through `seq[part[]]`. Block NUMBERS during refinement never reach the output; only the set partition does. The rebuild block is kept verbatim.
2. **The final partition is unique.** Both algorithms compute the COARSEST partition that refines the initial key partition and is stable under every label with partial semantics (p ~ q implies, for every label a, both undefined or both defined with equivalent targets). Stable partitions are closed under join, so the coarsest is unique (the Myhill-Nerode/bisimulation argument): Moore reaches it as the limit of its rounds; [VL08] proves their algorithm reaches it.
3. **The END column needs no special case.** With no `endvar` anywhere the END label's targets equal the EOL label's, a duplicate label, which splits nothing. So the new code always includes it, and minimize.c:79-82 and :49-60 (`has_end`) are deleted: a cost decision that was right for Moore and is noise at O(m log m) (+n transitions). (Simplification is a benefit on its own.)

**Measured, not only argued**: the prototype (`docs/design/min_fast/vl_prototype_block.c`, built by `mkprobe.sh` into a scratch compiler) against `build/pcrec` at B:
`scripts/boxlock run --label minfast-protosweep -- python3 scripts/emit_sweep.py --ref-bin build/pcrec --bin $S/probe/pcrec_vl --streams c-default,composition --jobs 4 --out $S/sweep` -> self-check PASSED; real run **c-default population 7,599, reach 7,023, movers 0, asymmetric 0; composition 468 files, 38 producing, 88 artifacts, movers 0** (`protosweep.log`, 67.6 s). That population includes all 1,248 merging calls, the 230 tagged and the 757 END-column machines (reach.py, same corpus, same `--features all`). The prototype kept `has_end` as today; the END-always form is READINGS T4.

## The primitive (PR-1)

**Home**: `src/ir/partition.c`, declared in `src/core/internal.h`'s ir section. `ir` because its lowest caller is `ir` (dfa.c's `refine_by`, unit B3) and the layer order is `lib -> core(base) -> enc -> parse -> ir -> facts -> opt -> gen` (src/facts/CLAUDE.md); minimize.c (opt) calls down to it. minimize.c itself stays in `src/opt/` (the arch note: "minimize.c moves to `ir` only when an ir-level caller exists"; the ir-level caller is of the primitive, not of minimization).

**Two layers, one file, plain data:**

```c
/* A refinable partition of the elements 0..n-1 ([VL08] §3; [Val12]'s `partition`). */
typedef struct {
    int  n, nb;          /* elements; blocks in use */
    int *elem, *loc;     /* elements grouped by block; each element's position */
    int *blk;            /* each element's block */
    int *first, *past;   /* each block's [first, past) range in elem */
    int *nmark, *touched; int ntouched;   /* marks per block; blocks with marks */
} PcrecPartition;

size_t pcrec_partition_words(int n);                        /* ints of storage for n elements */
void   pcrec_partition_init(PcrecPartition *p, int n, int *storage);   /* one block */
void   pcrec_partition_mark(PcrecPartition *p, int e);
void   pcrec_partition_split(PcrecPartition *p);            /* marked part splits off; the SMALLER part takes the new index */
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

- **Storage is the caller's.** `pcrec_partition_init` takes a caller array (`pcrec_partition_words`), so dfa.c's 256-element byte partition lives on the stack exactly as `refine_by`'s `remap[256][2]` does today, and `pcrec_refine_coarsest` allocates its arrays from the CALLER's open `Scope` (no scope of its own). Consequences: no new raw allocation site (tests/resource Section 0's file-set manifest unchanged), no new `pcrec_scope_open` (scratch_builder_check.py's `MIN_SCOPE_OPENS` site list and S3595's `SAB_REACH_POP` `src/opt/minimize.c|pcrec_scope_open\(|1` unchanged), S3599 still anchored at minimize.c's one `pcrec_scope_close`.
- **Canonical numbering is the primitive's, and it is ONE rule for both callers**: blocks ranked by lowest element. It is today's minimizer rule (`seq`) AND today's `refine_by` rule ("refine_by renumbers in byte order", dfa.c:338: a class's id is the rank of its lowest byte). So canonical output is a property of the primitive, and "the ids are first-occurrence" stops being a comment in each caller.
- **Seam as text** (the owner's "design seams as if serialized"): `PcrecRefineIn` is four int arrays and three counts; the output one int array. A test (B1) feeds it from a literal.

**Which alphabet refiners it serves** (arch S10 asks):

| refiner | today | served? | why |
|---|---|---|---|
| `refine_by` (dfa.c:122; called :352 NFA class sets, :355 live context sets, :362 island high half) | per call: a 256-byte loop and a `remap[ncls][2]` table, renumber by lowest byte | **YES, unit B3** | the same operation (split every block by one member set) with the same canonical numbering; and a measured cost: after B1+B2 it is **41-42% of the remaining compile** on the witnesses (perf, `timings.tsv`), because a counted repeat calls it once per NFA class state at 256 steps each; through the primitive a call costs O(set members) marks, and an identical set splits nothing |
| `ctx_atoms` (:381) | groups classes by context membership vector, atoms SORTED by vector value, with the empty vector present even when unrealized | NO | its numbering contract is by key value, not by lowest element, and its universe is at most 16 atoms; expressing it through the primitive needs a key sort after, i.e. a second rule beside the primitive's, for no cost or simplicity gain |
| `island_atoms` (:504) | segments of the code space between cut points, grouped by set-membership vector; the vectors are themselves output (`chrvec`) | NO | its universe is intervals over 0x80..0x10FFFF, not elements; the vectors must be computed anyway for `chrvec`, after which grouping is a lookup; the primitive would add work, not remove it |
| a checker's own sets (graph_form.md §3.5's "fourth `refine_by` call kind") | not built | YES when built | it is a `refine_by` call; it inherits the primitive for free |

### The op-list seam (graph_form.md "The refinement input"; [ENG-TDFA]; not built)

A transition's LABEL is whatever makes two transitions interchangeable. Today minimize.c interns label = column (0..ncls-1, EOL = ncls, END = ncls+1). When transitions carry operation lists, minimize.c interns label = (column, op-list id) (a dense id from a small table, or `column * nops + opid` when that fits). Two states whose `a`-transitions reach equivalent blocks with different operations then sit in different `(a, ops)` cords; neither has the other's label, so partiality splits them: exactly graph_form.md's rule "Two states with equal targets and different operations never merge". Accept-side operations (final ops) and graph_form.md §3's widened accept RECORD enter the INITIAL partition the same way the accept value does: as further refining sets (or a caller-built `init`), never as a primitive change. Zero lines in `partition.c` change for tags; that is goal 4's test.

## THE GATE and every check that binds the replaced code

Found by `grep -rn "minimize\|pcrec_minimize_dfa" tests scripts` and the arch note's PR-1 row (critics.md rule A3 anchor map):

| binding | what it reads | effect of this change |
|---|---|---|
| `scripts/emit_sweep.py`, REF = the unit's base, ALL streams (c-default, c-vm, emit-ir, composition, dumps, facts), plus `--variant all` | emitted bytes, refusals, stderr | THE GATE: movers 0, asymmetric 0, every floor met. The prototype passed c-default + composition (above); the build runs the full form |
| `make test-axes` | answer identity under every deny/force flag and the engine axis | must pass unchanged |
| `tests/codegen/run_codegen_tests.sh`, section "DFA minimization (src/opt/minimize.c)" | `(?:get|post|put|delete|patch)` table <= 200 entries; the VM prefilter's same check | unchanged numbers; rerun |
| S3599 (`tests/mech/sabotages/S3599_minimize_scope_left_open.sh`) | `SAB_BEFORE='    pcrec_scope_close(&sc);'` in minimize.c | stays valid if minimize.c keeps its one scope and its close line text; `python3 scripts/m6read_check_sab_anchors.py` after the edit |
| S3595 (`SAB_REACH_POP="src/opt/minimize.c|pcrec_scope_open\\(|1"`) | count of scope opens in minimize.c | stays 1 (the primitive opens none); `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` after the move (C-58: the anchor checker does not read REACH_POP) |
| `tests/core/scratch_builder_check.py` | scope-open site list (comment :684-687), `MIN_SCOPE_OPENS = 4` | unchanged (no new open); partition.c must pass its L2/L4 rules (allocates only from a passed Scope) |
| `tests/resource/run_resource_tests.sh` Section 0 | file-set manifest of raw allocation sites | unchanged (partition.c holds no raw allocation) |
| tests/resource K7_CPU (:92-106), SIZECAP_CPU (:431-476) | CPU budgets calibrated BY Moore's cost | re-measured and lowered in B2 (their own revisit rule) |
| S337 / S3034 | `ctx_atoms` / `island_atoms` | untouched (those refiners are not served) |
| no row binds `refine_by` or `eqclasses` (arch C-69) | | B3 adds the row |
| `src/opt/CLAUDE.md` (minimize.c, scanedge.c lines), `src/opt/NOTES.md`, `src/ir/CLAUDE.md` | prose | updated in the unit that changes the file |

New sabotage rows (ids "the next at landing"):
- **S-a (B1/B2) labels ignored**: cords initialised as ONE cord instead of by label. Under-refines: states with different per-column targets merge. Red: harness corpus (answers), emit_sweep, codegen; and `partition_check` drills.
- **S-b (B2) larger half processed**: `pcrec_partition_split` gives the new index to the MARKED part regardless of size. Still correct, so no answer moves; the cost goes quadratic on chains. Red: ONLY the new tests/resource witness section. This row is the witness's reach proof ([MECH-REACH]): without it a witness that stopped reaching minimization would pass forever.
- **S-c (B3) canonical numbering by highest element**: class ids permute. Red: codegen identity sections and emit_sweep (byte movers), not answers.

## Witnesses (tests/resource)

What tests/resource does today: absolute CPU budgets per compile through `scripts/watchdog -c`, with `tests/lib/load_guard.sh` turning a 123/124 kill into INCONCLUSIVE when the 1-minute load / nproc ratio exceeds `LOAD_GUARD_RATIO` (default 2.0). The new section uses exactly that shape (no new mechanism):

| witness | flags | B (Moore) CPU | prototype CPU | bound |
|---|---|---|---|---|
| `[a-z]{0,16384}` | `--engine=dfa` | 6.02 s | 0.03 s | 1 s CPU |
| `(?:a|b){1,16384}` | `--engine=dfa` | 4.04 s | 0.02 s | 1 s CPU |
| `(?:get|post|put|delete|patch){1,1000}` reverse machine MERGES (28,001 -> 26,001 at k=2000) | `--engine=dfa` | 1.84 s (auto, k=1000) | 0.36 s | none: see below |

- **The bound is 1 s CPU**, Frank's "at least under a second", and it separates both ways by more than 10x on the two chain witnesses (4-6 s vs 0.02-0.03 s). Not a growth ratio: post-fix compiles of 20-30 ms are dominated by process start and page faults, so a doubling ratio is noise; an absolute CPU bound under the load guard is what the section already trusts. Unmeasured default label: none needed, the bound is the owner's sentence.
- **`--engine=dfa`** so the witness cannot drift to the VM (auto abandons the DFA past `--max-auto-dfa-elems`, census NP-3), plus a reach assertion that the artifact carries `rx_forward_next_state` (the codegen section's own probe). S-b proves the witness reaches minimization.
- **The merging shape is NOT a witness** here: after the fix its compile is 75% `wdrain`/`wclose` (src/facts/kset.c, perf on the prototype), a separate quadratic (OPEN QUESTIONS, "kset-quad"). It is the B1/B2 identity drill's large case instead.
- The census's other witnesses (`((a)|ab){4000}c`, `(?:\d{1,64}){1,64}`) stay over 0.2 s after the fix because of subset construction (NP-2): they belong to [SUBSET-WIDE]'s witness, not this one.

## Build units (in order; each its own commit set, each gated alone)

**B1. The primitive, dark.** Add `src/ir/partition.c` (both layers), its declarations, `tests/core/partition_check.c` wired into `run_core_tests.sh`: (i) refinable-partition drills (mark/split/canon on literals); (ii) `pcrec_refine_coarsest` vs the pair-table reference on every partial DFA over n <= 6, labels <= 2 (exhaustive where it fits) plus seeded random machines up to n = 64, with multi-block initial partitions and self-loop (view) labels; (iii) one large chain (n = 20,000) answered in under 0.1 s CPU. No caller yet. Gate: `make strict`, `make test`. Deletes nothing. Adds S-a's primitive half.

**B2. Minimization through the primitive.** In `pcrec_minimize_dfa`: build the initial partition by bit-set refinement (deletes the key list :93-138), build the transition list (labels: columns, EOL, END always; deletes `has_end` :79-82 and the END-omission comment :49-60), call `pcrec_refine_coarsest`, keep the rebuild block :184-237 verbatim (its `part`/`nparts` now the canonical output). Deletes Moore's loop :140-182, `state_sig` :39-62, the signature hash table, the `keys` copy and the rps3c plain-int-loop comment (no key compare remains). Same `Scope`. Add the tests/resource witness section and rows S-a (minimize half), S-b. Re-measure and LOWER `K7_CPU` and `SIZECAP_CPU` to about 3x the slowest legitimate case measured after the change (the files' own D45 revisit rule; prototype: `a{0,25000}` 0.06 s, `(?:[a-z][0-9]){1,13000}` 0.09 s, so the construction side now sets the budget), with the measurement written in the comment. Gate: `emit_sweep.py` (REF = B1's commit, all streams, `--variant all`) movers 0; `make test-axes`; `make test`; `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` for S3595/S3599/S-a/S-b; `python3 scripts/m6read_check_sab_anchors.py`; the reach count re-run (`reach.py`) recorded in the report.

**B3. `refine_by` through the primitive.** `eqclasses` keeps ONE `PcrecPartition` over the 256 bytes (stack storage) for the whole function, calls `pcrec_partition_refine_by` with each set's member list, and writes `clsmap`/`ncls` from `pcrec_partition_canon` once at the end; the island's high-half split is the same call. Deletes `refine_by` (dfa.c:119-133). Adds S-c. Gate: as B2 (REF = B2's commit), plus perf on the witnesses showing the class step's share fall from 41-42% (READINGS T6).

Order rationale: B1 before B2 so the primitive is proved against its definition before any machine depends on it; B3 last because it is a separate site whose identity proof is separate, and B2 alone meets goals 1, 2 and 5.

## Unlocks (filed with triggers, not built)

- **Island machines minimized** (dfamemo.c:156, ucp_design.md §3.1 GEN-3): the primitive takes any label count, so an island machine's `ncls + nchr` columns are just labels. It MOVES bytes (island machines shrink), so it is not this row. Trigger: a measured island artifact size or compile cost that matters (a census row), with an abi bump by ritual.
- **[AUTOMATON-KIT]'s "ONE partition refinement"** is this primitive; the kit's Hopcroft entry is satisfied by `pcrec_refine_coarsest`.
- **Equivalence of two machines** (graph form's equivalence tool): the coarsest partition of the disjoint union with the two start states compared is a classic use of the same call. Trigger: the tool's design.

## Prototype (how the measured claims were made)

`bash docs/design/min_fast/mkprobe.sh TREE $S/probe` builds two scratch compilers from TREE's `build/obj` (no file under TREE is written): `pcrec_probe` (B's minimizer plus the MINPROBE line) and `pcrec_vl` (the prototype block spliced before Moore's loop; `MINFAST_MOORE=1` runs the old loop in the same binary). Timings: `/usr/bin/time -f %U+%S $S/probe/pcrec_vl [--engine=dfa] -o $S/v.c --pattern P` with and without `MINFAST_MOORE=1` (`timings.tsv`); output files compared with `cmp` after normalizing the header name: identical on all five witness patterns. The prototype's B partition uses [Val12]'s split rule and starts at block 1.

## References

[Hop71], [VL08], [Val12] (entries added to REFERENCES.md in this change); [NF25] (existing).
