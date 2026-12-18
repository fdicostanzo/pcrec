# flipcen report: [FLIP-LOSSES] unit 1, the fail-fast census (C-b1, C-E1, C-E2)

Lane flipcen (sonnet), 2026-12-18, on main a69634a69 (abi as built by `make -j12` in the worktree). Measure only: no
`src/`, `cli/`, `lib/` or `memfn/` edits. Evidence: `docs/dev/lanes/flipcen_evidence/` (scripts, the per-cell TSVs and the
summary texts quoted below). Design read: `docs/design/dfa_engine/flipcand_design.md` rev 2.1 (H1, H2, (E), H6, "Census
and size of the build"). Verdicts come only from THE VERDICT RULE table (V1-V4); the C-E1 and C-E2 cuts are the design's
and were frozen in `evidence/e1.py`'s header before its first data run (B = 6; 5%; 50%).

## Summary

| mechanism | verdict | one line why |
|---|---|---|
| (b) C-b1 | PROCEED (V3 PASS) | every regime PASS, no LOSE or UNDECIDED, answers identical, on hand-edited CENSUS cells (14 patterns x 8 cells x 2 arms); LC stated on 388 of the population's 860 PRE entries |
| E C-E1 | PROCEED (frozen cut met) | 24 cells (7 machines, all from the 555 population) hold >= 5% of subject bytes in seed-entered runs longer than 6; BUT 0 of 621 cells on pcrec-bench's own subjects do (flag below) |
| E C-E2 | OWNER (the design's own rule: non-zero) | 5 of 12 walk-stuck machines stay stuck with the per-state skip in: 4 are nullable patterns (every position a candidate), 1 is bench `layered-k4`; E's per-state units are not stopped by it |

Things the manager should read before ruling:
1. The census cells for (b) are hand-edits of today's emitted C, instructions:u only; the kit's rendered check will cost
   more than my `rx_lc_ok` table test. K3's dense and LIT cells recover 48-58%, rare cells 17-18%. No cell above x1.017.
2. (b) as designed does NOT serve the bench's class-3 cell `run-lb-ab-c` = `(?<=ab)c+` (byte entry `c`): its LC is EMPTY
   (a `c` hit inside a c-run has the wall of `c*` at -1, H1 "WHERE A MAP ENDS"). Only the tighter per-branch
   mandatory-position form (an UNLOCK in H1/H2) would state it. I did not measure that unlock's population (see C-b1).
3. C-E1 passes on the frozen cut through synthetic regimes of the 555 population only. On the O-128 bench subjects
   (`bench/lookflip/subjects` and `throughput`, 69 files, 9 of the 20 lookflip patterns compile to primed forward machines)
   no cell reaches 1% seed-entered. The cut as written says "at least one regime", so it proceeds; whether E matters for the
   bench is not shown by this census.
4. Population premise: the census population reproduces exactly: 555 DFA-by-default / VM-by-deny keys (see Method).

## C-b1

Instrument: `lcderive.py` is an INDEPENDENT derivation of the design's LC fact written from H1 only (mini-parser for the
byte-mode PCRE subset, width-group expansion with same-width hull-merge, alignment enumeration, union), checked against
the design's own WORKED examples (all match: `(?<=ab)c?d` LC (-1 {b,c}, -2 {a,b}) HULL; `b?(?<=ab)c` EXACT (b)(a);
`(?<=ab)d|xd` (-1 {b,x}); `dx?(?<=ad|zdx)` (-1 {a,z}); `(?<=a)[bc]?dx?(?<=bd|cdx|ad)` count 12, 3 live alignments;
`(?<=ab)x*dq` EMPTY by wall; `(?<=a[\s\S]c)d` (c)(all)(a)). It is NOT the build's code and shares nothing with pcrec's
`src/`. Population run: `lc_census.py` over every compiled key of the 1,718 (default and `-fno-long-lookaround-dfa`),
entries read from `--emit-facts` (RUN token, `req_set_maxoff`, `RX_REQ_HANDOFF` stamp). Counts below are pattern-fact
counts of entries, NOT only emitted PRE sites: many statements sit under a `none` prefilter stamp.

### Population and entry counts (555 population, default compile; `evidence/lc_report.txt`)

437 of 555 patterns have PRE-site facts (93 none, 6 omitted whole, 17 unparsed: backreference/call/conditional/non-ASCII
shapes the mini-parser refuses, listed in lc_report.txt "unparsed reasons"). They carry 860 entries (698 byte members,
162 RUNs).

| outcome (H1's own buckets) | entries | note |
|---|---|---|
| STATED | 388 | LC length 1: 145, 2: 123, 3: 66, 4: 22, 5-8: 22, longer: 10 |
| EMPTY, no context (branch with no context, r244 F2) | 192 | |
| EMPTY, wall or unbounded piece adjacent (r244 F1) | 77 | |
| EMPTY, negative-only branch (r244 F2) | 57 | |
| never matches (every alignment drops: IMPOSSIBLE) | 55 | pattern is dead by construction |
| not stated: K < 0 (bucket i) | 16 | `RX_REQ_HANDOFF` -4..-1 |
| not stated: over the cap 16 (bucket ii) | 4 | counts 19-20; 2 are under the handoff stamp |
| not stated: gap alignment (bucket iii, (b)1 only) | 11 | (b)2 states them: all 11 would carry bits |
| no position found | 60 | 45 are runs/bytes drawn from a lookahead body (unmodelled), 15 other |

Among the 388 stated: information bits EXACT 5,876, HULL 812 (`8 - ceil(log2 |S|)` per offset); 309 entries hold an EXACT
bit, 80 hold HULL bits, 6 are all-256 sets (zero bits). 10 entries are cut at 8 (124 offsets lost to `MF_MAX_BACK`).
Alignment-count distribution (before drops): 0: 60, 1: 515, 2: 161, 3: 59, 4: 33, 5: 6, 6-9: 5, 12: 1, 19: 1, 20: 3. So
cap 16 binds on 4 entries; 2 of them under the handoff stamp.

Per consumer (default stamp of the 555): `dfa/handoff` 202 statements, 315 entries: 209 stated, 31 empty-neg, 20 empty-wall,
13 empty-no-context, 7 gap, 2 over cap, 16 K<0, 17 lookahead-run. Other stamps: `dfa/none` 241 statements (122 stated),
`dfa/memchr` 37, `byte-class` 23, bounded forms 46. VM consumer (deny compile of the same 555): 382 stated, near the DFA
numbers (the PRE facts do not depend on the engine); the 649 vm/vm keys: 159 stated of 364 entries. K unbounded/none (no
static K): 112 entries (handoff stamp 10). Hybrid and FIRST-slot compiles are not separately identifiable from the
stamps; I counted none of them separately (stated, not hidden).

Tighter readings (the design's UNLOCK triggers): the unbounded-repeat mandatory-copies reading (`LC_TIGHT=1`) adds bits
on 1 entry of 860, and that one is an artefact of the lookahead bucket: it is a non-lever. The per-branch
mandatory-position form: NOT MEASURED (it needs leaf identity through the width merge; not built). One entry of it is
known: `(?<=ab)c+`, which the union reading leaves EMPTY.

### The performance movers (CENSUS cells, instructions:u, `evidence/cells_report.txt`)

Arm A = today's default compile. Arm B1 = LC stated only where the derivation has no gap alignment (else A's bytes).
Arm B2 = LC stated, gap entries included. The LC given to each B is the deriver's own output (`hand_lc.out.txt`); the
edit is `lcxform.py`: byte sites replace the two `memchr` expressions by a loop that rejects a hit unless every stated
byte matches (c >= W, `rx_lcN[s[c-N]]`) and searches on from c+1; RUN sites gate `rx_reqrun__body`'s `return cand`.
Subjects: the census's rare and dense generators verbatim, LIT (uniform over the pattern's letters plus space, `\d` adds
digits) and RANDOM (uniform bytes 0-255), each whole, and each cut into 512-byte calls (regime `chunk512` = 4 cells).
One run per cell: instructions:u is nearly deterministic (arm A run twice: spread max x1.0001, 156 of 224 cells differ by
a few counts); rule 1's x1.044 A/A floor is never approached, rule 2/3 use IQR 0.

Patterns: the five named K>0 handoffs (`(?<=ab)c?d`, `b?(?<=ab)c`, `(?<=qz)x?a:`, `(?<=ab)\d{4,8}c`, `(?<=ab)d|xd`), the K3
representatives (`(?<=abc)z`, `(?<*abc)z`, `(?<=abc)x`, `(?<=aaa)b`, `(?<=aaaa)x`, `(?<=ab)x`, `(?<=a[bc])x`, `x(?<=ax)`), the
control `(?<=foo)(?i)bar`, and two where no LC is stated (`(?<!xc)x(?!ab)a[bc](?:xcx(?!ab)a[bc])*w`: negative, EMPTY;
`(?<=ab)c+`: wall, EMPTY; B = A bytes, not cells).

| regime | B1 verdict | B1 cells (RECOVERED / NEUTRAL / LOSE) | B2 verdict | B2 cells |
|---|---|---|---|---|
| rare | PASS | 10 / 4 / 0 | PASS | 11 / 3 / 0 |
| dense | PASS | 11 / 3 / 0 | PASS | 12 / 2 / 0 |
| LIT | PASS | 11 / 3 / 0 | PASS | 14 / 0 / 0 |
| RANDOM | PASS | 10 / 4 / 0 | PASS | 11 / 3 / 0 |
| 512 B chunks | PASS | 42 / 14 / 0 | PASS | 48 / 8 / 0 |

Per pattern B/A over all cells (B2): K3 representatives x0.43-0.83 (dense and LIT x0.43-0.52, rare x0.82-0.83);
`(?<=ab)c?d` x0.42-0.85, `b?(?<=ab)c` x0.40-0.84, `(?<=ab)d|xd` x0.74-0.84, the RUN-site cells `(?<=qz)x?a:` x0.78-1.005 (only
the LIT cell recovers) and `(?<=ab)\d{4,8}c` x0.89-1.004 (only LIT recovers), the control `(?<=foo)(?i)bar` x0.79-1.017 (no
LC difference where it cannot filter; its two chunk cells read x1.014-1.017, under the floor, listed as information).
Answers: identical on all 224 cells (count and checksum of every match), and an exhaustive differential on short subjects
(every subject up to length 6, 9 for the digit run, every start offset; 19k-350k subjects per pattern) A vs B2:
IDENTICAL on all 14 patterns (`exh_diff.py`). The dense regime flatters (its generator strips the lookbehind letters,
the design's own caveat); LIT and RANDOM are the fair readings and still PASS.

V1 check: the edit moves bytes only at the PRE site (22-24 diff lines at byte sites, 8-9 at RUN sites, each hunk the table
plus the site, in `hand_lc.out.txt`). V3 applies: at least one regime PASS, none LOSE or UNDECIDED, so the build proceeds
for (b) at the census. B1 alone already PASSES, so V4's joint (b)1+(b)2 measurement is not triggered.

## C-E1

Frozen before data (D149, `e1.py` header): B = 6; a CELL is one machine on one subject; a cell passes when >= 5% of its
subject bytes lie in seed-entered runs (entered by a seed assignment, in a non-s0 member of the seed column) LONGER than
6; the census proceeds when at least one cell in the population passes. I also report the wider "any non-s0 seed-column
state, either entry kind" number.

Instrument: counters added to a copy of the emitted C (`e1.py instrument`): every step, every run of self-loop steps in
one state, its entry kind (seed assignment at the two `primed_seed_state` sites vs a NEXT step), the state's class
(s0 / non-s0 seed-column member / other), a bucketed histogram. `s0` and the scan-head state (`stopfrom`) are read from
each artifact (`seedtab.py`): 2 of the 263 primed forward machines have s0 != 0 (`2e1e860306` s0=1, `332c1fcd12` s0=11);
`stopfrom` is set on 20. 257 of the 263 primed machines instrumented; 6 have a differing step shape and are not counted
(finding: the design's "18 at T" band reads 15 here for that reason). Population as the design names it: the 32-191
stay band (15 instrumented) plus the 9 bench lookflip machines that are primed forward machines (the other bench patterns are not primed forward machines or did not compile to one). Cells: 5 regimes on 200 KB synthetic subjects, plus the 69
bench subject files for the bench machines.

| regime (24 machines) | pooled bytes in seed-entered runs > 6 | pooled, any seed-column state | cells >= 5% (machines) |
|---|---|---|---|
| rare | 14.72% | 27.22% | 4 (4) |
| dense | 10.13% | 10.88% | 7 (7) |
| LIT | 9.89% | 11.17% | 5 (5) |
| RANDOM | 0.00% | 0.00% | 0 |
| 512 B chunks (96 cells) | 6.75% | 10.38% | 16 (7) |
| bench subjects (621 cells) | 0.00% | 0.00% | 0 |

Passing machines (all from the 555 population): 19a017a017, ce9a1b5320, c448386376 (stay 62-63), fc6e9486cb, 4f0b7bb67f
(stay 127-128: 100% of dense/rare/LIT bytes), cae6a28339, 80cc2d00b3 (rare 99.8%). These are the negative-lookbehind walk-stuck
shapes (`(?<!.)x` and kin). Over ALL 266 instrumented machines the pooled numbers drop to 1.3% (rare) because the other
machines have only short runs: the histogram shows seed-column runs concentrated at 1-5 bytes (245,590 runs) with a
tail of 2,410 runs of 256+ bytes holding 2.58M of the 3.6M bytes in long seed-entered runs.

Per ENTRY kind (specified population, all cells, 95.2M subject bytes): long (> 6) runs entered by a seed assignment 3.11%
of bytes, long runs in a seed-column state entered by a NEXT edge 1.46%, s0 long runs 0.04%, other-state long runs 0.01%.
So the seed value does not isolate seed-entered runs, as r242 F4 said; the NEXT-entered share is real (1,177 runs of 256+).

Run-length histogram per consumer (runs/bytes; the hand-off to the kit for R-54 (2)): in `e1_report.txt`
("run-length histogram"), consumers `forward-seed` (non-s0 seed-column states) and `forward` (s0 and other).

DIS-3 proxy: machines with more than 4 eligible states (non-s0 seed-column, not accepting): at stay >= 32: NONE; at
stay >= 1: 7 machines (8 states each: `91b67f645c`, `fc6e9486cb`, `3a0c71030d`, `cae6a28339`, `de5a4b1958`,
`4f0b7bb67f`, and one more). The cap-4 trigger ("more than 4 kit-accepted states") is not met at the 32-byte floor.

Verdict (V-table n/a; the design's own C-E1 clause): the frozen cut is met in four of five regimes, so E's wiring is NOT
stopped. Caveat 3 of the Summary applies.

## C-E2

Walk-stuck members: a machine whose arm-A table steps are >= 50% of the subject length on the RARE subject (whole and
512 B chunks; the regime where a skip is possible: on dense subjects steps ~ length is the walk doing its job, and 394 of
2,217 non-rare cells would otherwise count). That is a reading I fixed here, not the design's words; the design says "at
least 50% of the subject length" without naming the regime. 12 machines qualify, and 7 of the spike's 8 are among them by
pattern (`(?<!.)x`, `(?<!(?i)[a-z])x`, `(?<![\x{0}-\x{10FFFF}])x`, `(?<![^a])x`, and three `(?<=ab)z|\bw`-style alternations);
the eighth, `\w*(?<=\w\w)\b`, is not among the instrumented primed machines.

Per-state skip hand-edited in (arm E2: non-s0 seed-column state, stay >= 32, not accepting, cap 4 by stay; arm E1f: the
same at stay >= 1): answers identical on all 229 + 2,560 cells. Result: 7 of 12 recover fully (steps 1.00 -> 0.00). STILL
STUCK, 5 of 12, identical under both floors:

| machine | why it stays stuck |
|---|---|
| `a*?(?<=aa)` | nullable (`empty_admits=yes`): every position can start a match; no eligible seed state |
| `(?<=c\|zca)a*` | nullable; no eligible state at stay >= 32 |
| `(?<!foo)` | nullable, width [0,0]: matches empty everywhere |
| `(?<=ab)\|c` | nullable (width [0,1]); one eligible state only at stay >= 1, steps stay 1.00 |
| bench `layered-k4` | not nullable (width [2,6]); steps 1.83 per byte on the rare subject: its `[a-z]{3}` lookbehind and `[a-z0-9]` classes admit the filler everywhere; no seed state to skip from |

Verdict (the design's C-E2 clause, not a V-table row): non-zero, so the 2026-11-20 image-form lean goes to the OWNER
first. Per the clause E's per-state units are not stopped. My reading, for the discussion: four of the five are nullable
or per-position patterns where no skip form exists (a table step per byte is the answer), so "still stuck" there is not
evidence for the image form; `layered-k4` is the one that is.

## Verdict table

| item | rule | result | verdict |
|---|---|---|---|
| (b) at the census, B1 | V3: >= 1 regime PASS and none LOSE/UNDECIDED | 5 of 5 regimes PASS (rare, dense, LIT, RANDOM, 512 B chunks); 0 LOSE | PROCEED |
| (b) joint (b)1+(b)2 | V4 only if B1 all NEUTRAL | n/a (B1 PASS); B2 also 5 of 5 PASS | PROCEED |
| E, C-E1 | >= 5% of a cell's bytes in seed-entered runs > 6, at least one cell | 24 cells in 4 regimes; 0 on the bench subjects | PROCEED (flag 3) |
| E, C-E2 | zero still-stuck members | 5 of 12 still stuck | OWNER (image-form lean); E's per-state units not stopped |
| V1 INVALID check | edit moves bytes only at the PRE site | confirmed per arm by diff size and exact answer checks | none INVALID |

## Method

Commands (all from the worktree root `/home/pcrec/projects/pcrec/worktrees/flipcen`, scratch under
`/var/tmp/pcrec-pcrec/scratch/flipcen/`, evidence scripts in `docs/dev/lanes/flipcen_evidence/`):
- Build: `make -j12` (rc 0).
- Premise: `build/pcrec --list-source F` over every `tests/**/*.rxt` with the file name prefixed: 8,088 `pattern` blocks
  (identical to fliploss1's `all.tsv`); `python3 -I fliploss1_evidence/census.py build/pcrec all.tsv m_all` then
  `awk -F'\t' '{print $3"/"$4}' m_all/census.tsv | sort | uniq -c`: dfa/vm 555 (as fliploss1, premise holds), dfa/dfa 364,
  vm/vm 649, ERR 150. `awk -F'\t' '$4=="handoff"' fliparch_evidence/pop_at_T.tsv | wc -l` and the stamp counts in lc_report
  reproduce 202 handoff statements, and the K distribution of the handoff entries (-4:2, -3:9, -2:4, -1:1) reproduces the
  design's C-T4. `seedtab.py` finds 263 primed forward machines (the design's C-T5 count).
- C-b1 population: `python3 -I evidence/lc_census.py build/pcrec m_all/census.tsv lc.tsv` (about 5 s) then
  `evidence/lc_report.py`; tighter reading with `LC_TIGHT=1`.
- C-b1 cells: `scripts/boxlock run --label flipcen-hand -- python3 -I evidence/hand_cells.py build/pcrec hc cells.tsv`
  (taskset -c 7, `perf stat -e instructions:u`, one run per cell, A run twice), then `cells_report.py`; soundness:
  `exh_diff.py hc cells.tsv`.
- C-E1/C-E2: `python3 -I evidence/e1.py build/pcrec e1 m_all/census.tsv /home/pcrec/projects/pcrec-bench/bench/lookflip`
  (counters only, no perf; about 80 s) then `e1_report.py e1.tsv m_all/census.tsv`. The bench checkout was read only.
- No box lock was needed beyond the perf step; nothing ran after 19:50; no queue jobs.

Limits stated: hand-edits are not the kit's render (D186: a census cell and a later representative cell are two cells);
instruction counts only, so branch-heavy cost is not seen (fliploss1 saw cycles exceed instructions on K3); the LC deriver
refuses calls, conditionals, non-ASCII and `\p`, so 17 population statements and many VM-only patterns are unparsed
(listed); lookahead-body bytes in runs (45 entries) are unmodelled; the per-branch mandatory-position unlock is not
counted; the 6 primed machines with another step shape are uninstrumented; SIMD was not touched (D210).

## STATE AT HANDOFF

Census complete; report and evidence committed on lane/flipcen. Nothing owed, no queue keys. Rulings file
`flipcen_rulings.md` read at start and before this report: empty; last R-n applied: none. Next for the manager: the build
go for (b) (units 2b, 2d, 4, 5 stay in), E's units 2c and 6 stay in (C-E1 PROCEED), and the owner discussion on C-E2's
image-form lean, with caveat 2 (`(?<=ab)c+` EMPTY) and caveat 3 (bench subjects 0%) in front of it.

OWED: none
