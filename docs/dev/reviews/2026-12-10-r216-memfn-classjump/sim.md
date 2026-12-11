# CRITIC SIM: r216 memfn-classjump

## Findings

### SIM-1 CONFIRMED (design/speed; effort small text + a re-derivation; blast: U3 admission, Q-7, CJV bar) — arm 4's admission and its "stated residual" are read against J-loop (B), not against the scalar default the design itself recommends
- Subject: §2.5 item 5 "Under K-1, arm 4 at K >= 40 carries the stated residual: dlog 1.01-1.07 at head 4 ... That is the
  bar CJV must clear"; §2.6 table "ratio to B, or to BT"; §2.3/Q-1 "**Recommendation**: `J-front` as the default";
  §4.3 CJV compares V against "J@on (`--memfn=no-<TBD-jump-vector>`)", i.e. arm 3's SHIPPED spelling; D147 "SIMD must
  beat the CURRENT best scalar".
- Recomputed from committed round-2 lines, WITHIN ONE FILE (no cross-batch division): arm 4 / J-front (BF, or BFT at
  multi-range), `exactk`:
  - `out/dtab_g16_{1,2}.txt` `\d{32}`: B4h4 1.59/1.60, 4a (c4ah4) 1.61, 4c (c4ch4) 1.31/1.32; table forms 1.42-1.75.
    Both rounds agree (to 0.01).
  - `out/heads_g16_2.txt` `[0-9a-f]{32}` b4h4t/bft 1.80 (`unroll` 1.75); `\w{40}` b4h4t/bft 1.49 (`unroll` 1.50);
    via B (cross-file, *): 4a 1.47*, 4c 1.18* at `\w{40}`.
  - at K 64 every composition holds against BF (exactk 0.69-1.05, all other regimes <= 1.0; dtab, both rounds).
- So at K = 40 = JUMP_V_K_MIN (the doc's own admitted boundary) every arm-4 composition reads exactk 1.18-1.49x the
  recommended scalar default: a standing LOSS at FLOOR_MIN 0.15 for b4h4/4a, borderline for 4c. The residual the doc
  states (dlog 1.01-1.07) is computed against B. Against B the same cell reads 0.86-0.87 (a WIN) — the baseline flips
  the verdict. §8.4 (ratio to best scalar) already shows B4h2 exactk 1.48 at `\d{32}`; §2.5/§2.6's readings do not carry it.
- Also: with BF as the baseline the JUMP_HEAD minimax flips from head 4 to head 2 (worst cell 1.62 vs head 4's 1.80,
  `heads_g16_2.txt`, exactk at `[0-9a-f]{32}`), and NO head holds K-1 at K <= 40.
- Against J-rev (BU), the other candidate default, arm 4 loses `\d{64}` dlog 1.59-1.64 (`unroll` within-file).
- Fix shape: state the baseline per Q-1 outcome (arm 4 is judged against whichever `wf_jumprows[]` default L0 picks);
  re-read §2.5 item 5, the head minimax, and §2.6's table against BF/BFT; the measured exactk boundary vs J-front lies in
  (40, 64], which is what the doc's own inequality gives (SIM-2: 2d* = 48), not 40.
- Re-run: `python3 -I RD/sim/vsbf.py`, `RD/sim/mm.py` (parsers of the committed out/*.txt only).

### SIM-2 CONFIRMED (design; effort small; blast: JUMP_V_K_MIN, Q-7, L0's re-derivation recipe) — N = ceil(F / c_s) is not the solution of the doc's own cut-over inequality, and F is taken from cells and an arm the rule never governs
- Subject §2.5: "the SIMD step pays iff c_s · d > c_b · ceil(d / W) + F_r ... **N = ceil(F / c_s) = 15-20 bytes** ...
  **JUMP_V_K_MIN = 2N = 40** (Mac, from B4's largest F; the fits span 30-48)".
- Recomputed constants HOLD: c_s 0.4553 (0.4546 ns/B x 1 MiB / (1,048 x 999)); c_b 0.7889; F(B4 - B per hit, grid
  round 2, exact hits from count_run.txt histograms: 1339/1776/630/891) = 8.93/8.38/7.49/6.59; F(B4b) 10.81/10.39/9.82/9.30.
- (a) Solving the stated inequality (smallest d with c_s d > c_b ceil(d/W) + F): F 8.93 -> d* 24 at W 16 (22 at W 32), so
  2d* = 48 (44), not 40; F 6.59 -> 36; B4b's 10.81 -> 56. The span is 34-56, not 30-48. The projection drops the c_b
  term it just wrote. (b) F is "B4 - B": B4 on a lone hit runs the back block AND the forward-confirm block (cj.h
  cs_B4 lines 85-91), so F already contains ~2 c_b and a forward block; the back step alone (B4b, the step R-5 asks
  about) gives 9.3-10.8 -> N 21-24 -> 42-48. The doc picks "B4's largest F" without saying why the step's own arm is
  not the source. (c) Every F source cell is `\d` (rand/eng `\d{32}`, `\d{64}`). Rev 1 admits arm 3 (hence arm 4) only
  under SF_HORS_DENSE, which excludes `\d`. At the admissible dense classes F (b4t - bt per hit, grid round 2) is 6.13
  (`[0-9a-f]{32}` rand) and 4.85 (`\w{40}` rand) -> 2N 28 and 22: by the doc's own formula over the cells arm 4 can
  reach, K_MIN would be < 32 and arm 4 WOULD reach `[0-9a-f]{32}` at today's width — and SIM-1 shows that cell loses
  exactk 1.80x to J-front. The formula predicts neither boundary the data shows.
- Q-7's conclusion (U3 waits on width) survives (a)/(b) (all >= 34) but not (c); the robust statement is SIM-1's
  measured exactk boundary, not the 2N projection.
- Re-run: `RD/sim/F.py`, `RD/sim/F2.py`.

### SIM-3 CONFIRMED (design; effort small text, relabel; blast: U3's SIMD column, S<TBD-13>) — the composition rule "4c iff K < W·F/c_b" (~180) rests on a premise its own data refutes; K does not separate 4a from 4c in the measured cells
- Subject §2.6 item 4: "4c costs (K / W) · c_b per hit that passes the head, against the fixed F that 4a's exit spends.
  So **4c iff K < W · F / c_b**: Mac 16 · 8.9 / 0.79 ≈ 180". Arithmetic holds (181.1; 4a's own >= 1 block makes it
  W(F + c_b)/c_b = 197; with B4b's F, 219).
- Premise test 1 (4c pays no F): at head 0, per-hit overhead NET of counted blocks (cjcount_run.txt blocks x c_b, scalar
  loads x c_s, comp_g16_2 times, exact hits): 4a 8.88/8.12 ns, 4c 7.22/6.75 ns (`\d{32}` rand/eng); `\d{64}` rand 7.21 vs
  4.94. 4c pays 60-90 % of F too (its resume r = x + 1 still waits on the lane reduction, part of F by §2.5's own
  description). The F difference is ~1.5-2.3 ns, not 8.9 -> crossover of order W·2/c_b ~ 40, not 180.
- Premise test 2 (the model's prediction at a measured cell): `\w{40}` eng, head 4, cjcount: 4a 12.8 blocks/KiB
  (~= SIMD entries), 4c 24.3. The model predicts 4a slower by ~12.8 x 8.9 - 11.5 x 0.79 ~ 105 ns/KiB (~43 % of BT's
  243 ns/KiB). Measured: 4a 0.92, 4c 0.96 (4a FASTER; round 1: 0.94/0.99).
- What actually separates them is the REGIME, at every K: 4c wins exactk at K 32, 64 AND 1000 (0.74/0.37/0.11 vs 4a
  0.91/0.51/0.13); 4a wins or ties the short-run cells at K 40-64 (`\w{40}` eng/dlog, `\d{64}` rand). Only hitdense flips
  with K (4c 0.52 vs 0.55 at K 64; 4a 0.14 vs 0.18 at K 1000). Re-swept by count (`cjcount_h4`, K 40..1000): 4c's
  `\w` eng/dlog blocks/KiB stay flat at 16-24 while 4a's fall ~1/K, so 4c's per-KiB penalty does not grow with K.
- Neither choice reads a LOSS vs B at any measured cell, so K-1 vs B is not breached; the finding is the label: the rule
  is not DERIVED (D149) from a model its cells confirm. Fix shape: label the K column a MEASURED trade (or default 4c,
  the pass-regime winner at every K, keeping 4a behind the `\w{1000}`-English CJV cell §2.6 already owes), and aim
  S<TBD-13>'s plant at whatever the column becomes.
- Re-run: `RD/sim/fsplit.py`; `RD/kit/bin/cjcount_h4 eng w K` for K in 40 64 96 128 180 256 512 1000.

### SIM-4 CONFIRMED (maintenance/check; effort trivial; blast: U2's rows.tsv witness, REACH) — the proposed `fd D-jump` witness cannot reach D-jump under the design's own JUMP_K_MIN
- Subject §5.4: "rows.tsv (a `fd D-jump` witness `[0-9a-f]{8}` with its deny control ...)"; §2.3 "K >= JUMP_K_MIN = 16";
  §1.4 "A uniform window that `D-jump` declines (... out of its K range) walks on to D-hors, exactly as today".
- Constructed outcome: `W/build/pcrec -p rx --pattern '[0-9a-f]{8}' -o -` (Pattern header checked): RX_DFA_SCAN "cover",
  `rx_mf1_sh[256]` max shift 8, i.e. hors_window's K = 8 (`[0-9a-f]{17}` -> 17, `[0-9a-f]{32}` -> 32). K 8 < 16, so
  first match walks on to D-hors: the witness fires D-hors, never D-jump, and its deny control moves nothing.
- Also: §4.3's CJ bound cell "`[0-9a-f]{17}` (K 16)" is K 17 by the same reading (the window is the whole count); the
  K_MIN edge cell is `[0-9a-f]{16}`, and the K 15 decline cell is unlisted.
- Fix: witness `[0-9a-f]{16}` (or {32}); keep `[0-9a-f]{8}` as a D-hors (uniform, below K_MIN) witness beside the
  non-uniform re-aim; relabel or replace the CJ bound cell.

### SIM-5 SUSPECTED (answer, if implemented as worded; effort trivial text + one G2 draw; blast: U2 D-jump admission, S<TBD-5>) — SF_UNIFORM_WINDOW is worded over PLAN positions, and the plan drops full-set offsets
- Subject §1.4: "SF_UNIFORM_WINDOW: every plan position in [wlo, whi] tests the SAME set"; §2 Notation: "all positions
  testing one set X"; the miss-shift lemma (§2.3) needs EVERY offset in [wlo, whi] to test X.
- The plan does drop offsets: window_verify.c `bound_by` ("minus every position ... whose meet is the full set (it tests
  nothing)"), and hors_table's comment handles "every byte where an offset is untested" inside [wlo, whi]. Probe:
  `[0-9a-f]{8}[\s\S][0-9a-f]{4}` emits a verify over offsets 0-7, 9-11 (offset 8 absent from the plan).
- Constructed outcome: a window [wlo, whi] whose core holds one untested offset h, every PLAN position testing X. The
  §1.4 wording admits it; a non-member byte at C + whi then sits on offset h for C' = C + whi - h in [C, C + K - 1],
  so `C += K` skips a real candidate (a missed match). The emitted D-hors sh table cannot tell whether today's cores
  span such a hole (a hole bounds the shift exactly like the window's end), so whether pcrec can hand one is not
  shown here; the kit's G2 stream can (core facts are host-stated), but §5.1's G2-J draws "255 members" and never a
  full-set position INSIDE the uniform window, so its CONTROL cannot fail on this.
- Confirm: one G2-J draw with a full-set offset inside the core, or a grep of pcrec's core writer for a full-set
  position inside a core. Fix: define the fact over OFFSETS ("every offset in [wlo, whi] is a plan position testing X"),
  and add that draw to G2-J and to S<TBD-5>'s detector.

### SIM-6 CONFIRMED (doc/evidence precision; effort small; blast: §2.5 head minimax's worst cell, §2.5 item 5's residual, §2.6 table) — cited ratios rest on 4-decimal timings one quantum apart, and on single-round cells that move 13-22 %
- `\d{1000}` rand/eng/dlog/nearmiss times are printed at 0.0005-0.0019 ns/B (heads_g16_2, comp_g16_2, grid, unroll;
  16 such lines in comp, 16 in heads). The cited "1.07 (`\d{1000}` dlog)" (§2.5 item 3, the head minimax's named worst
  cell; item 5's residual upper bound) is 0.0015/0.0014: the true ratio lies in [1.00, 1.15). §2.6's `\d{1000}`
  nearmiss 1.20 (4a, 4c) and 4b's eng 0.83 are 0.0006/0.0005 and 0.0005/0.0006: [1.00, 1.44) and [0.69, 1.00).
  "spread median 0.12 %" says nothing about these cells.
- comp's round-to-round max: `\d{64}` B eng 22 % (the denominator), so §2.6's `\d{64}` eng row 0.76/0.73/0.78 is 0.93/
  0.90/0.94 in round 1; `\w{40}` 4b rand 1.04 (round 1: 1.19); `\d{64}` dlog 4c 0.82 (round 1: 0.74, beating 4b's
  0.81 — so §2.6 item 3's "4b's best, `\d{64}` dlog 0.79 against 4a's 0.89" names neither the rule's pick at K 64 (4c)
  nor a stable margin).
- Fix: print ns/B with enough digits (or ns per hit) at K 1000; mark single-round cells whose r1/r2 spread exceeds the
  margin they carry; take the min (or both rounds) where a verdict hangs on a cell.

### SIM-7 CONFIRMED (doc; effort trivial) — mutant arithmetic: 25 mutants / 21 killed, not 26 / 22
- §5.2: "**26 mutants: 22 killed, 4 EQUIVALENT.** R-6's 11 ... Of arm 4's 14, 12 are killed and 2 EQUIVALENT". 14 + 11 =
  25. `oracle_run.txt` has 25 MUTANT lines (24 + the appended `c4b_cap_K2_head0`): 21 killed, 4 SURVIVED
  (fwd_lane_lowest, b4_resume_m, c4b_cap_K1, c4b_cap_K2). R-6's 11 = 9 killed + 2 survived (§2.6's "8 killed" list + the
  head-0 cap kill).

### SIM-8 CONFIRMED (doc; effort trivial) — ranges and "never" sentences that the committed outputs do not give
- §7 Q-1 "on MISS text `J-front` is 1.2-1.6x `J-loop` (`\d`)": recomputed bf/b over rand/eng/dlog/nearmiss at `\d{16..64}`
  (unroll and heads round 2) = 1.01-1.44; 1.4-1.68 is `[0-9a-f]{32}`'s (bft/bt), the admitted site the sentence does not name.
- §7 Q-2 "The jump wins 10-250x on miss-dominated text at `\d{16..64}`": A/BF = 6.1 (`\d{16}` dlog) .. 882 (`\d{64}`
  nearmiss); A/B 6.9 .. 891.
- §3.1 heading "D-hors's 1.05-1.24x loss at every hit-dense cell": B0/A hitdense `\w{40}` 0.99 (13.80 vs 13.88), `\d{1000}`
  0.50 (unroll_g16_2) — not losses. The counted K 16/32/64 cells hold (1.24/1.15/1.06).
- §2.4 "The forward confirm ALONE never pays: 1.0-1.5x B, except failure-dense hit-dense": B4f/B (pass_g16_2) `\d{16}`
  exactk 0.92, `\w{40}` exactk 0.87, solid 0.90; B4ft/BT `[0-9a-f]{32}` exactk 0.92, `\w{40}` 0.93; upper end 1.57
  (`\d{20}` eng, grid).
- §3.3 "`J-front` 1.16-1.24x A": 1.15-1.24 (`\d{16}`, `\d{20}` solid 1.15). §2.5 "2 blocks per hit cost 4.7 ns" is B4b's
  (B4: 3.1 ns); the sentence's subject is F, B4's.

## PROBED-AND-HELD

Method: every number recomputed by parsers over the COMMITTED outputs only (`RD/sim/p.py` reads all 3,208 timed lines
of out/*_g16_{1,2}.txt; count_run.txt / cjcount_run.txt histograms and blocks), plus `RD/kit/bin/count` and
`cjcount_h4` re-sweeps. No clock was taken. Match counts agree across every arm in all 100 (round, cell, regime)
groups (0 disagreements; a check that fails on any arm's wrong count, not on a bug shared by every arm — the oracle's job).
- §2.5 constants: c_s 0.4553, c_b 0.7889 (c_b/c_s 1.73), F(B4) 6.59-8.93, F(B4b) 9.30-10.81, N 15-20 / 21-24 by the
  doc's formula, ceil(c_b/c_s) = 2, 16·8.9/0.79 = 181: all reproduce (SIM-2 is the formula, not the arithmetic).
- §2.5 backward-distance table: every cell matches count_run.txt; geometric means 1/(1 - 10/256) = 1.04, 1/(1 - 63/256)
  = 1.33 hold.
- §2.5 heads table: all 5 cells x 3 heads x 7 regimes reproduce from heads_g16_2.txt. Head 8 (run, not tabled) added
  as the never-picked candidate: vs B, round 2 worst 1.30 (head 4: 1.31), excluding `\w{40}` rand 1.07 = 1.07; round 1
  head 4 1.25 / 1.07 beats head 8 1.32 / 1.10. Head 4's minimax pick HOLDS vs B (it flips to head 2 vs J-front, SIM-1).
- §2.6 timed table: all 5 x 3 x 7 cells reproduce (comp_g16_2); head-0 4c 6.17/7.33/18.29; "13-27 % faster" (13-27.5 %).
- §2.4 owner answer: B4b/B solid 0.52/0.37/0.23 (K 20/32/64), B4/B 0.35/0.24/0.21: hold.
- §3.1 counts: loads within 1.4 %, verify bytes within 1.03 %, failed verifies within 1.2 %; bytes per failure
  7.92/13.16/23.69; B cuts failed verifies 7.5-31.6x and loads 3.6-11.7x (doc "8-32", "4-12": rounding).
- §3.2: `\w{40}` 2.30/0.62, BT 0.41, BFT/BUT 0.33, exactk/solid 3.26/3.38 vs 0.51/0.52, BT 0.41/0.38, BFT 0.24/0.24;
  the one-range dtab table (both blocks): hold. wf_memrows' Mac 1-range SCALAR cell is table-or-tie in round 1 (max
  1.05); its one 1.12 (BF `\d{64}` dlog) is round 2 only (round 1 0.99). Arm 4's table dlog loss (1.06-1.43) holds in
  both rounds.
- §3.4 ranges (BF/DFLT 0.022-0.56; BUT/DFLT 0.020-0.85; B/DFLT 0.001-1.04): hold.
- §8.3 both tables, the `\d{16}`/`\d{20}`/`\d{64}` side numbers and "B0 1.16-1.56x A" hold. "Every B spelling with the table
  beats today in every regime" at `[0-9a-f]{32}`: BT max 0.92, BFT 0.71, BUT 0.79: holds.
- §8.4 table (unroll family): holds.
- Q-1 minimax "1.24x A vs 2.3x": holds over `\d` (BF 1.24, B 2.28, BU 2.25). Re-drilled over the population rev 1
  actually admits (`[0-9a-f]{32}` vs today = D-hors): table BFT 0.71 < BUT 0.79 < BT 0.92; range BF 1.10 < B 1.37 < BU
  1.64. J-front stays the minimax row (note: the quoted 1.24 is from cells rev 1 never admits).
- JUMP_K_MIN 16 by counts (`count`, class h, K 4/8/12/16, hitdense/exactk/solid/rand): B's loads <= D-hors's and 0
  dependent loads at every K; no count-visible reason for a boundary at 16, nor against one. It is labelled
  `UNMEASURED DEFAULT`, as it should be (its reach consequence is SIM-4).
- Oracle arithmetic: 390,195 x 8 versions x 2 layouts = 6,243,120; x86 7 x 2 x 390,195 = 5,462,730: hold.
- Composition choice vs B: no measured cell where the rule's pick (4c at K <= 64, 4a at K 1000) reads a ratio > 1.15
  except `\w{40}` rand (all three compositions 1.16-1.22 in round 1), which the doc files (§2.5 item 4, Q-7).

## End

VERDICT: R0 ready (no SIM finding touches it); U1 ready (held); U2 ready with listed text fixes (SIM-4, SIM-5,
SIM-8); L0 ready with listed text fixes (its re-derivation recipe must solve §2.5's inequality and name arm 4's
baseline: SIM-1, SIM-2); U3 not ready (its admission JUMP_V_K_MIN, its head and its composition rule are read against
the wrong baseline or from a model its own cells refute: SIM-1, SIM-2, SIM-3; SIM-6); U4 ready with text fixes (SIM-8's
Q-2 range).
CRITIC COMPLETE
