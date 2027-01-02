# r69z1 report: R-69 version 2 at class z only (lane/memfn-r69z1)

STATE: delivered (the proof is done; the Linux pins and the sabotage re-aims are OWED, see below)

## Approach
I made one change, a condition on the site's data. The loop slot's one predicate
(`memfn/src/window_ren.c` `loop_walk_holds`) now requires `w->chi == 0 && w->off[w->stop_ix] == 0`.
Before, it required `chi >= 0 && d >= 0`. The kit's w is `chi`, the largest core offset:
`wf_bound` writes it as `C + w < N`. Its d is the stop's offset, which the walk head writes as
`C + d < N`. These are the same two numbers the draw scripts read from O's text
(`fresh69.py` `window_w` and `u2time_lib.walk` give `d`; `fresh69b.py` `cls_of` gives `z`
for d = w = 0 and `wd` for w > d). So the kit's z predicate and job 114's `z` are the
same class. The judge below cross-checks this on every site (0 mismatches).

At a w > 0 site the slot is now empty. The search loop is then today's inline loop, so
no copy of O's code is needed. The z sites keep version 2's text unchanged, in both WT kinds:
- where the test is `(1)`, the one-arm `#else` walk;
- where the test is real, the two-arm block and the PLACE CLAUSE.

The `d > 0` spellings in `wf_loop_define` (LIM and the `P[d]` stop read) are now reached by
no site. I left them as the form's general text and gave them a comment. See the finding below.

I kept abi 126. The w > d sites differ from O only in the abi number. The z sites carry new
scaffolding (the WT/WL macros), so the bump stands. O is abi 124: every artifact differs from
O in its abi lines (`(abi N)`, `.abi = N`, and in the `.h` files the `PCREC_RX_ABI_H` pair).
Every "byte-identical" below masks those lines and nothing else.

Spec hunks: `tuning.md` §2.67¶1, ¶3, ¶4 and §2.43¶3c, and the `registry.md` §6¶8a `walk-loop`
row. I also updated the `walk-loop` text in `options.def` and the note in
`tests/memfn/decider_census.tsv`.

## Proof (Mac, gcc-16; trees r69z1, O = worktrees/r69z1-o at c51bc6c0a, V2 = worktrees/r69z1-v at ba9473e61)
Classification: each site's class is read from **O's emitted text**, the draw's own method (the
WV define gives d, the inline loop's bound gives w, `if (1)` gives the wt kind). It is checked
against the **WL text the kit writes** in N and in V2, not against an MFTRACE build.
`r69z1_evidence/judge.py`.

| population | artifacts | z one (WL) | z test (WL) | z, no WL anywhere | wd (V2 had WL) | wd, no WL anywhere | w = d > 0 (V2 had WL) | table walks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 593 rows (.c) | 593 | 120 | 120 | 20 (`five`) | 238 | 19 (`five`) | 2 + 1 five (g0085, g0104, g0181) | 73 |
| corpus c-default (unique) | 6906 | 183 | 7 | 29 (5 compares) | 28 | 0 | 4 (3 at d=w=1, 1 at d=w=2) | 173 |

Artifacts, judged whole. No artifact mixes the classes: no artifact in either population has a
second walk site (every WV and WL is handle 1). The per-site path (diff hunks attributed by
handle) is written but was exercised 0 times.
- (a) **Artifacts with no z site are all identical to O**: rows 353 of 353; corpus 6716 of 6716.
- (b) **Artifacts whose loop sites are all z are all identical to V2**: rows 240 of 240; corpus 190 of 190.
- **Movers against O**: exactly the z-site artifacts (rows 240, corpus 190 unique = 273 sweep keys).
  The reason: they take the WL/WT macros.
- **Movers against V2**: exactly the non-z artifacts where V2 wrote WL (rows 240 = 238 wd + 2 with
  w = d = 2; corpus 32 unique = 42 sweep keys = 28 wd + 4 with w = d > 0). The reason: they keep O's
  inline loop.
- 0 unexplained.

emit_sweep (PCREC_BOXLOCK=0, --jobs 4, --twin-normalize, against O and against V2): c-vm and
composition have 0 movers both ways. The c-default mover keys map one to one onto the classes
above (`sweep_movers_crosscheck.txt`: equal True, both sides).

Deny, on the 593 rows:
- mine with `--memfn=no-walk-loop` = O, 0 differ;
- V2 with `--memfn=no-walk-loop` = O, 0 differ;
- mine with `--memfn=no-walk-vector` = O with `--memfn=no-walk-vector`, 0 differ.

The deny restores O at the z sites because it empties the same slot the predicate narrowed.
`walk-vector`'s deny empties the function slot, which the loop slot requires.

Main since O: origin/main 8c5b9f3f4 is 45 commits on. Nothing under memfn/src, memfn/include,
src, lib, cli or include has moved. Only test scripts have (memfn/tests/*, tests/memfn/run_*.sh).

`make CC=gcc-16` and `make strict CC=gcc-16` are clean. `scripts/m6read_check_sab_anchors.py` is clean.

## Round 2: rulings R-1 and R-2 (review r459)
**(ii) The d > 0 spelling is deleted** (commit 36aa7da3b, a commit of its own, D77). In `wf_loop_define`, LIM is
`S + N` and the stop is read at `*P`. `wl_stop_byte` is gone.
- The home of the w > d text is **ba9473e61**. It is named in the `wf_loop_define` header comment, in
  `memfn/docs/ideas.md` (entry 2027-01-02) and here.
- S5993 is retired, with a note in the header of `run_sabotage_matrix.sh` (simdfloor block), and
  `tests/ci/cloud_mech_shards.tsv` is regenerated (`make cloud-reweight KIND=mech`).
- S6075: the D1 line is dropped. Its LIM plant is re-anchored on the one LIM line. It keeps its claim:
  `if (w->chi)` folds; at w = 0, `S + N` is already the window's bound, so the part of the plant that shows
  is the cut of the stop path's bound test.
- **0 movers against 70886725f:** 593 rows (1186 files, 0 differ); emit_sweep c-default, c-vm and
  composition all 0; deny `no-walk-loop` = O on the rows.

**(i) Re-aimed rows.** Only the witness changed; the plant and the claim are untouched. Each witness is a
d = w = 0 site with a REAL window test:
- `\b[A-Z]` (tests/shown/group_shapes.rxt): S5990 (the WL line), S5991, S5992, S5996, S5997, S5999
  (DEFAULT-WL) and S6075 (D0, and the stop bound, now `C < N`);
- `\b[\xc7-\xff]` (a RAISE site): S6017.

That is 8 rows. S5999 lost its reach too, which the first report missed. On the Mac, REACH is 9 of 9
(`reach_walkloop_rows_r1.txt`) and the reach-arm lint is green. **List of rows with no z witness:**
none but S5993 (retired) and S6075's D1 line (dropped). No row is called detected: detection is the job's.

**The checks that read the same witnesses, re-aimed in the same commit (cdd7ae5ab):**
- `wrap_shape_check.py --form walk-loop`:
  - witnesses `\b[A-Z]`, `(?<![a-c])\d` and `\b[\xc7-\xff]`;
  - R-69's four w > 0 witnesses are now NULLS (today's text);
  - the controls run on `\b[A-Z]`. At w = 0 the bound cut is the fold itself, so `literal`'s control
    cuts the hint, and `undo`'s edits WT's body;
  - floors re-pinned 222/108 -> **190/73** (Mac, --every 1).
- `compiler_agnostic_check.py` (d): its witnesses, `--features all`.
- `simd_floor_check.py`: the WL-pair witness.

**Two defects in the check, found because the witnesses moved:**
1. The PLACE-pair clause demanded a pair at a ONE-ARM block under a vector level. The kit writes none
   there by design. P2's own one-arm witnesses were red at every vector target at **ba9473e61 too**
   (`(?:[.!?])`, `[^ac]`, the mixed set, `[ab]|[cd]`; V2's own check, --every 1000).
2. The `one-arm` control cut the file's first `#endif`, not the block's.

Both are fixed. On the Mac: wrap_shape walk-loop 98 passed, 0 failed; compiler_agnostic 15/0;
decider census 126/0.

Identity (A)/(B) is self-pinned to 36aa7da3b (`run_recursion_identity.sh`). It is verified by the job.

**(iii) The job** is `docs/dev/lanes/r69z1_evidence/140-kit-r69z1pins` (R-2: number 140). It runs at the
FROZEN tip, not before 2027-01-02T03:30, in a detached worktree it makes itself. Its 11 stages:
- build;
- strict;
- test-codegen;
- test-registry;
- test-rxtsource;
- test-memfn-simdfloor;
- test-memfn-rows;
- test-memfn-g2;
- test-memfn-d3floor;
- the abi-126 census;
- the 8 rows in one mech run.

Last line: `r69z1pins: DONE stages=11 red=R mech_rows=N`. Rule conflict, for the manager: BOILERPLATE
sends more than three rows to a cloud `mechrows` run; R-1 asks for them in this job. The job follows R-1.

## Findings / OWED (Linux and the manager)
1. **REACH witnesses lost.** The walk-loop sabotage rows were aimed at w > 0 sites
   (`reach_walkloop_rows.txt`). They are unreached on this branch and reached on V2:
   S5990, S5991, S5992, S5993, S5996, S5997, S6017 and S6075 (all three lines).
   - Re-aim candidates at z sites: `[L-\xff](?!x)` (two-arm: condition, hint, the `S + N` limit,
     the use); `\b[\xc7-\xff]` (RAISE clamp and start).
   - **S5993** (the stop read at `P[d]`) and **S6075's D1 line** have no reachable site. The
     `d > 0` branches are dead code. Ruling asked: delete them and retire S5993, or keep them.
   - Also aimed at w > 0 witnesses: wrap_shape_check's walk-loop form (`\d{8}`, etc.).
2. **Linux pins that move:** the walk-loop floors (222 byte / 108 utf8), the identity (A)/(B)
   pins, the D3 floor, G2, make test and mech. I did not run them on the Mac (per the brief).

## STATE AT HANDOFF
Rulings file re-read: R-1 and R-2 applied (R-2: the job's number 140). OWED: job 140's verdict (Linux). Scratch: /var/tmp/pcrec-claude/scratch/r69z1
(about 0.9 GB of regenerable artifacts). Proof trees: worktrees/r69z1-o and worktrees/r69z1-v
(about 440 MB each, detached, no changes).
