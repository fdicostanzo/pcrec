# CRITIC MEAS: r217 memfn-classjump2 (findings; APPEND only)

## Findings

### MEAS-1 CONFIRMED (answer; effort S; blast: every L0 decision) — decide.py's FLOOR is NOT the rule its docstring and §4.2 state, and the stated rule flips three decisions
- Text: `decide.py` docstring l.7-8 and §4.2 ("FLOOR = max(0.15, the A/A arm's deviation, the largest round spread the
  decision reads)"). Code l.87: `FLOOR = max(0.15, aa)` — round spread is only PRINTED (`spread_note`, "ABOVE FLOOR").
  §8.6's prose ("decide.py flags each as ABOVE FLOOR") describes the code; §4.2 + the docstring ("rules written BEFORE
  the data", r216 F27) describe a different rule. L0 (queued at c5f7a1bdf) runs the code.
- Repro: `sed 's/^FLOOR = max(0.15, aa)$/FLOOR = max(0.15, aa, max(spr.values()))/' decide.py > meas/w/decide_docfloor.py`,
  run with the committed args (`--counts count_run.txt --w 16 out/rev2_g16_{1,2}.txt out/rev2h64_g16_{1,2}.txt`):
  FLOOR 0.176 -> 0.466 (d128 c4cvh4 dlog), and
  (a) Q-2: d32/d64 exactk 1.20/1.21 and d64 solid 1.18 LOSS -> **tie** (Q-2 would read no LOSS: "moot");
  (b) dense K_MIN (h32,h64): b4h4/c4ah4/c4ch4/c4avh4/c4cvh4 64 -> **none** (h64 has no WIN below 0.534); h2 rows stay 64;
  (c) COMPOSE: "4c wins 7, loses 1: REGIME TRADE" -> **"4c (no LOSS)"** (a default by rule).
  \d K_MIN: b4h2, c4ah2 none -> 64. (Per-DECISION reading of "the spread the decision reads": Q-2 reads 0.033, so (a)
  holds under that reading; K_MIN/COMPOSE read 0.466, so (b),(c) flip under either reading.)
- Fix shape: pick ONE rule, state it once (docstring = §4.2 = code), and say whether a contaminated value raises FLOOR
  or is excluded/flagged; a sabotage drill per FLOOR term. Must land before L0 is read (the job's script is FINAL).

### MEAS-2 CONFIRMED (answer/doc; effort S; blast: §2.5's dense-class reading, JUMP_V_K_MIN's "max" rule) — the dense-class DERIVED numbers and JUMP_V_K_MIN's max() are NOT computed by decide.py, and the quoted arithmetic is wrong
- §2.5: "F 4.2-6.4 gives d* 15-20 and K_derived **30-40**" and "JUMP_V_K_MIN = max(K_derived, the measured `exactk`
  boundary) per class, **both computed by `decide.py`**". decide.py l.177-183 computes F ONLY at d32/d64 rand/eng
  (the `\d` class); it never reads B4bT - BT, never derives a dense-class K, and never prints a max(); its only
  dense output is `K_MIN at [0-9a-f] (h32, h64)`. Under R-10 F17 ("DERIVED iff a SCRIPT recomputes it from stated
  cells and a stated rule") the dense K_derived and JUMP_V_K_MIN-as-max are hand numbers.
- The hand arithmetic does not reproduce: the F values do (mine, B4bT-BT per count.c hit: h32 rand 6.27, eng 4.20; w40
  rand 6.39, eng 0.51, dlog 0.82), but solving the stated inequality with the stated c_s 0.3996, c_b 0.781, W 16:
  F 4.20 -> d* **13** -> K **26** (13*0.3996 = 5.195 > 0.781 + 4.20 = 4.981; 12 fails), F 6.27/6.39 -> d* 20 -> K 40.
  So **26-40**, not 30-40 (no measured c_s gives d* 15 at F 4.2). Conclusion unchanged (the measured boundary
  governs), but the quoted range is not the rule's output. `python3 -I` one-liner in meas/w (transcript: "dense F 4.2 d* 13 K 26").
- Also hand-selected: which regimes feed F. At w40 the doc drops eng/dlog ("F_r is small") — the same rule on
  those cells gives K_derived 8/18. The stated rule (docstring: "rand and eng at d32, d64") has no dense clause at all.
- Fix shape: decide.py computes F/d*/K_derived per class from the stated cells (incl. h32/h64/w40 `t` arms) and prints
  JUMP_V_K_MIN = max(...) per class; the doc quotes that output.

### MEAS-3 CONFIRMED (answer; effort M; blast: the "K_derived AGREES with 64" claim, JUMP_V_K_MIN's derivation) — c_s, c_b and F are on THREE different references; on the walk's own reference the inequality DISAGREES with 64
- F = (B4b - B)/hit is against **J-loop** (cj.h `cs_B4b` is B with the back walk replaced by blocks); c_s is
  **J-front** at `solid` `\d{1000}`; c_b is B4 at `\d{1000}`. Two problems:
  (a) **mixed J-loop/J-front pair**: the consistent J-loop pair gives K_derived 48-56 (decide.py prints it, l.185-188,
  but the doc quotes only the mixed 54-64);
  (b) **c_s measured where the walk is not the shipped walk**: at K 1000 the J-front row unrolls 64 positions and
  continues as J-loop (§8.6), so 0.400 ns/B is mostly a LOOP's per-byte cost; the cut-over walk (d* 27-32 at K 54-64)
  lies inside the unrolled chain. Same formula (T·N/(matches·(K-1))) per cell, from the committed lines:
  bf c_s = 0.277 (d32), **0.255 (d64)**, 0.324 (d128), 0.393 (d256), 0.400 (d1000) — and these d64/d32 values
  INCLUDE per-match overhead, so they are upper bounds. With c_s 0.255: d* 45-56 -> **K_derived 90-112**; first measured
  K >= 90 is 128 != K_MIN 64 -> **DISAGREE**. With c_s 0.277: K 84-96 -> DISAGREE.
  (c) the measured Δ per hit is c_b·ceil(d̄/W) + F − c_s(J-loop)·d̄, not F (d̄ ≈ 1.05 in rand/eng): F_true ≈ Δ − 0.30;
  small (K 64 -> 62) but it is not the inequality's F.
- So "AGREE" holds only for the one c_s reference that prices the walk at the WRONG chain shape; the claim
  "the derived 54-64 agrees with the measured boundary 64" (header, §2.5) is not robust to its own reference choice.
  Decision impact today: none (JUMP_V_K_MIN = max(K_derived, measured) would become 128 under (b) — a LARGER constant,
  i.e. a different shipped value: the max() rule makes the reference choice byte-moving).
- Fix shape: state ONE reference for the inequality (the walk arm 4 replaces at the admitted K: J-front unrolled at
  K <= WF_SPAN_HEAD), measure c_s and F on it (e.g. B4b vs a J-front-back-walk arm, c_s at `solid` `\d{64}` minus a
  per-match term from two K), and let decide.py print the reference per constant.

### MEAS-4 CONFIRMED (design; effort S; blast: §2.5 AGREE, JUMP_V_K_MIN's evidential value) — the K grid {32, 64, 128, 256, 1000} cannot test the model: AGREE is true for ANY K_derived in (32, 64]
- decide.py l.193-200: AGREE iff K_MIN's cell == the first measured K >= K_derived. With K_MIN 64 and the grid's
  previous point 32, every K_derived in 33..64 "agrees": the test has no power to confirm 54-64 over 34 or 40.
  What the grid CAN prove: the measured boundary at `\d` lies in (32, 64] (d32 loses exactk 1.31-1.61, d64 has no
  LOSS) and nothing about K in (64, 1000) beyond the four points (monotonicity between points assumed, not read); at
  the dense class ONE pair (h32 LOSS, h64 pass) bounds it to (32, 64], and `\w` has no cell >= 64 at all.
  JUMP_V_K_MIN = 64 is therefore "the first grid point above the losing 32", and the max() with K_derived (MEAS-3)
  can only ever return a grid point or K_derived itself.
- Drills (synthetic outcome files, meas/w/drill/): d6 (d32 exactk fixed to 0.8x J-front): K_MIN 32, K_derived 64 ->
  DISAGREE and max() = 64 overrides a measured pass; d5 (d64 exactk x1.3 on arm-4 rows): K_MIN 128, DISAGREE; d10
  (d128 exactk x3): K_MIN 256. The rule reacts as stated in each; its AGREE verdict is just uninformative on this grid.
- Fix shape: either add the cells that can falsify the model (K 40, 48, 56 at `\d`; 40/48 at `[0-9a-f]`), or drop the
  "AGREE" claim and say "boundary in (32, 64]; the model is consistent and untested".

### MEAS-5 CONFIRMED (design/doc; effort S; blast: Q-9, §2.6 item 3, S<TBD-13>) — the composition default "4c" is not the output of the stated rule; §4.2 says a REGIME TRADE has no default
- §4.2: "the composition 4a vs 4c per (cell, regime): a default only if one reads no LOSS everywhere, else REGIME
  TRADE". decide.py: "4c wins 7 cells, loses 1: REGIME TRADE" (no default printed). §2.6 item 3 nevertheless names
  "**The default, MEASURED (Mac)**: 4c", by a DIFFERENT criterion (no LOSS vs J-front — which 4a ALSO meets at every
  K >= 64) plus a count of wins no rule states. Q-9 says S<TBD-13> "pins the table to decide.py's output", but that
  output has no default row. Under R-10 F17 the default is hand-picked.
- Code vs docstring: the docstring reads COMPOSE "at every K >= K_MIN"; code l.220 iterates ALL cells (d32, h32, w40
  are below K_MIN). Restricted to K >= 64 the verdict is still REGIME TRADE (wins d64/d128/d256/h64 exactk, d128 dlog;
  loss d1000 hitdense), so the mismatch moves no verdict today.
- Fragility drill: d3 (one A/A cell x1.30 -> FLOOR 0.297): COMPOSE -> "4c wins 2, loses 0: 4c (no LOSS)"; MEAS-1's
  documented FLOOR -> "4c (no LOSS)". The trade/default verdict flips between FLOOR 0.176 and ~0.28.
- Tie bias: d1 (every arm-4 row set equal to J-front, 4a == 4c): the script prints "4c (no LOSS)" — with zero
  evidence the rule names 4c (l.228-229: `'4c (no LOSS)' if not l4c`). Head likewise: `2 if w2 < w4 else 4` names
  head 4 on an exact tie, and picks head 2 at c4a d128 on a 0.00x difference (decide_g16.txt "measured c4a d128 ...
  -> head 2"), while §2.5 says "head 4 is the minimax ... for 4a and 4c" — an aggregate the script does not compute.
- Fix shape: state the default rule (e.g. "fewest LOSS cells vs the other, then the fewest vs J-front; a tie = no
  default") in §4.2 + the docstring, make the code print it, and quote it.

### MEAS-6 CONFIRMED (doc/answer; effort S; blast: Q-2 and POS-HEAD readings at K >= 64) — "today" at `\d{64..1000}` is NOT `a`, and NOT D-hors
- `build/pcrec -p rx --pattern '\d{64}'` (review tree): `RX_DFA_SCAN "unanchored"` (the DFA run counter); at width
  4095 it is `cover` with 0 `sh[` (no D-hors at `\d`). render_extra.sh renders `a_*` at width 4095 with
  `--memfn=no-window-skip`. Committed lines: dflt/a at d64 exactk 2.32, solid 2.36, hitdense 0.19; d128 1.88/1.87.
- Consequences: (a) decide.py Q-2 and §7 Q-2 read `J-front` "vs today (A)" at K 64..1000, where A is a width-4095
  cover nobody ships; against today (DFLT) d64 exactk is 0.52 (a WIN). §7's "LOSES ... at K 32 / 64" is a loss to a
  hypothetical reference at K 64. (b) poshead.py's docstring ("dflt: ... D-hors at \\d{64}") and §2.6a's row
  "`\d{64}` bp / today (D-hors)" mislabel the reference: it is the DFA run counter.
  (c) §2.6a "against today it loses `exactk` (**all four** `\d` cells, range)": poshead_g16.txt shows bp/dflt d64 exactk
  0.52+ (a WIN); it loses at three (d16, d20, d32); against A it loses all four.
- Fix shape: name the reference row per ratio ("A = the width-4095 cover, a proxy for U4's cover at K > 32", "today
  = the width-32 default"), and restate Q-2 at K >= 64 against the reference U4 would actually replace.

### MEAS-7 CONFIRMED (doc; effort XS) — quoted verdicts that the script does not print
- §7 Q-2: "exactk 1.20 / 1.21 and solid 1.16 / 1.18 at K 32 / 64 (**LOSS at FLOOR**)": decide_g16.txt `d32 solid 1.16
  tie` (1.158 < 1.176). And "WINS-to-ties at K 256 and 1000 (0.87-0.92)": the script prints `tie` at all four (none
  < 0.824). Header/§2.6a "exactk 1.19-1.24x A, as J-front" fine.
- §2.5 "at `[0-9a-f]{32}` every arm-4 row LOSES `exactk` (1.41-1.75)": c4ch2t reads 1.40 (still a LOSS; range 1.40-1.75).

### MEAS-8 CONFIRMED (answer, robustness; effort XS; blast: L0's decide step) — decide.py crashes (StopIteration, rc 1) exactly when the SIMD back step never pays
- l.187 and l.193: `next(d for d in range(1, 100000) if c_s*d > c_b*ceil(d/W) + F)` has no default. When c_b >= W·c_s
  (the block costs more than W scalar bytes: "arm 4 never pays", a legitimate L0 outcome) no d exists.
- Repro: drill d7 (`b4` `solid` `\d{1000}` x25 -> c_b 19.5): `Traceback ... StopIteration`, rc 1 — the job reads it as
  a failure and prints NO decisions (Q-1, Q-2, K_MIN, HEAD, COMPOSE all lost with it). Unlikely on Zen 4 (Mac ratio
  c_b/c_s = 1.95 vs W 16), but it is the one outcome the inequality exists to detect. W = 32 (drill d8) runs clean.
- Fix: `next(..., None)` and print "d*: none (SIMD never pays at this c_b/c_s)".

### MEAS-9 CONFIRMED (answer; effort S; blast: Q-1, every arm-4 ratio at h32/w40) — Q-1's minimax has no tie band, and its population includes a non-admitted cell
- decide.py l.112-113 picks the least worst-ratio with NO FLOOR: the table column's pick bft 0.73 vs but 0.85 vs
  bt 0.92 differs by 0.12 < this batch's FLOOR 0.176 — a TIE by the doc's own noise rule, yet it fixes the REFERENCE
  (`bft`) of every arm-4 ratio at the dense class. Drill d1 (all rows equal): the tie goes to the first-listed row
  (`b`, J-loop), silently.
- The "admitted cells h32, w40": `\w{40}` is NOT a D-hors site at width 32 (§3.4: it renders `unanchored`; today
  there is the DFA run counter). The range column's 1.16 for bf is w40's exactk; at h32 alone bf's worst is solid
  1.12, and J-loop's 6.43 is w40 solid. The pick survives restriction to h32 (bf 1.12 vs b 1.41 vs bu 1.64), but the
  stated population mixes two different "today"s.
- Fix shape: Q-1 = minimax with a FLOOR band (a tie -> the stated default, J-front), population = admitted cells only.

### MEAS-10 CONFIRMED (design; effort S; blast: cards §4.3 CJV, Q-8, Q-9, JUMP_HEAD) — card CJV cannot decide what the design says it decides
- CJV's arms are `V`, `J@on`, `J@on.b` — ONE arm-4 composition. Yet §2.6 item 3 says the 4c residual cell "is CJV's;
  if it reads a LOSS, the default becomes the trade's table", Q-8 says "CJV reads both [`F-v`, `F-lane`] at every K >=
  JUMP_V_K_MIN", and §2.5 says the dense head 8 is recorded by CJV. With no 4a arm and no F-v arm, CJV can show 4c
  LOSING to J@on but not that 4a would not; it cannot read F-v vs F-lane at all.
- CJV's regimes are "as CJ" = cards.py REGIMES (`git show c5f7a1bdf:memfn/tests/span_forms/cards.py` l.472: hit-dense,
  near-miss, not-warm, miss-heavy, short-subject, random) + near-miss-in + exactk + solid. There is NO English (`eng`)
  and NO `dlog` regime: the 4c residual is "`\w{1000}` on **English** text" (16.4 vs 0.5 blocks/KiB), the only F-v LOSS
  is `\d{128}` **dlog**, head 2's loss (5.13) is `\d{1000}` **dlog**, and JUMP_HEAD's derivation reads **dlog**. None
  of the regimes that decided these is in the card that is said to re-decide them on Zen 4.
- CJV's bound cells all have K >= 64 (dense class only), so CJV can detect a JUMP_V_K_MIN too LOW (a LOSS at 64) but
  never too high; and `\d`'s K_MIN 64 is carded nowhere (U4's).
- Fix shape: CJV gains 4a and F-v arms (or a sub-card), and eng + dlog regimes (cjdrv.c's subjects) at its bound
  cells; or the doc moves those decisions to L0's decide.py and says CJV only gates "V vs J@on".

### MEAS-11 CONFIRMED (design; effort S; blast: dense-class arm-4 constants) — at the dense class JUMP_V_K_MIN (64) and JUMP_HEAD (8) were never measured together
- decide.py's dense K_MIN (h32, h64) is read from head-4 (and head-2) rows; the HEAD rule derives **8** at `[0-9a-f]`
  and `\w` (dlog P(d<=4) 0.974 / 0.690). The shipped pair (K_MIN 64, head 8) is a configuration no timed arm ran;
  head 8 lengthens the scalar head on every hit, which is exactly the `exactk` per-match cost that set the boundary.
  §2.5 admits "the derived 8 is unmeasured" but still states 64 for `[0-9a-f]` as if it applied. The HEAD rule also
  reads counts at h32/w40 only (no h64 count line), i.e. below the K where the head would ship.
- Fix shape: either time h64 at head 8 in L0 (b4h8t/c4ch8t), or state "dense K_MIN at head 8: UNMEASURED".

### MEAS-12 CONFIRMED (doc/process; effort XS) — round 1 of the rev2 batch ran under a time.sh that was edited mid-run
- out/rev2_g16_1.txt l.814-820: `time.sh: line 69: d: command not found` ... `line 75: CELLS: command not found`,
  then the trailing uptime and "0 missing". Bash read the script while it was being rewritten (the h64 line inserted at
  l.73 shifts the heredoc), so round 1 executed a script that is not the committed one. Its 812 data lines are
  complete (my count: 112 per d-cell, 126 h32/w40) and decide.py's manifest passes, so no number moves; but §8.6's
  "both rounds' manifests complete (time.sh rc 0, 0 MISSING / FAILED)" should note it, and the L0 job should
  copy time.sh before running (a FINAL job must not read a live file).

### MEAS-13 CONFIRMED (doc; effort XS; blast: the owner's "why not use the table" answer, R-11) — the TABLE spelling's "Q-2 NOT MOOT" and "does NOT win every regime" rest on ONE cell, 0.027 above FLOOR
- poshead_g16.txt: the table row's only LOSS anywhere is `\d{20}` exactk bpt/A 1.177 (FLOOR 0.150); d16/d32/d64 read
  1.10/1.11/1.10 (ties). Drill p1 (that one cell set to A's value): `Q-2: MOOT` and `POSHEAD: WINS in table` — both
  R-11 verdicts flip on it. The round values are stable (bpt 0.29867/0.29842, A 0.25350/0.25368), so it is a real
  Mac reading, not noise; but it is non-monotone in K (only K 20) and sits at 1.177 — inside decide.py's batch FLOOR
  (0.176) by 0.001, i.e. the two scripts' FLOORs disagree about it. §2.6a's "`\d{20}` exactk still reads a LOSS (1.18)"
  is accurate; the header's unqualified "it does NOT remove the `\d` pass-regime LOSS" should say "(range: 6 LOSS
  cells; table: one, `\d{20}` exactk 1.18)", which is what the owner's table question needs.

## PROBED-AND-HELD

- **Re-runs**: decide.py on out/rev2_g16_{1,2} + rev2h64_g16_{1,2} with `--counts count_run.txt --w 16`, and poshead.py
  on out/poshead_g16_{1,2}: byte-identical to out/decide_g16.txt / out/poshead_g16.txt (cmp), rc 0 both.
- **Own implementation from the TEXT first** (meas/w/mine.py, before reading decide.py): A/A 0.176 (d256 dlog, mean of
  rounds; round 1 alone 0.264), FLOOR 0.176 (A/A-only reading), c_s bf 0.3996 / b 0.4543 / bu 0.4062, c_b 0.787 (mine,
  x16 of ns/B) vs 0.781 (script, /ceil(999/16)), F `\d{32}` 10.92/10.66, `\d{64}` 9.97/9.04, d* 27-32 -> K_derived 54-64,
  HEAD 4 at `\d` (K 16/32/64/1000), 8 at h32 (P(d<=4) 0.974) and w40 (P(d<=8) 0.991), K_MIN 64 for every head-4 row
  at FLOOR 0.176 AND 0.15, none for b4/b4b/h2 rows: all agree with the script except the items in MEAS-1/2/3.
- **Every number §2.5, §2.6 (both tables, the 4c/4a line, item 5), §2.6a (table + readings), §7 Q-1/Q-2/Q-8 and §8.6
  quote from decide_g16.txt / poshead_g16.txt** was checked against the re-run output: all match to the printed
  2 decimals except MEAS-7's three verdict words and MEAS-2's dense K range. F-v's `\d{128}` dlog 1.60 = rounds 1.29 /
  1.91, a LOSS in each round at FLOOR 0.176 (and at the docstring FLOOR 0.466 on the mean: 1.60 > 1.466); held,
  though round 2 is the contaminated period §8.6 names (spread 0.466, the batch maximum).
- **Drills on constructed outcome files** (meas/w/drill.py: 14 synthetic batches, time.sh's line format):
  identity (doc's own outcome) = committed output; clean (all rows = J-front) -> K_MIN none everywhere, no crash;
  one outlier round (c4ah4 d64 exactk r2 x1.5) -> c4ah4 K_MIN 64 -> 128, DISAGREE (a single round moves the constant:
  the rule has no both-rounds clause; MEAS-1's spread term was meant to cover this); A/A above spread -> FLOOR 0.297,
  verdicts move as MEAS-5 says; regime split d5/d6/d10 -> K_MIN 128 / 32 / 256 and DISAGREE printed; a deleted round
  line (d9) and a FAILED line (d9b) -> `NO DECISION` rc 1; a mis-matched match count (d12, my own drill error) ->
  `MATCH COUNTS DISAGREE` rc 1 (the match-count check holds for every arm, including unknown ones); W 32 (d8) clean;
  no-d* (d7) crashes (MEAS-8). poshead: identity = committed; FLOOR from an A/A of 0.153 (p2) -> no verdict moves;
  a missing round line (p3) -> rc 1; p1 -> MEAS-13.
- **References per arm** (the axes each moves against its reference): `J-front` (bf) vs `J-loop` (b): verify-chain
  shape only (unrolled from the front, capped at 64 positions); bft/bt: + membership spelling (table); B4b vs B:
  back walk by blocks, no head; B4h2/B4h4 vs B4: + scalar head; C4AH* / C4CH* vs B4h*: composition (4a back-first,
  4c full-width ascending), F-lane; C4AVH4/C4CVH4 vs C4AH4/C4CH4: forward resume only (F-v); bp/bpt vs bf/bft:
  POS-HEAD's start-position test only; a vs dflt: width (4095 vs 32) AND form (cover vs unanchored) at K >= 64
  (MEAS-6), identical binaries' behaviour at d32 (dflt/a 1.00-1.05). Every ratio in §2.5/§2.6/§2.6a/§8.6 names its
  reference row, except: Q-2 at K >= 64 ("today (A)" is not today, MEAS-6), §2.6a's d64 "today (D-hors)" (MEAS-6), and
  the inequality's three constants (MEAS-3).
- **CJ card cells**: `[0-9a-f]{32}`, `\w{32}`, `[A-Za-z0-9_-]{32}`, `[aeiou]{32}`, `[^\n]{32}`, `[0-9a-f]{16}`,
  `[0-9a-f]{15}` at width 32 and `[0-9a-f]{64}`, `{256}`, `{1000}`, `\w{1000}` at width 4095: each `-p ro` render
  has `grep -c 'sh\['` = 2 (a D-hors site), as §4.3 states (11 compiles). `\d{64}` default renders `unanchored`,
  width 4095 `cover` with 0 `sh[` (2+2 compiles).
- Witness lengths: no splice/oracle runs (MEAS budget 0); every claim here is about rules and committed numbers, K
  16..1000 as committed.

CRITIC COMPLETE meas 2026-12-11
