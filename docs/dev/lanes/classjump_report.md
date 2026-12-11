# classjump — lane report (DESIGN, R-52 [KIT-CLASSJUMP])

Lane classjump (opus), 2026-12-10, base 4ecad482a, branch lane/classjump. The deliverable is
`docs/design/memfn/class_jump.md` **rev 1** (PROPOSED, ready for a `pcrec-critic design` round). The evidence is in
`docs/design/memfn/class_jump/`. No kit, `src/`, `cli/`, `lib/` or `tests/` file was touched (NO BUILD GO). All timings
are directional (Mac M1 Max, gcc-16 16.2; D144 add. 1), taken under the Mac suite lock (owner classjump), one batch at a
time, load 2.1-2.65.

## Summary

- **The premise holds** at 4ecad482a. The site map (class_jump.md §1, every row with its grep) shows all four arms as
  ROWS:
  - arm 3 is a FIND row `D-jump` ahead of D-hors in `fd_rows[]`, a search-renderer row `B-jump`, and a support row
    `JUMP -> RESTART`;
  - arm 4 is a SIMD row of B-jump, composing V (R-4).
  One remodel comes first: R0, a zero-mover through pcrec-architect. `skip` becomes a proved RANGE of plan entries, so
  that the candidate test can drop B's proved window.
- **New finding: B as specified LOSES where windows PASS.** At `\d{32}`, back-to-back matches (`exactk`, `solid`) cost
  B 1.7-2.3x today's A. This reproduces Linux job 711's LOSS. The unrolled front spelling (`J-front`, job 711's FJUMP)
  narrows it to 1.16-1.24x.
- **At D-hors's sites (`[0-9a-f]{32}`) every B spelling with a table beats today in EVERY regime** (0.09-0.92, MAC).
  With pcrec's range predicate, B loses `solid` 1.37x and `exactk` 1.10x. So rev 1 admits arm 3 where D-hors fires
  today (a uniform window plus HORS_MIN), gated per target by the membership column (R-8). Rare classes (`\d`) wait for
  L0 and the owner's K-1 ruling (Q-2).
- **D-hors's 1.05-1.24x hit-dense loss is EXPLAINED** by counts and asm. At hit-dense, D-hors does A's work plus one
  dependent `sh[]` load per failed verify; the loss is a fixed per-failure overhead, about 1 / (verify length). Arm 3
  is the fix at uniform windows.
- **The `\w{40}` loss is fixed by a 256-byte table ON THE MAC (R-8: MAC DIRECTIONAL).** The range predicate is 3.7x
  DFLT at hit-dense and 6.5x in the pass regimes; the table beats DFLT everywhere. At `\d` (one range) the table ties
  or wins the scalar layer and loses `dlog` inside arm 4 (1.06-1.43). The spelling becomes a membership ROW keyed
  (ranges, layer, TARGET), filled by data, with x86 defaulting to range until L0 measures it.
- **R-4 answered.** V's reduction yields no lane, so ONE output is added: a `reduce` column (ALL / LAST) on V's level
  table. x86 needs no new cell; arm64 needs four `shrn` cells in levels_c.def.
- **R-5 answered and DERIVED.**
  - The backward distance is about L/2 with runs and geometric (1/(1-p)) with lone class bytes.
  - c_s 0.455 ns/B, c_b 0.79 ns/block, F 6.6-8.9 ns per entry, so N = F/c_s = 15-20 and JUMP_V_K_MIN = 2N = 40 (Mac).
  - No single head holds every regime (head 4 is the minimax).
  - Arm 4 therefore reaches NO cover site at today's width 32.
- **R-6 measured: three compositions of arm 4, no single winner (K-1).**
  - 4c (jump back full width, ascending) wins the pass and failure-dense regimes: exactk 0.37-0.82 of B, solid
    0.30-0.47.
  - It reads the full width whenever a run passes the head: 33x 4a's blocks at `\w{1000}` English (counts).
  - 4a (back-first) is the long-K choice.
  - 4b (forward-first) wins nothing by a margin and doubles the blocks on solid. Its resume-past-end is already 4a's
    `F-lane`.
  - Derived rule: 4c iff K < W·F/c_b (about 180 on the Mac), else 4a; 4b is FILED.
  - The run-END question ({min,max}) is pcrec's: noted with R-7's trigger, not designed.

## Premise

- Measured at 4ecad482a:
  - `\d{32}` renders `RX_DFA_SCAN "cover"`;
  - `[0-9a-f]{32}` renders the cover with D-hors (2 reads of `rx_mf1_sh[`);
  - `\d{64}` and `\w{40}` render `unanchored` (C15 width-limit 32).
- classscan's oracle: 390,195 cases, 3,901,950 runs, 0 mismatches.
- STOP RULE: not met. Every arm is a row in an existing table (class_jump.md §1.4).

## Design

class_jump.md rev 1:
- §0 GOALS;
- §1 the SITE MAP (13 writer sites, 8 selection sites, every binder and sabotage row by grep);
- §2 the four arms;
- §2.5 the derived cut-over;
- §3 the scope items;
- §4 the measurement plan;
- §5 checks;
- §6 units;
- §2.6 R-6's three compositions;
- §7 Q-1..Q-10;
- §8 directional evidence.

Units, in order:
1. **R0**: `skip` becomes a range; zero movers; via pcrec-architect.
2. **L0**: the Linux study job.
3. **U1**: the membership row `wf_memrows[]` keyed (ranges, layer, target), `M-own-table`; x86 `M-range` until L0.
4. **U2**: arm 3: `D-jump`, `B-jump`, `wf_jumprows[]`; D207 program-only, with the identity (B) re-pinned.
5. **U3**: arm 4 (compositions 4a/4c by the K rule). Conditional on Q-4's width; its NEON half waits on R-48 N1.
6. **U4**: rare-class admission. Conditional on Q-2.

## Arms

1. **Today's COVER (A)**: B-walk to a member, verify, C + 1. The deny fallback for every other arm.
2. **D-hors (built)**: probe `S[C + whi]`, `C += SH[B]`. At hit-dense it is A's work plus a dependent `sh[]` load per
   failure (1.24/1.15/1.06x at K 16/32/64).
3. **B (scalar jump; SIMD-off)**: miss -> C += K; hit -> back walk with remember; resume past the RIGHTMOST failure.
   The verify spelling is a declared row (`J-loop` = the owner's, `J-front` recommended minimax, `J-rev`).
   - Admission: D-hors's uniform windows.
   - Deny: `no-<TBD-jump>`.
   - Proofs: §2.3.
4. **B + SIMD (SIMD layer, off by default)**:
   - scalar head (4), then 4a (the back step by V blocks reduced to the LAST lane, then the forward confirm = V
     itself: `F-v`, or `F-lane` measured) or 4c (the full width ascending, then V), chosen by K < W·F/c_b;
   - x86 w32/16 (movemask, clz), NEON 16 (shrn, clz);
   - admission K >= 2 ceil(F / c_s); deny `no-<TBD-jump-vector>`;
   - proofs in §2.4 and §2.6: NEON oracle 6,243,120 runs per head and 26 mutants (22 killed, 4 EQUIVALENT); AVX2
     oracle under Rosetta, 5,462,730 runs per head; all 0 mismatches.

## Measurement plan

- **L0 (owed, Linux, now)**: queue job `300-classjump-dirtime` = `docs/design/memfn/class_jump/linux_job.sh`.
  - Pinned to CPU 15 with taskset; gcc -mavx2.
  - 30 arm names (B spellings, arm 4 heads, R-6's 4a/4b/4c at heads 0 and 4, each with its R-8 table form, `\d`
    included) × 5 cells × 7 regimes, two rounds; every arm checked against the oracle cases first.
  - Completion line `classjump-dirtime: DONE rc=0`; EST 3700 s, CAP 7200 s, idle-ok.
  - Dry run rc 0 on the Mac; Rosetta rehearsal (one round, rand) `DONE rc=0`, 135 x86 arms, 0 oracle mismatches.
  - It decides Q-1 and Q-2, re-derives c_s, c_b, F, JUMP_HEAD, JUMP_V_K_MIN and the composition rule on Zen 4, and
    reads the x86 membership column (Q-10).
- **Cards** (C6-shaped, each shipping with its form):
  - CJ (arm 3 vs today, SIMD-off, NO LOSS);
  - CJm (the membership row);
  - CJV (arm 4 vs B at SIMD-on, D147: NO LOSS + one WIN).
  Their jobs are written by U1/U2/U3 on `cards.py time`'s pattern (`^cards: time: DONE rc=0$`).
- **Real sites**: span_seed.rxt's multi-range `{32}` rows, partd_required.rxt `[0-7]{32}`.
- **Bound cells**: K 16, 256, and `[ab]{1000}`.
- **Regimes**: cards.py's REGIMES plus near-miss-in.

## Checks

- **G2-J / G2-JV / G2-M**: against the scalar byte loop over GENERATED uniform-window sites and sets, with guard pages;
  `g2_win_ref.c` gains `D-jump`.
- **The oracle**: classscan's python3-`re` harness, reused by path.
- **Sabotage placeholders** S<TBD-1..13>.
- **Binders that move**: S3500/S3501 anchors (R0), skippins, renderer/purity/support rows, rows.tsv, decider_census,
  measured_axes, emit_sweep IDENT_MEMFN, and C6's hex cells (Q-6).
- **D207**: arm 3 is PROGRAM-ONLY, unless main rules the removal of the `sh[]` comment block scaffolding (Q-3). In that
  case the readers of abi 115 are listed in §5.5. Arm 4 is an interface event (a FORMS token).

## Open questions

- **Q-1** The verify spelling default: recommend `J-front`, to be confirmed at L0.
- **Q-2** (owner) K-1 at rare classes, which win 10-250x on miss text and lose 16-24 % when back-to-back: recommend
  strict K-1 for now.
- **Q-3** (main) Is the `sh[]` comment removal scaffolding? Recommend no.
- **Q-4** (main) The C15 width: include CJ's K 64/1000 bound cells in cover_cap's timing.
- **Q-5** Leave D-hors at non-uniform windows (with a trigger).
- **Q-6** CJ supersedes C6 at uniform hex windows.
- **Q-7** U3 waits on the width (JUMP_V_K_MIN 40 > 32). `\w{40}` rand's 1.3x at every head is filed.
- **Q-8** The forward resume: `F-v` (V unchanged) as the default; `F-lane` only on a WIN.
- **Q-9** The composition rule: 4c iff K < W·F/c_b, else 4a; 4b filed; CJV carries a `\w{1000}` English cell.
- **Q-10** (main/owner, R-8) The membership spelling: an OPEN per-target measured column; x86 `M-range` until L0.

## STATE AT HANDOFF

- OWED: none. The L0 Linux job is the manager's to queue; this lane queued nothing.
- The last ruling applied is **R-8** (R-1..R-8 all applied: R-4 in §2.4, R-5 in §2.5, R-6 and R-7 in §2.6, R-8 in §3.2
  and every table statement). The rulings file was re-read before each commit, before each timing batch and before this
  report.
- The Mac suite lock was released after each batch (head sweep 23:37, compositions 23:50, `\d` table 23:53).
- The scratch dir is `/var/tmp/pcrec-claude/scratch/classjump/` (rendered artifacts, binaries, rehearsal); nothing in
  it is committed.
