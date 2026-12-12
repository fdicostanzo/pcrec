# DFA capture tags: evaluation of ONE implementation, the shared-sentinel tagged finish

STATUS: EVALUATION, not design of record (lane tdfaeval, 2026-12-12, opus; no build go; nothing under `src/`,
`cli/`, `lib/`, `memfn/src/` touched). Asked by the owner after stopping the design lane: "let's have a lane
evaluate this exact implementation first because I feel it hasn't been thought through and we've changed
directions". Context, not adopted: `tdfa_arch.md` rev 3 (accepted), `dfa_captures_research.md`, the stopped
lane tdfadesign's partial text (branch lane/tdfadesign 2c905f75d; facts re-run below, choices not adopted).
TREE: branch lane/tdfaeval cut from main a8f52579f; `make -j16` in the worktree, binary `build/pcrec`.
INSTRUMENTS (committed, `dfa_captures/eval_*`; study code over `studies/dfacap_spike/tdfa.py`, read-only):
`eval_pcensus.py` (the population compiles), `eval_census.py` + `eval_sum.py` (structure counts per
pattern), `eval_proto.py` (the PROTOTYPE of the evaluated finish, differenced against libpcre2 10.46),
`eval_stopcount.py` (which machines of today's artifacts already use the top range). Outputs beside them.
Nothing timed (the box is shared with the owner): every speed statement below is either structural (a count
of operations) or is listed in section 9 as a micro-measurement that would settle it.

## 0. The implementation evaluated, and the verdict in one paragraph

The idea (owner, 2026-12-12): the emitted DFA is table-driven; [OPT-EDGE] step 1 renumbered scan-edge HEAD
states to the top of the row space so the loop's existing per-byte dead test became `(unsigned)s >= FLOOR`
(dead OR head, one compare; `src/opt/scanedge.c` `pcrec_scanedge_dfa`, the "compaction AND the sentinel
renumbering, in ONE permutation" block; `src/gen/emit_dfa.c` `token_stop`). Renumber TAG-BEARING states into
the same top range, so the one compare also catches "this step writes a capture register": the common path
pays nothing new, the rare path dispatches dead / scan head / tag operation.

**Verdict.** The implementation WORKS and is answer-exact: a prototype of it (Moore form, top-range tag
states, the rare path applying the state's operations) reproduces libpcre2's captures on all 69 of the spike's
70 hard cases the instrument can build (one is outside the copy-free instrument) and on 273 population
patterns (114,420 matched subjects), 0 mismatches, with two sabotage controls caught (section 7). Its cost is
small and bounded: +13% states on the 113 operation-bearing machines (section 2), no change to the 626 of 739
measured patterns that need no register write at all (section 5). But its PREMISE needs one correction: in the
pipeline the evidence supports (a finish over the already-known match span, section 1) there is no dead test
to share — the matched thread cannot die before the match end — so the compare is free only where the
finish reuses today's generic walk (which pays a per-byte accept probe and dead test anyway) or where the
finish machine already carries scan-edge heads. Against a minimal known-span finish loop the tag test is one
new compare per byte; against the alternatives it is still the cheapest test that is not branch-free, and
which of the four costs least per byte is a timing question (section 9). The FIRST separable unit is not the
tagged machine at all: 409 of 739 measured patterns (55%) need no finish machine (every group a fixed
function of the match span), and that fact is engine-neutral.

## 1. Pipeline as it would run (Q1)

**Today, a captures-bearing pattern** (`x(a|b)+y`, compiled at the tree, default options): `RX_ENGINE "vm"`,
`RX_ENGINE_WHY "capture group at pattern offset 1"`. `rx_search_run` calls `rx_prefilter` — a forward DFA
walk (memchr on `x` at the start state) to the last accept, then a reverse DFA walk from that end to the
leftmost start — which returns the window `[start, end]`; the VM's `rx_match_anchored` then runs AT `start`
with `window_end`, writes the group slots (here by a span loop, `RX_SET(GROUP1_START, cursor - 1)`), and on a
VM failure the prefilter is re-run from `start + 1`. The same pattern `--no-captures`: `RX_ENGINE "dfa"`,
`rx__search` = the same forward + reverse walks reporting group 0, `rx__match` = the anchored match-here
machine (`Job.adfa`, `build_anchored_dfa` in src/core/compile.c, then `pcrec_scanedge_dfa` on it). So the
captures-only population (820 at the tree, `eval_pcensus.py`; identical to tdfadesign's census) runs THREE
passes over a matched span today: forward to E, reverse to S, VM finish S..E.

**The stage-1 pipeline under this implementation:**

1. LOCATE, unchanged: today's forward walk finds E, today's reverse walk finds S (group 0, PCRE2-exact by
   the shipped contract). Anchored patterns (101 of the 820, census "anchored") skip the reverse walk as
   today.
2. FINISH: the tagged ANCHORED machine, entered at S with the entry context of byte S-1 (the seeded entry the
   DFA already has: `s1u`/`s1g`/the start-index column), steps bytes S..E-1, resolves the position views at
   E exactly as the anchored walk does (one-byte lookahead / end views), and reads each group from the final
   state: a register, or a fixed offset from S or E. It replaces `rx_match_anchored` in place (tdfa_arch.md's
   route (B)); the pass count is today's: three passes over the span, the third a DFA walk instead of a VM
   run. The finish can never fail: the leftmost-first thread that LOCATE proved ends at E survives every step
   S..E (no retry loop, unlike the hybrid's).
3. Report: group 0 from LOCATE, groups 1.. from the finish.

**Why not tags in the reverse pass.** The reverse machine is built over the reversed language and selects the
leftmost START, not the forward priority order; PCRE2's capture choice is a forward leftmost-first property
(`(a|ab)(c|bcd)(d*)` on `abcd` gives `(0,1)(1,4)(4,4)` because `a` is tried before `ab`), which the reverse
walk has no way to rank. Hand-argued, not run. **Why not tags in the forward scan.** That is stage 4 (start
tags in LOCATE): the unanchored tagged machine is larger (census: unanchored tagged/untagged p90 2.33, max
46.6), and its operations would run over every candidate byte of the searched text, not only the matched
span, which is exactly where the rare path stops being rare. The finish over the known span is where the
evidence puts the tags.

**The consequence for the idea (the premise correction).** Within [S, E] the state is never dead, so a
finish written as a known-span walk needs NO per-byte state test of its own: `for (p = S; p < E; p++) s =
step(s, cls[b[p]])`, then the views at E. Today's anchored walk (`rx__match`, the `--no-captures` artifact
above) pays a per-byte accept probe AND a dead test because it does not know E. So there are two honest
readings of "the compare the loop already pays":

- the finish REUSES the generic walk (`emit_scan_loop`, the `adfa` walk): it pays accept probe + dead/stop
  test per byte, and tags ride the stop test for free — but the walk pays work a known-span walk does not;
- the finish is a KNOWN-SPAN walk: tags cost one new compare per byte (`(unsigned)s >= TAGFLOOR`, on a value
  already in a register, predicted not-taken except on tag states), unless the machine already has scan-edge
  heads, in which case the stop test is paid for the heads and tags ride it free.

How often the second case's "already paid" holds: today's `--no-captures` artifacts of the 820 emit
`is_stop` (a top range) in the anchored machine for 196, in the forward machine for 129, in the reverse
machine for 176, in any machine for 306 (`eval_stopcount.py`). In the tagged finish machines of the 113
operation-bearing patterns, 50 have a scan-shaped self-loop state under the known-span reading (below).

## 2. Edges vs states: the Moore split (Q2)

The spike's realized machine (copy-free, fixed classes need no register) carries operations on TRANSITIONS
(Mealy). A threshold test on the state needs them on states: each target state is copied once per distinct
operation set on its incoming edges; a copy with a non-empty set is a TAG state. Counted over the 739
measured patterns (`eval_census.py`, columns `mealy`, `moore`, `tagst`; summary `eval_sum_out.txt`):

| population | rows | Mealy states | Moore states | added |
|---|---|---|---|---|
| all measured | 739 | — | — | 1,207 states total, on 123 rows; 0 on the other 616 |
| operation-bearing (`ops`) | 113 | 8,931 | 10,123 | +13.3%; per row median +2, p90 +14, max +497 |

Per operation-bearing row: Moore/Mealy median 1.14, p90 1.30, max 1.52; Moore/untagged median 2.00, p90 4.49,
max 18.67; tag states median 2, p90 16, max 498. These are the spike's UNMINIMIZED machines (both tagged and
untagged); pcrec minimizes, which can only shrink both sides. Hand-worked example, `(\d+)-(\d+)`: Mealy 4
states with one operation, on the `-` edge (group 1's end and group 2's start are one register, `r = pos`;
group 1's start is `S`, group 2's end is `E`); Moore 5 states, ONE tag state (the state after `-`). On a match
the rare path is taken exactly once, at the `-`.

**Where the split happens.** After minimization and before the scan-edge pass, on the tagged anchored machine:
`build_anchored_dfa` (src/core/compile.c) calls `pcrec_build_min_dfa` (build + minimize, where the operation
column is the minimizer's transition label, tdfa_arch.md site 10/11) and then `pcrec_scanedge_dfa`. The split
is a pass between the two (an `src/opt/` pass beside scanedge.c, or the first step of scanedge's own
permutation, since it needs the tag set to place the floor). Splitting EARLIER (inside the subset
construction) would make minimization compare state copies that differ only by entry operations and would
change the state identity every other reader of the DFA build sees.

## 3. The top range under both representations (Q3)

**Layout.** One contiguous top range works under BOTH table representations, because the renumbering is a
permutation of row ids and both representations put dead above every row: premultiplied dead is 65535
(`PREMUL_DEAD`) above every cell `(n-1)*ncls` by `PREMUL_MAX_ENTRIES`; indexed dead is -1, `UINT_MAX` read
unsigned (scanedge.c's own argument). The range needs ORDER inside it: `[plain][tag only][heads, tag or
not][dead]`, so the per-byte test is `s >= TAGFLOOR` and the rare path's first test separates heads
(`s >= HEADFLOOR`) from tag-only states. The Moore split adds rows, so a machine near 65,535 cells can move
from premultiplied to indexed (`repr_premul_applies`); that is a size event, not a correctness one.

**What breaks or must change:**

- A state that is BOTH a scan head and tag-bearing: 2 of 739 measured patterns (`(?:(?:()|a)+?b)+`,
  `(a|bb)+`; column `headtag`). The edge path must apply the state's operations before the scan, and the
  scan must not re-apply them per byte (section 4: for a uniform self-loop, write once at exit is exact).
- scanedge's precondition (1) sees a Moore tag state on a self-loop as scan-shaped. Collapsing it is wrong
  unless the operations are written once at the exit (section 4); this is architecture.md register row 52
  ("one 'is this edge a pure stay' question", CONDITIONAL on admitting an operation-bearing machine to a
  scan/skip/stay form): the same question `pick_skip_states` asks for stay skips, which also skip without
  stepping. Its event fires with this implementation.
- Tagging removes scan-shaped states the untagged machine had in 6 patterns (the tagged machine splits a loop
  by value class, e.g. `((a)|b)*c`: untagged one self-loop state, tagged a 2-state cycle). Precondition (1)
  under the strict reading (dead counts as an exit door) finds heads in 84 Moore machines; under a
  KNOWN-SPAN reading (no byte inside [S, E] can lead to dead, so dead is not a door) in 196. That relaxation
  is a finish-only design item, not today's rule.
- The sabotage rows on the renumbering: S213 (exit uniformity), S214 (bound), S215 (edge cap), S227 (entry
  dispatch asks `is_stop`), S888 (truth compare), S3905/S3906 (start-index column remap/roots), S4487
  (`pcrec_dfa_scan_state_written`), S4230 (the floor-0 arm's break). All plant on the head ordering, the
  remap of roots, or the stop test's arms; a third key in the permutation moves the anchors the
  `m6read_check_sab_anchors.py` check watches (S3905/S3906's remap lines, `token_stop`'s floor) and adds one
  arm (tag dispatch) that needs its own witness. None is invalidated by the idea; each needs re-aiming in
  the landing. `tests/core/start_readers_check.py` moves too (a new reader of the start state's numbering).
- The kit: no layout read. The scan-edge delegation site (`DELEG_EDGE`, `pcrec_memfn_advance_site` in
  `emit_scan_edge`) carries the class set, span and advance text; the state compare around it
  (`state == cell_of(head)`) and the floor are pcrec's. `grep -rn "is_stop|scan_span|cell_of" memfn/src`: 0
  hits. A tag-head's operations would be emitted by pcrec around the kit's text, not inside it.

## 4. The loop class (Q4)

The spike's realized machine already does "write once at the fall-through" for every loop whose written value
is a fixed offset of the current position throughout the loop: such a value class gets NO register, and the
single write happens on the exit edge as `r = pos - k`. That is why 90 of the admitted loop-capture patterns
are zero-operation (census "admitted loop-capture ... zero-op: 90"), e.g. `(a)*b` (0 registers).

What is left (23 patterns with an operation on a machine cycle, re-counted by `eval_census.py`, columns
`cyc_*`):

| per-iteration operation | patterns | write once at exit? |
|---|---|---|
| on a self-loop, every looping class carries the same operations | 2 (`(?:(?:()|a)+?b)+`; `(a|bb)+`, which also has a multi-state cycle) | yes: exact (prototype variant W, section 7) and needs scan-edge admission of a tag head |
| on a self-loop, only some looping classes write | 1 (`([^\\]+)"\s*:\s*`, also multi) | no: needs "last occurrence of the writing class in the run" (a backward search at exit) |
| on a cycle through 2+ states | 22 | no |

So the fixed-offset shortcut does NOT generalize to the loop class: 22 of the 23 write on SOME iterations of a
multi-state cycle (`((a)|b)*c`: group 2 is the last `a`, the loop alternates between an after-`a` and an
after-`b` state). For them the rare path is taken once per writing byte — proportional to how many `a` bytes
the span holds. Structural count from the prototype over its (short, exhaustive) subjects: tag-path entries
per matched byte median 0.019, p90 0.278, max 0.436 over the 112 operation-bearing rows it ran; 40 rows above
0.1. These are short subjects, a worst-case-leaning proxy, not a corpus measurement.

## 5. The fixed-offset shortcut as the first unit (Q5)

Three classes over the 739 measured captures-only patterns (`eval_census.py` column `cls`):

| class | patterns | what the finish needs | tagged == untagged states |
|---|---|---|---|
| `allfixed`: every group is `S + k` or `E - k`, the same function at every accept, never unset | 409 | NO finish machine: groups derived from LOCATE's span | 340 |
| `zeroreg`: no register write; offsets read off the final state | 217 | a walk of the finish machine with no operations, then a per-final-state offset table | 88 |
| `ops`: register writes | 113 | the tagged finish | 38 |

(Not measured: 78 outside the spike's parser, 2 over its state ceiling, 1 not copy-free; the census's
`zero-register 623 / op-bearing 116` is the same population cut by register count: 3 rows are `allfixed`
although the realized machine allocated a register.)

`allfixed` is an ENGINE-NEUTRAL fact about the pattern (the owner: "The fixed offset capture optimization can
also be used for vm"): the DFA artifact reports `RX_ENGINE "dfa"` with no third pass at all (`x([a-z]*)` →
group 1 = `(S+1, E)`), and the VM hybrid could equally skip its finish for the same patterns. It touches no
table layout, no scan edge, no operation column. `zeroreg` needs a finish walk but no operations, so the
shared sentinel question does not arise for it either. The tagged machine with operations — the subject of
this evaluation — is for 113 patterns (15% of measured, 14% of the 820).

## 6. Comparison (Q6)

Per byte of the matched span inside the finish; "baseline" is a known-span walk with no tags (one table load
per byte, no test). Structural, untimed.

| option | extra work on the common path | states / table growth | scan edges and the kit | build size |
|---|---|---|---|---|
| (A) shared sentinel, Moore, top range (this) | none if the walk already pays a stop test (generic walk, or heads present: 50 of 113 tagged finish machines); else ONE compare-branch on `s` (no load) | +1,207 states (+13% on `ops`), op lists per tag state | a third key in scanedge's permutation; row 52's admit/decline; 2 head∧tag patterns; sabotage anchors re-aimed; kit untouched | one more pass (split) + per-tag-state op lists; small |
| (i) branchless `reg[op[s][cls]] = pos` | one load (op table, independent of the state chain) + one store per byte, ALWAYS; and multi-op edges (62 rows have 1 op max, 47 two, 7 three or more) need a fixed-width op vector or a loop | none (Mealy); +states×classes op-index cells | a chain with operations is not a pure stay (row 52) either way; kit untouched | table only |
| (ii) direct-coded tagged finish ([ENG-DIRECT], D82's compile-time trade) | none: an operation is code on the edge that has it; dispatch is code, not a table load | code size ~ states × classes (cells p50 16, p99 1,640, max 15,992 on the tagged anchored machines) | a scan is a natural code loop; no renumbering; kit sites become code sites (a kit seam question) | largest: a new emitter form, gcc time per D82 |
| (iii) plain branch `if (op[s][cls]) apply()` | one load + one predictable branch per byte | none (Mealy); op-index cells | as (i) | table only |

The finish runs only over the matched span, which bounds every option's cost by match length (as the VM's
finish is today). (A) and (iii) differ by one load per byte on the common path; (A) pays a 13% state growth
for removing it. (ii) is the only option with zero common-path cost by construction but is a new emitter form
not yet built for any machine. The DFA's table walk is latency-bound on the state chain (scanedge.c's header:
~3.6 ns/byte against the VM's 0.60 on the same box for a counted run), so independent work beside the chain
— the op load of (i)/(iii), the compare of (A) — may cost little; that is the measurement.

**The comparison that gates D186 is not among these four.** The finish replaces the VM finish, which on
class runs uses span loops (the `x(a|b)+y` artifact's `while (... (unsigned)(subject[c] - 97) <= 1u) c++`).
A table-walk finish over a long class run can be SLOWER than today's VM finish unless the finish machine
gets scan edges (196 heads under the known-span reading, 84 strict). That regime (long matched spans with
class runs, captures-only patterns) is the one most likely to trip the frozen ~1.04 bar.

## 7. Answers (Q7)

`eval_proto.py` is a prototype of exactly the evaluated finish: the anchored tagged machine of the spike,
entered with the previous byte's context, converted to Moore form, tag states renumbered above a floor with
dead above them, ONE test per byte (`id >= FLOOR`), the rare path applying the tag state's operations; a
variant W defers a self-looping tag state's operations to the loop exit (section 4). LOCATE's span is taken
from libpcre2 itself (the shipped forward + reverse walks' contract is PCRE2's group 0; not re-run through
pcrec here). The finish consumes S..E-1 plus the byte at E when E < n (one-byte lookahead), or applies EOF.

| set | patterns | matched subjects | mismatches (Moore / W) |
|---|---|---|---|
| the spike's 70 hard cases, exhaustive subjects to length 6 (`eval_proto_cases.txt`) | 69 run (1 not copy-free: `(a(b(c)?)*)+`) | 153,966 | 0 / 0 |
| population: all 113 `ops` rows + 160 random `allfixed`/`zeroreg` rows (seed 12), exhaustive class-representative subjects (≤ 2,000 per pattern) (`eval_proto_rows.txt`) | 273 | 114,420 | 0 / 0 |

Controls (`eval_proto_sabotage.txt`, cases at length 5): operations not applied on the rare path → 18 of 70
cases mismatch; operations applied one position late → 18 of 70. The 18 are exactly the cases with tag
states; cases without tag states are unaffected by construction. The W variant is exercised only where a
self-looping tag state exists (4 patterns across both sets): exact there, thinly witnessed. libpcre2 is the
only oracle consulted; no PCRE2 source fact was needed (no pcre2-reader note).

## 8. Recommendation

Tell the restarted design lane:

1. **Pipeline:** LOCATE unchanged (forward to E, reverse to S; anchored patterns forward only), then an
   anchored FINISH over [S, E] entered with S-1's context, which cannot fail; captures in neither the reverse
   pass nor the forward scan (stage 4 stays later).
2. **First separable unit:** the fixed-offset fact, engine-neutral: 409 of 739 measured captures-only
   patterns get `RX_ENGINE "dfa"` with groups derived from the span and no third pass; the VM hybrid can
   skip its finish for the same fact. Second: the operation-free finish (217, a walk plus a per-final-state
   offset table). Third: the tagged finish with operations (113).
3. **Form for the third unit:** the shared sentinel (Moore split, tag states in the top range under the
   dead/head sentinel) is answer-exact and cheap in states; adopt it IF the finish is the generic walk (or
   the timing in section 9 shows a compare beats an op load), and state the premise honestly: a
   known-span finish has no dead test, so the tag compare is new work there unless scan heads are present.
   The design must also: order the top range `[plain][tag][head][dead]`; decide row 52 (admit a uniform
   self-loop tag head with write-once-at-exit, decline the rest); re-aim the scanedge sabotage rows and the
   start-readers census in the landing.
4. **Scan edges in the finish** under a known-span reading of precondition (1) (dead is not a door inside
   [S, E]) are the lever that keeps the DFA finish from losing to the VM finish's span loops; a design item
   on its own, independent of tags.
5. **Still needs timing** (section 9): the four options' per-byte cost, and DFA finish vs today's VM finish
   on long class runs. Until then, no option is chosen on speed.

## 9. The micro-measurements that would settle the speed questions (NOT run)

M1 (option choice): a hand-twin of the finish loop over a fixed [S, E] in one C file, four arms — no tags
(baseline), (A) one compare on `s` + rare path, (i) branchless op-index load + store, (iii) op load + branch —
on `(\d+)-(\d+)` (one tag hit per match) and `((a)|b)*c` with 10% and 50% `a` (loop class), span lengths 16,
256, 4,096, premultiplied table; ns per span byte, interleaved runs, the D206 add. 4 noise floor. Decides (A)
vs (iii)/(i).
M2 (D186 risk): today's VM finish (`rx_match_anchored` in the hybrid) vs the DFA finish walk (with and
without a known-span scan edge) on `x([a-z]+)y`-shaped and `(\w+)@(\w+)`-shaped captures-only patterns,
span lengths 16 to 4,096. Decides whether unit 2/3 can land under the frozen ~1.04 bar without finish scan
edges.

## 10. Standing questions (docs/design/CLAUDE.md)

1. **Measurement regime:** relevant. Every number here is a compile-side COUNT (states, operations, classes,
   emitted accessors) or a prototype ANSWER comparison; nothing timed. The section 6 cost column is
   structural; sections 9's M1/M2 name the latency-bound regime (dependent state chain, single thread, the
   dev box) that would decide it, and a throughput regime would not flip the answer comparison.
2. **Independent control:** relevant. Prototype answers are checked against libpcre2 10.46 (ctypes), which
   shares no source with the spike's construction; the two sabotage controls show the comparison detects a
   dropped and a shifted operation. The population is counted by `eval_pcensus.py` (820 rows, equal to
   tdfadesign's census and tdfa_arch.md's C-38), not by the instrument under test.
3. **What moves when data is regenerated:** not relevant: no table, stamp or pin is produced; the committed
   outputs are evidence files read by nobody's build.

## 11. Reproduce

    . scripts/tmpdir.sh; S=$PCREC_TMPDIR/scratch/tdfaeval; D=docs/design/dfa_engine/dfa_captures
    env PCREC=$PWD/build/pcrec TESTS=$PWD/tests BENCH=/home/pcrec/projects/pcrec-bench/bench CENSUS_DIR=$D J=4 \
      nice -n 19 python3 $D/eval_pcensus.py > $S/census.tsv
    SPIKE_DIR=studies/dfacap_spike J=4 nice -n 19 python3 $D/eval_census.py $S/census.tsv > $S/eval_census.tsv
    python3 $D/eval_sum.py $S/eval_census.tsv
    SPIKE_DIR=studies/dfacap_spike python3 $D/eval_proto.py cases 6
    SPIKE_DIR=studies/dfacap_spike python3 $D/eval_proto.py rows $D/eval_proto_rows_input.tsv
    PROTO_SAB=noop SPIKE_DIR=studies/dfacap_spike python3 $D/eval_proto.py cases 5     # control
    EVAL_SCRATCH=$S PCREC=build/pcrec python3 $D/eval_stopcount.py

(The population compile ran niced at J=12 under no lock contention; the structure census and the prototype ran
niced at J=4 beside the kit's non-timing mech jobs, which held the box lock; no timing ran anywhere.)
