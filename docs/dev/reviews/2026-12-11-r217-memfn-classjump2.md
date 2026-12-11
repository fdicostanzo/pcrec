# Review r217 memfn-classjump2 (design, RE-CHECK): class_jump.md rev 2, R-52 [KIT-CLASSJUMP] — DRAFT, dispositions PROPOSED

Coordinator draft for the kit manager's ruling. File as `docs/dev/reviews/2026-12-11-r217-memfn-classjump2.md` with the
sibling dir `2026-12-11-r217-memfn-classjump2/` (critic texts, COMMON, prompts: `review/` beside this draft).

## Subject and freeze

- **Subject**: `docs/design/memfn/class_jump.md` rev 2 (PROPOSED) + `docs/design/memfn/class_jump/`, at
  `c5f7a1bdf46626de454b6446eb37437773996318` (lane/classjump2 = origin lane/memfn-classjump; the doc's own last commit
  is a138340fb, the tip only adds the lane report). Previous round r216 (rev 1 at 72ac356ea), RULING binding.
- **Review tree** = the subject commit (the build lands on the kit branch), `make CC=gcc-16` (rc 0). Main at the freeze
  `e11c5f4ef`; unchanged at hand-back (02:27). Subject branch unchanged at hand-back.
- **Rulings frozen**: r216 RULING; R-1..R-8 (r216 RULINGS.md); R-9..R-12 verbatim from the launch brief; main's later
  message (L0 QUEUED at c5f7a1bdf; Q-4 re-asked and answered YES: the three K 64/1000 cells, J vs H at SIMD-off and
  V vs J@on in CJV, are read by [COVER-WIDTH-KIT] under D202, not cover_cap.md §11.4); decisions.md at c5f7a1bdf.
- **FREEZE NOTES** (not findings): (1) R-9..R-12 and main's later message have no committed record (the lane's rulings
  file is gitignored; R-52's requests.md text and its amendments 1-4 are main-local). (2) D147 add. 8.1 / 8.2 and D204
  add. 1 are NOT in the subject tree's decisions.md; BYID read them at cc07c9479 (the round's COMMON wrongly said they
  were in the frozen copy: a brief defect, see process). (3) The launch brief calls the splice lens "now standing in the
  skill"; no such row is in pcrec-critic/SKILL.md on main or the kit branch at the freeze. The round ran it as the
  launch brief and r216's RULING describe.
- **FREEZE DRIFT**: none (decisions.md / plan.md on main last moved 2026-11-24, before the freeze; re-checked at each
  critic return and at hand-back).

## Coordinator evidence re-run (before briefing; blind to critics)

All GREEN, each identical to its committed record (last lines read, not exit codes):
`oracle.sh` (NEON, heads default/0/1/4/7, 7,803,900 runs each, 0 mismatches; 28 MUTANT lines, 23 killed, 5 SURVIVED);
`oracle_x86.sh` (Rosetta, heads 0/2/4, 0 mismatches; 5 mutants, 5 killed); `premise.sh` (rev 1's text loses at both
r216 hole sites, control 0); `decide.py` and `poshead.py` over the committed Mac batches: byte-identical outputs;
`jsplice.sh` full battery: SUMMARY identical in every part (A 336 + 12 cases, B 208 + 224, C 77, D 10 with M8 not
biting, P 34 + 3; 0 required-zero mismatches). Three items surfaced in setup and were then found by critics too:
HELD-1 the mutant count (= F27), HELD-2 decide.py's FLOOR term (= F1), HELD-3 d128's zero oracle cases (= F4).

## Lenses as run

| lens | model | question | why chosen | findings |
|---|---|---|---|---|
| SPLICE-J (soundness, splice) | opus | Spliced into the real artifact, does rev 2's scalar text and POS-HEAD keep every answer at every site the admission reaches; is the lane's splicer faithful; an independent population | required (a); the r216 process lesson | 3 |
| SPLICE-4 (soundness, splice + plants + complexity) | opus | The same for arm 4 (4a/4c x F-v/F-lane, heads, W 16/32); every plant of the round; the bytes-read bounds | required (a); plants to one lens; owner's O(n^2) item | 8 |
| MEAS (measurement + simulate) | opus | Is every MEASURED/DERIVED constant recomputed by its script from stated cells by a stated rule (R-10 F17), and do the cells agree; drills on constructed outcomes; the reference of every ratio | required (b) | 13 |
| L0JOB (harness fidelity) | opus | Does the queued L0 job time what the design gates and fail loudly on anything wrong | required: L0 queued, defects URGENT | 8 |
| BYID (fix-induced + ruling check + standing questions) | opus | Every r216 id answered as ruled, in §R2 and in place; fix-induced defects; rulings hand-mapped; owner quotes | required (c) | 11 + by-id table |

All five returned in the launch turn (7-22 min), files complete with CRITIC COMPLETE. Verification was INLINE by the
coordinator (every load-bearing CONFIRMED claim is a quote or a one-call repro; commands in `.coord/verify/` and below);
no verifier agent.

## By-id completeness (r216 ids; BYID's table, coordinator-checked)

ANSWERED (26 + R-11, R-12): F1, F2, F3, F4, F6, F8, F9, F10, F14, F15 (PLAN), F18, F22, F23, F24, F25, F26, F28, F29, F31,
F33, F36, F39, F41, F42, F43, F44; R-11, R-12.
PARTIAL (18): F27 (coordinator override of BYID's ANSWERED: the committed rule is not the code's, F1), F5 (F28 below), F7 (F9), F11 (F29), F12 (F30, F28), F13 (F31), F16 (F30), F17 (F9, F30), F19 (F33),
F20 (F32), F21 (F29), F30 (F33), F32 (F31), F34 (F34), F35 (F35), F37 (F27), F38 (F33), F40 (F36).
NOT: none.
r216 verifier numbers vs rev 2: all republished numbers agree (V1, V2, V3, V7, V9, V11, V12, V16); the one disagreement
is rev 2's own mutant total (F27). Owner quotes R-1, R-4, R-5, R-6, R-8, R-11 (question, "Add it", the kit's answer):
word for word (R-5 drops its opening "Thinking about that," without an ellipsis: harmless).

## Findings (consolidated; every lens that found a root is named; dispositions PROPOSED)

### A. The queued L0 job and its decide step (URGENT: L0 runs 01:00 2026-12-12; sent to the launcher at 02:27)

The raw timing lines L0 writes stay valid under every item below except F4 (an unchecked K 128 arm) and F6
(attribution); decide.py and poshead.py can be re-run on them after a fix. Any change to `linux_job.sh`, `time.sh` or
`decide.py` before the run needs a re-rehearsal (R-12: FINAL and rehearsed).

- **F1 [L0JOB-5, MEAS-1; coordinator HELD-2] decide.py's FLOOR is not the registered rule.** decide.py's header (l.7-8)
  and §4.2 say FLOOR = max(0.15, A/A, the largest round spread the decision reads); the code (l.87) is `max(0.15, aa)`.
  On the Mac batch the stated rule gives 0.466, not 0.176 (10 rows print "ABOVE FLOOR"), and three decisions flip:
  Q-2 at `\d{32}`/`\d{64}` becomes tie (Q-2 "moot"), the dense K_MIN of the head-4 rows becomes none, and COMPOSE becomes
  "4c (no LOSS)". Coordinator re-ran it. Severity: answer (decisions). **FIX-NOW** before L0 is READ: one rule, stated
  once (docstring = §4.2 = code), saying what a spread above FLOOR does; a drill per FLOOR term. Which rule is a ruling
  for the manager (or main): the code's 2-term rule is what §8.6's prose already reads.
- **F2 [L0JOB-6, MEAS-8] StopIteration on a valid outcome.** decide.py l.187/193 call `next(...)` with no default. When
  c_b >= W * c_s (the SIMD back step never pays, which is the outcome the inequality exists to detect) the script
  crashes. The job then reads DONE rc=1 and HEAD/COMPOSE/F-V are never printed. Drilled. **FIX-NOW pre-run**
  (`next(..., None)`, print "none"; guard `mt == 0`).
- **F3 [L0JOB-1] a failing count/cjcount run kills the job with NO DONE line.** linux_job.sh l.99/101 put `|| exit 1`
  inside a `{ }` brace group, which exits the job itself, so `|| fail` is dead code. Repro in l0job/brace_test.sh.
  **FIX-NOW pre-run** (subshell, 2 sites).
- **F4 [L0JOB-2; coordinator HELD-3] the d128 arms are answer-checked against ZERO cases.** `oracle_gen.py` draws no K
  128 case, so every `k_*_d128` binary reads `cases 0` and passes. That is 32 arms in the rehearsal, including the AVX2
  b4*/c4* rows at W 32. The only backstop is decide.py's cross-arm match-count check. §8.6's "K 128 / 256 have no oracle
  cases" is also wrong for 256 (424 cases). **FIX-NOW** (the job fails on `cases 0`, plus a job-local K 128 case file;
  or §4.2 states that d128 is match-count-checked only; fix the §8.6 sentence).
- **F5 [L0JOB-3] bare `timeout` on the Linux dev box is uutils.** docs/testing.md "The boxes": use
  `/usr/bin/gnutimeout`. The job calls it about 3,000 times (job l.107, time.sh l.60): about 5 min of wall, and an
  unpinned polling timer runs beside the pinned run (noise, not wrong answers). Coordinator-verified. **FIX-NOW pre-run**
  (resolve it once in the job and export it to time.sh; the house rule).
- **F6 [L0JOB-7, L0JOB-8] provenance.** §4.4's `worktree add ... lane/classjump2` names a ref origin does not carry
  (origin has lane/memfn-classjump). The default TREE is `worktrees/classjump` (rev 1's name). The job never checks or
  records the tree's HEAD or the build. The header names `tables_lin.txt`, which the job never writes, and
  "lane/classjump". **FIX-NOW**: print and check `git rev-parse HEAD` against c5f7a1bdf, fix §4.4 and the header. The
  launcher should confirm the queued job's CLASSJUMP_TREE. (src/memfn/src are unchanged rev 1 to rev 2, so a stale
  build renders the same artifacts, but a rev-1 tree runs rev 1's job, time.sh and decide.py.)
- **F7 [L0JOB-4] decide.py exits 0 with the derived constants absent when the counts do not parse.** **FIX-NOW** (a
  counts manifest of 8 keys, exit 1).
- **F8 [MEAS-12] round 1 of the Mac rev2 batch ran under a `time.sh` edited mid-run.** out/rev2_g16_1.txt l.814-820
  show "command not found" lines. The data lines are complete and the manifest passes, so no number moves. **DOC** (note
  it in §8.6); and **FIX-NOW** (cheap) for L0: the job copies its scripts into `$S` before running.

### B. Measurement: the re-derived constants and decisions (required scope (b))

- **F9 [MEAS-2, BYID-10] the admitted-class derivation is prose, not script.** §2.5 says JUMP_V_K_MIN = max(K_derived,
  measured `exactk` boundary) "per class, both computed by decide.py". decide.py derives F, d* and K_derived at
  `\d{32}`/`\d{64}` only. It has no B4bT - BT block, no dense-class K_derived and no max(). By R-10's F17 test the
  dense-class derived value is not derived, and L0 will not recompute it. The quoted "30-40" is also not the rule's
  output: F 4.2 gives d* 13 and K 26 (coordinator re-computed: 26-40). Which regimes feed F at w40 is hand-selected.
  **FIX-NOW** (decide.py computes F/d*/K_derived per class from the stated `t` cells and prints the max per class; the
  doc quotes that output).
- **F10 [MEAS-3] c_s, c_b and F rest on three references.** F = B4b - B is against J-loop. c_s is J-front at `solid`
  `\d{1000}`, where J-front is 64 unrolled lines and then a loop, so its per-byte cost is mostly the LOOP's. c_b is B4.
  The consistent J-loop pair gives K_derived 48-56, which decide.py prints but the doc does not quote. c_s measured where
  the cut-over walk actually lies is 0.255 at `\d{64}` and 0.277 at `\d{32}` (coordinator re-computed). That gives
  K_derived 90-112, which DISAGREES with 64, and the max() rule would then ship 128. So "54-64 agrees with 64" depends on
  the reference choice, and under max() that choice moves bytes. **FIX-NOW** (one stated reference for the inequality,
  measured on the walk arm 4 replaces at the admitted K; decide.py prints the reference per constant).
- **F11 [MEAS-4] the K grid cannot test the model.** On the grid {32, 64, 128, 256, 1000}, AGREE is true for ANY
  K_derived in (32, 64]. JUMP_V_K_MIN = 64 is "the first grid point above the losing 32". **FIX-NOW** (text: "boundary in
  (32, 64]; the model is consistent and untested"). Adding cells (K 40/48/56 at `\d`, 40/48 at `[0-9a-f]`) to L0 is the
  manager's call (a job change).
- **F12 [MEAS-5] the composition default "4c" is not the output of the stated rule.** §4.2: "a default only if one
  reads no LOSS everywhere, else REGIME TRADE". decide.py prints REGIME TRADE; §2.6 names 4c by a different criterion.
  The code also favours 4c on an exact tie (`'4c (no LOSS)' if not l4c`), picks head 4 on a tie and head 2 on a 0.00x
  difference, and iterates every cell where the docstring says K >= K_MIN. The trade/default verdict flips between FLOOR
  0.176 and about 0.28. **FIX-NOW** (state the default rule and its tie rule in §4.2 + the docstring; the code prints it).
- **F13 [MEAS-9] Q-1's minimax has no tie band, and its population mixes a non-admitted cell.** bft 0.73 vs but 0.85 vs
  bt 0.92 differ by less than FLOOR, yet the pick fixes the reference of every dense arm-4 ratio; an all-equal tie goes
  to `b` (J-loop) silently; `\w{40}` is not a D-hors site at width 32. **FIX-NOW** (a FLOOR band, with a tie going to
  the stated default; admitted cells only).
- **F14 [MEAS-6] "today" at `\d{64..1000}` is the DFA run counter, not A and not D-hors.** Coordinator:
  `build/pcrec -p rx --pattern '\d{64}'` gives `RX_DFA_SCAN "unanchored"`. So Q-2 at K >= 64 reads against a width-4095
  cover nobody ships (against DFLT, `\d{64}` exactk is 0.52, a WIN). poshead.py's docstring and §2.6a's "`\d{64}` ...
  today (D-hors)" mislabel the reference, and §2.6a's "loses `exactk` at all four `\d` cells" is three against today.
  **FIX-NOW** (name the reference row per ratio; restate Q-2 at K >= 64 against what U4 would replace).
- **F15 [MEAS-7] quoted verdicts the script does not print.** §7 Q-2 "solid 1.16 LOSS at FLOOR" (the script prints tie),
  "WINS-to-ties at K 256/1000" (tie at all four), and §2.5 "1.41-1.75" (the low end is 1.40). **FIX-NOW** (doc).
- **F16 [MEAS-10] card CJV cannot decide what the design hands it.** CJV has one composition and no F-v arm, yet it is
  said to re-decide the 4c residual and F-v vs F-lane (Q-8) and to record the dense head 8. Its regimes have no `eng`
  and no `dlog`, which are the regimes that decided the 4c residual, the F-v loss, the head-2 loss and JUMP_HEAD. Its
  bound cells are all K >= 64 (dense), so it can see a K_MIN that is too low but never one that is too high.
  **FIX-NOW** (CJV gains 4a / F-v arms and the eng + dlog regimes, or the doc leaves those decisions to L0's decide.py
  and says CJV gates "V vs J@on" only).
- **F17 [MEAS-11] the dense pair (K_MIN 64, head 8) was never measured together.** The dense K_MIN is read from head-4
  rows, while the HEAD rule derives 8 at `[0-9a-f]`/`\w`. **FIX-NOW** (label "dense K_MIN at head 8: UNMEASURED", or
  time b4h8t/c4ch8t at h64 in L0: a job change, the manager's call).
- **F18 [MEAS-13] the table spelling's R-11 verdict rests on one cell.** "Q-2 NOT MOOT" and "does NOT win every
  regime" for the table spelling depend only on `\d{20}` exactk bpt/A 1.177. That is 0.027 above poshead.py's FLOOR 0.15
  and 0.001 inside decide.py's 0.176: the two scripts' FLOORs disagree. The round values are stable, so it is a real Mac
  reading. **FIX-NOW** (the header and §2.6a say "range: 6 LOSS cells; table: one, `\d{20}` exactk 1.18", which is the
  answer the owner's table question needs; one FLOOR rule across both scripts, with F1).

### C. Soundness on the real artifact (required scope (a)): NO answer-level finding

SPLICE-J (683 cases, its own population and a splicer extension) and SPLICE-4 (525 cases + 72 read-count builds) found
**0 mismatches** in the doc's text. That covers emitter-producible sites at K 16..300 (hex, `\w`, (?i), -i, -e utf8,
alternations, groups, equal-set re-spellings, minimal subjects n = K, K+1); every arm-4 row at heads 0/2/4/8/>=K and W
16/32 at K 16..66; re-based wlo < 0 and failing-REST shapes at W 16 AND 32; POS-HEAD at non-zero starts; and python3 `re`
as an independent oracle on four sites. The admission's WLO = 0 hard-coding matches every D-hors site the critics
rendered (about 100): no emitter site has a REST or a negative offset today, as §5.6 says. Every spelling is linear in N
(ratio per doubling 0.99-1.004). The findings are coverage, text and check gaps:

- **F19 [SPLICEJ-1, SPLICE4-5] the battery never spliced a site with K > 66.** All 34 B_wide "declines" are `{100}`
  sites read `decline unparsed-helper` (the vs helper becomes a counted loop from K 67) for J-loop AND every arm-4 row.
  The unrolled rows never run above 64. So §5.6's "34 decline: K > 64 for the unrolled rows" is wrong, and "432 admitted
  control sites" is 398 (34 cases compare the artifact with itself). Coordinator: 34 / 34 confirmed. The text's claims
  at K > 66 ("no upper bound on K", arm 4's K 1000 behaviour) have no splice evidence in the record. SPLICE-J's
  counted-loop extension then held them at K 65-300 (0 mismatches). **FIX-NOW** (correct §5.6 and §R2; teach jsplice.py
  the counted-loop term; add head 8 and K 100/256/300 to part B).
- **F20 [SPLICEJ-2, SPLICE4-6] the head rule is prose only, so three texts disagree past K 65.** §2.3 says "at most
  H = WF_SPAN_HEAD inline, then J-loop over the rest". The splice block unrolls every offset, jsplice.py follows the
  block, and the TIMED splice.py (bf/bu/bp at K 128..1000) applies H = 64 with its own walk bounds. jsplice.py also
  hard-codes the unroll RANGES instead of reading them from the doc: a planted range edit gives a byte-identical
  artifact. Both readings held under SPLICE-J's extension, so this is text fidelity, not an answer loss. **FIX-NOW**
  (state the composite as block text, i.e. the walk's lo/q after H; jsplice.py parses the ranges or the doc says they
  are jsplice.py's).
- **F21 [SPLICE4-2] the `@PROVED` line (r216 F9's fix) has no check that can fail.** Every plant of it is
  answer-equivalent (M8 at 15 shapes; deleting the line at 4 cases, 0 mismatches). Deleting it moves reads at a failing
  REST from 2.0 to 65 per byte (J-loop) and to 74 (4a/F-v). No §5 check counts reads. **FIX-NOW** (a §5.3 row with a
  reads-count / step-budget detector at the §2.3 bound on a re-based REST site, or state that F9's fix is unguarded).
- **F22 [SPLICE4-3] S<TBD-4>'s stated mechanism (a HANG) cannot occur.** With `lo = max(C + WLO, G)`, the plant
  changes `lo` only at C + WLO = 0, where size_t wraps (a false match at 0). It survives every shape with C + WLO >= 1,
  and is EQUIVALENT if the kit uses signed arithmetic. **FIX-NOW** (restate the row's mechanism and aim its witness, or
  pick a plant that can fail).
- **F23 [SPLICE4-4] the splice's FAILMASK/LASTLANE are a scalar stand-in, not V's block test.** At W 32 on the Mac this
  is a 32-iteration byte loop, so R-4 ("the last verify part is just that test") and F11 ("the block writer returns its
  FAIL MASK") are evidenced only by the study headers, through the oracle. S<TBD-11> (NEON `>> 2` -> `>> 3`) is
  unreachable by the splice; planted in cj.h it bites (254,539 mismatches). **FIX-NOW** (one §5.6 sentence; add the
  `>> 3` mutant to oracle.sh).
- **F24 [SPLICE4-8] the `_Static_assert(JUMP_V_K_MIN >= WF_VBLK_MIN)` floor does not give the proof's K >= W.**
  WF_VBLK_MIN is 16, while V picks a 32 block at k >= 32. With W 32 at K < 32 the text over-reads: coordinator re-ran
  `[0-9a-f]{20}` 4a/F-v `--w 32 --head 0`, CRASH rc=138. This is harmless at 64, but G2-JV's force lever sits at the
  floor. **FIX-NOW** (W = the block V uses for this K; assert K >= W at the row).
- **F25 [SPLICE4-7] S<TBD-3>'s plant text matches two sites, one of them equivalent** (`@PROVED`). **FIX-NOW** (name the
  walk-exit site).
- **F26 [SPLICEJ-3, SUSPECTED] `@POSHEAD-end`'s `goto PROVED` names a function-scoped label.** Two sites in one
  function would fail to compile; no answer risk; no such artifact was found in about 100. **DOC** (say "a per-site
  label").
- **F27 [SPLICE4-1, BYID-3; coordinator HELD-1] §5.2 says "30 mutants: 25 killed, 5 survive".** The record has 28 / 23
  / 5, and the doc's own parts also add to 28. This is r216 F37's defect, recurring in the sentence that answers it.
  §5.2's "rehearsal (135 x86 arms)" is also stale: the record has 318. **FIX-NOW** (doc). (SPLICE-4: c4b_cap_K1 is
  equivalent at EVERY head, not only at head 2: wording.)

### D. By-id: fix-induced and rulings (required scope (c))

- **F28 [BYID-6] F5's fix makes D-jump admission depend on the layer, against the finder's own rule.**
  finder.c:662-663 says "The decision is the OFF variant's ... every layer inherits it", and l.696 sets
  `q.ff.layer = CL_L_OFF` (coordinator quoted both). No FIND row can see the art's layer, and the layer fact is not in
  §1.4's real count or U2's list. **FIX-NOW** (design: a finder-contract exception + its count, or put the hold on the
  render side: SIMD-on arts keep B-hors + T-vwin until the `on` verdict).
- **F29 [BYID-8] F11 x F21: the mask-only block writer moves NEON V's ACCEPTED bytes.** NEON V reduces with
  `vminvq_u8` (neon_v.md l.427 "CHOSEN", l.1298; coordinator quoted both). "V's stretch reduces `m == 0`" over the `shrn`
  mask changes V's emitted text at every NEON T-vwin/T-vscan site, so F21's V-identity gate fails by construction. If V
  keeps `vminvq_u8`, the writer has two outputs, against "ONE output, NO column". **FIX-NOW** (design: V keeps its
  reduction and arm 4 gets a mask-returning entry; state whether the x86 text is identical).
- **F30 [BYID-5] F16 x F7 x F17: the named homes cannot hold the values.** `plan_cost.def` rows are
  `MF_COST(name, value, unit, provenance, box, basis)`: one value, no target key, 1/100-cycle units (coordinator
  quoted). D176 Q1 moves rows into per-box measurement SETS. F, JUMP_V_K_MIN and JUMP_HEAD are per CLASS, but §1.4
  counts "1 constant JUMP_HEAD". "Derived at the searcher" cannot work for a measured `exactk` boundary or a `dlog`
  histogram. The rule constants 0.99 and {1, 2, 4, 8} carry no D149 label. **FIX-NOW** (a home keyed by class: a
  measurement-set row or a table column; drop "derived at the searcher" for the card-derived values; D149 labels).
- **F31 [BYID-9] card CJm reads zero cells at rev 2's values, and its column has no reachable deciding reading.** With
  the generic column at `range`, M == R bytes everywhere, so U2's "CJ and CJm NO LOSS" gate is met vacuously (K35
  class). The column's deciding rule needs a table reading on every verdict box, and only a force lever or an L0 study
  arm can produce one. §5.1 l.1034 brings back the per-BOX column. **FIX-NOW** (CJm gets a forced own-table arm and
  reads before the flip; fix l.1034's wording).
- **F32 [BYID-11] the CJV half of Q-4's YES keeps r216 F20's loop.** CJV ships with U3, and U3's trigger is
  [COVER-WIDTH-KIT] moving the width, yet [COVER-WIDTH-KIT] is to read CJV's cells. The §R2 F20 row omits the CJV half
  that §4.3, §7 and main's message carry. **FIX-NOW** (text: [COVER-WIDTH-KIT] reads L0's study cells, or CJV's rule
  file and bound cells run before U3 as a study card), and **QUESTION to main** (main's YES names those cells).
- **F33 [BYID-1] withdrawn rev 1 sentences survive unmarked.**
  - §0 Non-goals says the width is "main's, cover_cap.md".
  - "box-independent" survives at §2.6, §3.1, count.c:3 and cjcount.c:1 (F30).
  - §R2's F14 row says "U1's go".
  - §8.4 says "never alone" (F38).
  - §8.4 and §7 Q-7 point to a §2.5 head sweep / "item 4" that no longer exist.
  - §4.1(3) still says "unless main rules" (Q-3 is ruled).

  **FIX-NOW** (doc).
- **F34 [BYID-2] §5.4 still names `[0-9a-f]{8}` (K 8) as the `fd D-jump` witness, and `[0-9a-f]{16}` as its deny
  control.** That is a witness that cannot reach its row ([MECH-REACH] class). **FIX-NOW**.
- **F35 [BYID-4] `tests/memfn/g1_span_vector.py` is missing from §1.5.** §5.5 itself names it, and U2 moves one of its
  three real sites. §5.5's F22 reader grep searched `_sh[` rather than the shared `_in[`. The right grep also finds no
  reader, so F22's conclusion holds. **FIX-NOW** (doc).
- **F36 [BYID-7] F40: two "quoted" attributions in §2.6 are not in the record.** The kit manager's R-6 reading is not
  found at all; "main's R-7" is worded differently from the verbatim R-7. The doc calls itself "the only committed copy"
  of a gitignored ruling. **DOC** (cite r216 RULINGS.md's R-6/R-7 verbatim; drop or relabel the first).
- **F37 [BYID nits] minor wording.** §6 l.1188 attributes R-10's L0 hold to "the kit manager". §2.6a's table has no
  bp/B column although R-11 says "beside B/J-front/A" (B is in the batch). S<TBD-5> and S<TBD-14> may plant one defect
  twice. **DOC**.
- **Standing questions (BYID).** (1) D-jump is a sibling of D-hors (rev 2 says so: an interim row folded by D176 Q2).
  The arm-4 admission is a THIRD wfS member beside T-vwin / T-vscan, so the general form (one wfS V row keyed by a
  finder-row column) is now due. (2) The SF_UNIFORM_WINDOW-over-offsets fact is reusable by any skip that excludes
  candidates from one failing byte; no trigger is named. **PLAN** (both with triggers: the third member is D77's trigger
  for the general form; the fact's trigger is a second asker of `fd_stop.uniform`).

## Questions this round raises

1. (manager or main; F1) Which FLOOR rule does L0 read: the code's max(0.15, A/A), or the registered one with the round
   spread? The two give different Q-2 / dense K_MIN / composition verdicts on the Mac data.
2. (manager; F2-F8, F11, F17) Which job fixes land before 01:00 (each needs a re-rehearsal)? Should L0 gain cells
   (K 40/48/56 at `\d`; head 8 at h64)? Recommendation: F2, F3, F5, F6's HEAD record and F4's `cases 0` guard pre-run;
   F1/F7/F9-F13 fixed in decide.py and re-run on L0's raw lines after the run.
3. (main; F32) Q-4's CJV half: may [COVER-WIDTH-KIT] read L0's study cells in place of CJV's (which cannot exist before
   the width moves)?

## Per-unit verdicts (overall: NOT READY for any build go; answer-level soundness HELD)

| unit | verdict | rests on |
|---|---|---|
| L0 (queued) | runnable, NOT FINAL: fix F2, F3, F5, F6, F4's guard pre-run (re-rehearse); F1 ruled before its decide output is read | F1-F8 |
| R0 | ready as a triggered unit (trigger: L0 reads an x86 admission for D-jump) | r216 F24/F26 answered |
| U2 | not ready | F28, F31, F34, F35, F21, F22, F25, F19, F33 |
| U3 | not ready | F29, F30, F9-F12, F16, F17, F23, F24, F32 |
| U4 | ready with text fixes as a conditional unit | F14, F18 |
| D27 G2-J author (ruled) | unchanged; the round's population supports it (no emitter site has a REST or wlo != 0 today) | — |

## PROBED-AND-HELD (summary; counts in the critic files)

- Real-artifact splice: 1,208 critic cases (SPLICE-J 683, SPLICE-4 525) plus the coordinator's full battery re-run,
  0 answer mismatches in rev 2's text at every admitted shape. Holes decline. Equal-set re-spellings admit (no
  under-admission). One-offset other sets decline.
- Every arm-4 row at K = W, W + 1, non-multiples, heads 0/2/4/8/>= K, W 16/32, re-based and failing-REST shapes: 0
  mismatches, 0 faults. CHI, not WHI, is load-bearing in the forward bound (a plant faults).
- Complexity: J-loop 1 + R reads/byte, J-front/J-rev/POS-HEAD K + 1 at a failing REST, arm 4 <= 4.3: all linear in N.
- Plants: M1-M10 and MP1-MP3 re-read line by line; the five oracle survivors' EQUIVALENT claims proved by argument with
  no counter-case. F-v's r + 2 is exactly the equivalence edge (r + 3 bites). §5.6's arithmetic re-adds (except F19's
  432).
- decide.py/poshead.py: re-run byte-identical; 14 + 3 constructed-outcome drills. The manifest and the match-count
  checks fail when they should. `\d` K_derived 54-64 reproduces (on its stated reference). HEAD h* 4 / 8 reproduces.
- L0 rehearsal re-run (Rosetta): DONE rc=0, 318 x86 arms, manifests 134 / 45. The trace of c4ah4t@h32 and bp@d16 holds
  end to end. AVX2 flags only on b4*/c4* (F31 held).
- By-id: 26 ANSWERED (+ R-11, R-12), 18 PARTIAL, 0 NOT. r216 verifier numbers all agree except the mutant total. Owner quotes 11 / 11
  word for word.

## Which lens caught what

- L0 job defects: L0JOB (8). MEAS found F1 and F2 independently (the FLOOR and StopIteration drills). The coordinator's
  setup found F1, F4 and F27 first.
- Constants and decisions: MEAS alone (F9-F18). BYID reached F9 from the by-id side (F7/F17 PARTIAL).
- Splice coverage and fidelity: SPLICE-J and SPLICE-4 independently (F19, F20). SPLICE-4 alone owned the plants (F21-F25).
- Fix-induced design contradictions: BYID alone (F28-F32). They come from pairs of r216 fixes (F11 x F21, F16 x F7 x
  F17, F13 x F23 x F32, F5 x finder.c).

## Lessons for the guide (proposed; see .coord/process.md)

1. When a design's decisions come from a committed decide script, one lens implements the rules from the TEXT first
   and diffs against the docstring AND the code (this round: the FLOOR's third term existed in two texts and not in the
   code; found by three routes).
2. A splice battery's "decline" lines need a reason census: a parser limit that reads as a decline (unparsed-helper)
   hides a whole K range from both the controls and the mutants (F19).
3. A fix that is answer-equivalent by design (a remembered bound, a complexity line) needs a non-answer detector (reads
   or steps) in the same revision (F21).

## RULING (kit manager, 2026-12-11)

**Verdict accepted: NOT READY for any build go; answer-level soundness HELD** (0 mismatches over 1,208 critic splice cases plus the coordinator's full re-run). Rulings, by the draft's questions:
1. **F1 (which FLOOR):** the REGISTERED rule, max(0.15, A/A, the largest round spread read). The design text is the record; the code is fixed to it (lane cjl0fix).
2. **L0's job fixes:** pre-run, in lane cjl0fix: F2 (StopIteration), F3 (the DONE line), F5 (gnutimeout), F6 (the HEAD record and tree ref), F4 (the `cases 0` guard), plus F1's code fix, re-rehearsed. F7 and F9-F13 are decide.py changes, re-run on L0's RAW lines after the run (the raw timing lines are unaffected). NO new cells are added to L0 (K 40/48/56 at \d, head 8 at h64): the slot is fixed, and the need is judged after L0's numbers.
3. **F32 (Q-4's CJV half):** to main.

**Sequencing (the kit's economy ruling):** rev 3 starts AFTER L0's verdict (12-12) and folds in the Linux numbers.
- U2's items (F19-F22, F25, F28, F31, F33-F35) are FIX-NOW for rev 3.
- U3's items (F9-F12, F16, F17, F23, F24, F29, F30, F32) are PLAN: arm 4 reaches no cover site until [COVER-WIDTH-KIT] moves (rev 2: JUMP_V_K_MIN above the width at every class). Rev 3 re-labels U3's constants PROVISIONAL with that trigger, and does not polish them now. EXCEPTION: F11 (the mask-only block writer would move NEON V's vminvq_u8 bytes) is FIX-NOW as TEXT. Rev 3 states that U3 must not change V's emitted bytes, and that any added mask output is a separate writer, so NEON V's N2 is unaffected.
- R0 is ready as a triggered unit. U4 is ready with text fixes as a conditional unit.
- The 18 PARTIAL ids from r216 are closed in rev 3 under the same split.

**Process:** the SPLICE lens row is not in the pcrec-critic skill on origin. Main says it committed one line locally; it is asked to push it, with the decline-reason census this round proposes.
