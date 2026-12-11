# Review r216 memfn-classjump (design): class_jump.md rev 1, R-52 [KIT-CLASSJUMP] — DRAFT, dispositions PROPOSED

Coordinator draft for the kit manager's ruling. File as `docs/dev/reviews/2026-12-10-r216-memfn-classjump.md` with the
sibling dir `2026-12-10-r216-memfn-classjump/` (critic texts, verify.md, COMMON, prompts; in `review/` beside this draft).

## Subject and freeze

- **Subject**: `docs/design/memfn/class_jump.md` rev 1 (PROPOSED) at `72ac356ead4a50ae793ba9bb41a4779ba516201c` (branch
  lane/classjump = origin lane/memfn-classjump; the doc's own last commit = the tip), with its evidence dir
  `docs/design/memfn/class_jump/` and its study input `classscan.md` + `classscan/` (same branch).
- **Review tree**: the subject commit (it holds the window split and neon_v.md rev 2.2), worktree built `make CC=gcc-16`.
  **Main at the freeze**: origin/main `cc07c9479` (unchanged at every re-check, the last at 00:24 on 2026-12-11). Non-kit
  cited sites diffed subject vs main: 0 stale (PREMISE, SLOT probes).
- **Rulings frozen**: R-1..R-8 (the lane's rulings file, verbatim from the launch brief), main's Q-3/Q-4/Q-10/Q-2 rulings by
  message, decisions.md at cc07c9479 (D147 + add. 8/8.1/8.2, D149, D155, D204 + add. 1, D207, D77, D144 add. 1, D174, D176,
  and D202, which the critics found in force and uncited).
- **FREEZE NOTES** (not findings): R-52 and its amendments 1-3 have NO committed record (main's requests.md copy is
  local-only; the lane's rulings file is gitignored); main's Q-3/Q-4/Q-10 rulings are by message only; D147 add. 8.1/8.2
  and D204 add. 1 exist on main but not in the subject tree; main lacks the window split and neon_v.md (expected: the build
  lands on kit branches).
- **FREEZE DRIFT**: none (decisions.md, plan.md, requests.md unchanged on origin/main from freeze to hand-back).

## Coordinator evidence re-run (before briefing; blind to critics)

- `oracle_gen.py` 390,195 cases; `oracle.sh` (NEON, heads default/0/1/4/7) every versions line `mismatches 0`, mutant set
  identical to the committed record (25 lines: 21 killed, 4 survived); `oracle_x86.sh` (Rosetta AVX2, heads 0/2/4)
  5,462,730 runs each, 0 mismatches; `count.c` 42 cells and `cjcount.c` 70 cells byte-identical to the committed outputs.
  **GREEN.**
- Run kit rebuilt from the committed scripts: 241 arms, artcheck 0 mismatches. Three HELD items surfaced in setup
  (coordinator-found; two were also found by critics): HELD-1 the mutant arithmetic (= SIM-7); HELD-2 §2.6's `\w{1000}`
  count row has no committed output (re-run reproduces it exactly: eng 0.5/0.5/16.4, dlog 0.5/0.5/16.6); HELD-3 the
  committed `build.sh` never builds the `c4*` arms that `time.sh comp`/`dtab` time (= MEAS-4).
- Timing not re-run by the coordinator; MEAS spot-timed 20 cells: every decision-bearing directional number reproduces
  within 2-7 %.

## Lenses as run

| lens | model | question | why chosen | findings |
|---|---|---|---|---|
| PREMISE (+ goals, + cost/overlap) | opus | Is every claim about today's tree and data true; are the goals ranked, checkable and served in order; what does each unit cost and buy at today's width? | a new mechanism + a build proposal; goals always | 12 |
| SOUND (+ complexity) | opus | Hand-execute §2.3/§2.4/§2.6's text with every kept guard at REAL cover sites; the bytes-read bound of each spelling | the design's answer identity rests on proofs written for the study's whole-site window; owner's standing O(n^2) item | 7 |
| SIM | opus | Recompute every derived constant/ratio from the doc's own formula; drill every selection rule on constructed outcomes | many derived cut-overs and first-match rows | 8 |
| MEAS (+ harness fidelity, + checks) | opus | The three standing questions, per-arm axes, the cards as estimators, L0's power to decide; is the timed thing the gated thing; can each §5 check fail | a measured design whose verdicts are owed to L0 and three cards | 9 |
| SLOT (+ rulings, + owner quotes, + standing questions) | opus | Every new table/row/column/constant to its home; every ruling's consequence, with hand mappings for the post-commit ones | eight new slots; rulings written beside or after the subject | 18 |
| VERIFY | opus | 17 grouped items (every behavioural/number claim) | interlocking semantic claims | 17 HOLDS |

All five critics returned within the launch turn (9-12 min each), files complete, lanecheck DONE rc=0. The quote/ruling
claims not given to the verifier were checked inline by the coordinator (all hold; commands in `.coord/`).

## Findings (consolidated; every lens that found a root is named)

Severity tags: answer / speed / design / maintenance / doc. Dispositions PROPOSED; the manager rules.

### A. Answer-level

- **F1 [SOUND-1, PREMISE-2, SIM-5] SF_UNIFORM_WINDOW admits a window with an UNTESTED offset; B then misses real
  matches.** §1.4 defines it over "every plan position in [wlo, whi]"; the plan drops full-set offsets, and `hors_window`
  returns the span core regardless. Real D-hors sites today: `[0-9a-f]{8}[\s\S][0-9a-f]{7}` (K 16, offset 8 untested),
  `[0-9a-f]{12}(?s:.)[0-9a-f]{12}` (K 25, offset 12). Verified (V1): hand-execution on `0123456789ab-0123456789ab`
  loses re's (0, 25); the splice harness on W's real artifact: 6,421 / 36,994 and 3,573 / 27,329 mismatches for each of
  J-loop/J-front/J-rev; control `[0-9a-f]{16}` 0. No named check reaches it (S<TBD-5> is "two sets"; G2-J draws no hole).
  **FIX-NOW**: define the fact over OFFSETS (entry count == K, all core, all X); add a hole draw to G2-J and a sabotage row
  with this witness. Three lenses, three routes.
- **F2 [SOUND-2] §2.3 uses `q` in two conventions.** The quoted J-loop leaves q one above the miss; the quoted exit treats q
  as the miss. Literal splice: 76,335 / 159,051 mismatches (V2). **FIX-NOW** (one convention, name the miss `x` as §2.4 does;
  re-spell S<TBD-2>).
- **F3 [SOUND-3] LOOP STATE `G = C` (written before RAISE) asserts [C + wlo, C) are members when wlo < 0.** Latent: every
  cover window today has wlo = 0, but hors_facts admits wlo < 0 and G2-J draws it (V3). **FIX-NOW** (`G = C + wlo` after RAISE).
- **F4 [SOUND-6, SUSPECTED, latent] arm 4's exits are the study's whole-site exits**: `last` undefined at a site with a
  REST, "a pass proves r" skips TEST/BOUND at C = r. **FIX-NOW** (text: last = N - 1 - chi; re-enter the skeleton at C = r).

### B. Speed / complexity / measurement reference

- **F5 [PREMISE-4, SLOT-4] U2 retires today's ACCEPTED SIMD-on V at every dense uniform window K 16..39, with no SIMD-on
  reading.** T-FIND decides at the OFF variant; at `-fmemfn-simd=x86-64-v3` `[0-9a-f]{32}`/`{20}` are D-hors + V
  (`span-vector@w32`) today (V5); after U2 they are scalar B (arm 4 admits none below 40). Card CJ is SIMD-off only; Q-6
  re-aims C6 away. D147: "Every acceptance reading ... reports BOTH layers". **FIX-NOW** (design choice: keep T-vwin for
  D-jump windows at SIMD-on, or give CJ an `on` arm J@on vs D-hors+V@on; list the SIMD-on movers in §5.5).
- **F6 [SIM-1, MEAS-1] arm 4 is measured against J-loop (B), not the scalar default the design recommends (J-front).**
  Within-file exactk at head 4: `\d{32}` b4h4/bf 1.60, 4a 1.61, 4c 1.32 (both rounds); `[0-9a-f]{32}` 1.80; `\w{40}` 1.49
  (V9). Against B the same cells WIN; §2.5's "dlog 1.01-1.07 not a LOSS", the head-4 minimax (flips to head 2 vs J-front)
  and §2.6's "4c wins exactk" all flip with the reference; against J-rev, `\d{64}` dlog loses 1.31-1.60. **FIX-NOW** (state
  the reference per Q-1 outcome; L0 decides Q-1 BEFORE the arm-4 fits; re-read §2.5/§2.6 conditionally).
- **F7 [SIM-2] N = ceil(F / c_s) is not the solution of §2.5's own inequality, and F comes from cells rev 1 never admits.**
  Solving c_s·d > c_b·ceil(d/W) + F: 2d* = 48 (F 8.93, W 16), span 34-56, not 30-48 (V10). F is B4 - B (back AND forward
  blocks); the back step alone (B4b) gives 42-48. At the dense classes rev 1 admits, F = 6.13 / 4.85 -> 2N 28 / 22, which
  would put arm 4 INSIDE today's width at `[0-9a-f]{32}`, where F6 shows it loses. **FIX-NOW** (L0's recipe solves the
  stated inequality, from the back-step arm, at the admitted classes; or relabel JUMP_V_K_MIN as the measured exactk
  boundary vs the shipped scalar).
- **F8 [SIM-3, MEAS-3 (iii)] the composition rule "4c iff K < W·F/c_b" (~180) is refuted by its own cells.** 4c pays
  60-90 % of F too (per-hit overhead net of blocks 7.2 vs 8.9 ns); at K 1000 (rule picks 4a) 4c wins exactk 0.86x and 4a
  wins hitdense 0.78x, both rounds (V11): a REGIME trade, not a K rule (K-1). L0 has no cell between 64 and 1000.
  **FIX-NOW** (relabel MEASURED trade or default 4c; re-aim S<TBD-13>; drop "L0 confirms" for Q-9 or add K cells).
- **F9 [SOUND-4] J-loop never advances G on the proved path**: under a failing REST every spelling is O(N·K) (= today's A
  and D-hors, so not a regression); one assignment `G = C + whi + 1` makes J-loop 2.0 reads/byte at every K (counts at N,
  2N, 4N). Latent (no cover site has a REST without the assertions module). **FIX-NOW** (text + state each spelling's bound).

### C. Design: slots, homes, rulings

- **F10 [SOUND-5, SLOT-3] "the forward confirm is V's own `<p>_mf<h>_vs<j>` selector ... not a new function" names a
  function that (a) is not written at a D-jump window (wfS's V rows key on the D-hors/R7w finder row) and (b) tests a
  compile-time stretch, not [e + 1, r + K).** The default `F-v` has no built or oracle-run instance (V4). **FIX-NOW**
  (decide: a runtime-length entry as a declared V-table column, or a fixed stretch with its re-read re-costed; add `F-v`
  to oracle.sh). SLOT's general form: one wfS V row keyed by a finder-row column (a third member: T-vwin, T-vscan, D-jump).
- **F11 [PREMISE-3, SLOT-5] the `reduce` ∈ {ALL, LAST} column has no coherent home**: the V level table's rows are LEVELS
  (one cell per row), the table and its x86 cells are N1's (no `levels_c.def` in W or at main), and r209 SLOT-10 narrowed
  that table to one question. U3's x86 half also depends on N1. **FIX-NOW** (text: the block writer returns its FAIL MASK,
  each caller reduces it — R-4's "ONE added output" literally; U3 after N1, both halves).
- **F12 [PREMISE-7, SLOT-14] B is not "three rows, each in a table that already exists"**: two new tables, a new form, a
  new fd_stop field, R0, and "K >= JUMP_K_MIN" has no column in fd_rows (only FL_KEY is live; V8) — a second new fact. And
  `wf_jumprows[]` carries two questions (scalar spelling; arm-4 composition) with different keys, readings and denies; the
  F-v/F-lane resume, arm 4's admission and the head have no table. **FIX-NOW** (restate §1.4 with the real count; one table
  per question; home arm 4's admission as a wfS row keyed on the D-jump brow with JUMP_V_K_MIN as its k bound).
- **F13 [SLOT-1] `wf_memrows[]`'s TARGET key is unreachable at SIMD-off**: every SIMD-off art is `none:generic` (V16), so
  the "x86 column" and "arm64 column" are never read at the layer arm 3 and CJ/CJm live in; LAYER duplicates the target fact;
  a per-ISA SIMD-off text contradicts D147 add. 6 (portable). **FIX-NOW** (one portable `generic` column with its deciding
  rule; per-target columns for SIMD-on only; re-map Q-10's ruling).
- **F14 [SLOT-12] Q-10 YES vs U1's plan to fill the arm64 column from the Mac**: R-3 and D144 add. 1 forbid a byte move on a
  Mac reading; D147 add. 8.1 covers NEON V's own cells only. **FIX-NOW** (arm64 column `M-range` until the owner admits a Mac
  reading for it: an OWNER QUESTION; drop "or per box": a compile cannot see the box).
- **F15 [SLOT-14 (4)] the membership row is narrowed to the window family**: `kit_set_test` is also called by ofsskip.c and
  generic.c; the measured fact is the set test's. **PLAN** (recommend the row table beside `kit_set_test`, on touch at U1, per
  D204 add. 1 (3); trigger for other families: a measured multi-range ofsskip cell).
- **F16 [SLOT-7] c_s, c_b, F and the three cut-overs derived from them become source constants beside `plan_cost.def`**
  ("ONE declared table every cost row reads"; D176 Q1 "the target ... selects the set"; re-measuring a row is a byte-moving
  kit event). One compile-time constant cannot serve W 16 and W 32 boxes. **FIX-NOW** (text: MF_COST rows per target,
  cut-overs derived at the searcher; L0's "replaces the constants" listed as the byte-moving event).
- **F17 [SLOT-8] JUMP_HEAD = 4 is the backward cut-over R-5 rules DERIVED, "never a hand-picked N"**, picked by minimax over
  the sweep {2, 4, 8, 22} after both derived values lost a regime; labelled DERIVED in §2.4 and MEASURED in §2.5.
  **FIX-NOW** (state the derived quantity 4 stands for (dlog's max short walk, P(d <= 4) = 1.000) so L0 moves it, or put the
  deviation from R-5 to main with the evidence).
- **F18 [SLOT-16] D-jump is a second skip METHOD added as a first-match T-FIND row gated by HORS_MIN**, the constant D176 Q2
  rules DELETED in favour of ONE priced Table A method choice. **FIX-NOW** (text, minimum: D-jump is an interim row that Q2's
  build folds into Table A; D-jump's HORS_MIN read in Q2's deletion scope; why first-match order is a constant preference).
- **F19 [PREMISE-8, SLOT-2] "the width is main's" contradicts D202 (+ add. 1, 2): the cover width is the KIT's decision, per
  layer, a table per content kind ([COVER-WIDTH-KIT], not-started).** The subject cites neither. U3's blocker is mis-homed,
  Q-4's YES cannot unblock it (D202 (3): §11.4's numbers are recorded, not acted on, until [COVER-WIDTH-SIMD]), and arm 4's
  40 > 32 is [COVER-WIDTH-KIT]'s own trigger shape. **FIX-NOW** (re-home §3.4/Q-4/Q-7/U3 on [COVER-WIDTH-KIT]; report the
  trigger reading).
- **F20 [SLOT-11] main's Q-4 ruling names "CJ's K 64/1000 cells"; card CJ has no K 64 cell** (only CJV lists K 64/1000, and
  CJV exists only with U3, which waits on the width: a loop). **FIX-NOW** (name the cells in CJ — `[0-9a-f]{64}` (§11.4's own
  synthetic), `[ab]{1000}` — state which comparison they enter; drop U3 from Q-4's consequence). Launcher: Q-4's wording
  may need re-issue.
- **F21 [SLOT-10] NEON arm 4 has no acceptance path on the Mac**: a new aarch64 form, so D147 add. 8 governs; add. 8.1 admits
  NEON V's own cells only. §4.2 M1/M2 and §6 U3's "then the Mac NEON" gate is unreachable. **FIX-NOW** (text: NEON arm 4
  built and G2-checked, not accepted; an OWNER QUESTION to extend add. 8.1, asked with L0/CJV's x86 numbers; add a V-identity
  gate at U3 so 8.1's cells are not re-opened).
- **F22 [SLOT-13] Q-3's NO covers the comment block; the default-bytes mover is the DECLARATION** (`sh[256]` out, `IN[256]`
  in; the comment is MF_CMT_NONESSENTIAL and absent by default, V17), and `IN[256]` is shared by several forms, outside the
  ruling's "one search form". **QUESTION to main (Q-3')**.
- **F23 [PREMISE-10] §3.2 says the membership row "rides B-jump's unit (U2) ..., never alone"; §6 makes it a separate U1
  landing first** with no D-hors+table vs D-hors+range reading. **FIX-NOW** (pick one).
- **F24 [PREMISE-12] R0 (architect step + remodel) is ordered before L0, which decides whether U2 admits ANY site on the
  verdict box** (on the Mac, range-spelled B loses at the only admitted class). **FIX-NOW** (L0 first; R0's trigger "L0 reads
  an x86 admission for D-jump").
- **F25 [PREMISE-9] Goal 2's bar (B / today <= 0.1 in random/miss-heavy) is met at NO rev-1 site** by the subject's own
  §8.3 (best 0.12-0.30 at `[0-9a-f]{32}`; J-front the worst); the gain lives at U4's conditional sites. **FIX-NOW** (restate
  against the admitted sites or mark it U4's).
- **F26 [PREMISE-1] R0's site list misses two of five `w->skip` readers** (window_span.c `wf_stretches`, `wf_loop_len`; V6);
  a range in the test with a single index in the stretch enumerator desynchronises every later stretch silently.
  **FIX-NOW** (add both, plus a sabotage row).

### D. Checks, the L0 job, the cards

- **F27 [MEAS-3 (i)(ii)(iv)] L0 produces raw lines, not the decisions §4.2 says it makes**: tables.py's `unroll` column order
  drops every `c4*` and `b4h22*` arm (V13); no script computes F, c_s, c_b, N, the head minimax, the composition boundary or
  a Q-1 minimax; no decision rule is written before the data (Q-2's "inside the card floor" borrows a statistic L0 does not
  compute); c_b at W 32 needs x86 counts nobody produces. **FIX-NOW before L0 is queued** (a committed decide script with
  stated rules — reference, cells, regimes, margin, both rounds, an A/A duplicate arm — or relabel L0 "raw readings; decisions
  at rev 2").
- **F28 [MEAS-4, coordinator HELD-3] the timing pipeline cannot fail on a missing, crashed or swapped arm** (`|| continue`;
  tables.py rc 0 with an arm deleted, V13; the match-count check is vacuous in 28 of 50 cell-regimes); the committed
  `build.sh` cannot build the `c4*` arms of §2.6/§3.2. **FIX-NOW before L0** (arm manifest, crash = failure, `c4*` in the glob).
- **F29 [SIM-6, MEAS-2] `%.4f` ns/B quantizes the `\d{1000}` miss cells** (0.0005-0.0019 ns/B): the quoted 1.07 (the head
  minimax's worst cell and §2.5's residual), 1.36 and 1.20 are one-ULP ratios (V12); Zen 4 quantizes harder. Some single-round
  cells move 13-22 %. **FIX-NOW** (6 digits or ns/hit before L0; drop or re-measure those ratios).
- **F30 [MEAS-8] "box-independent" counts use libc `rand()`** (count.c, cjcount.c): Zen 4's subjects are other bytes.
  **FIX-NOW** (run the counts in the job, or a fixed in-source PRNG).
- **F31 [MEAS-9, SUSPECTED] L0 compiles the SIMD-off reference arms with `-mavx2 -mbmi -mbmi2`.** **FIX-NOW** (cheap: only
  b4*/c4* get the flags).
- **F32 [MEAS-5, PREMISE-6, SIM-4] card populations**: `[0-7]{32}` and `[ab]{1000}` are not D-hors sites (J == H bytes: A/A
  cells; V7); `[0-9a-f]{17}` is K 17, the boundary pair `[0-9a-f]{16}` / `{15}` is missing; CJV's admissible population at
  rev 1 is `[0-9a-f]{256}` alone; CJm is byte-identical on Linux (x86 default M-range); U1-then-U2 compounds two sub-floor
  regressions to 1.32 against pre-U1 today. **FIX-NOW** (text).
- **F33 [MEAS-6] the cards omit `exactk`**, the regime where the measured losses live (cards.py hit-dense = `solid`).
  **FIX-NOW**.
- **F34 [PREMISE-11, SIM-4, SLOT-6] the rows.tsv witnesses miss**: `[0-9a-f]{8}` is K 8 < 16 (D-hors keeps it; no re-aim
  needed); `[0-9a-f][0-9][0-9a-f]{6}` is B-walk, not D-hors; §3.1's "D-hors narrowed to its non-uniform windows" is false (it
  keeps K < 16 and denied windows). Working witnesses: `[0-9a-f]{16}` (D-jump), `\w[0-9a-f]{20}` (non-uniform D-hors, also
  a T-vwin re-aim). **FIX-NOW**.
- **F35 [PREMISE-5] §1.5 misses binders U2 de-reaches**: simd_floor_check.py's two HORS V witnesses (incl. the only B = 32
  one), span_pins.py / span_ksource.py, finder_check.py FIND_ROWS, row_floors.tsv, row_map.tsv, stream_support.tsv,
  d27_frame floors, axes/memfn_arm.py, S3285 (WF_SPAN_HEAD). **FIX-NOW**.
- **F36 [MEAS-7] the §5 checks**: S<TBD-13> cannot fail (4a/4c answer-identical, V15); G2-JV's K list is below JUMP_V_K_MIN
  except 64 (needs a force lever to the K >= W floor and head 0); S<TBD-5>'s detector excludes its trigger; G2-M unreachable
  on x86 without a force lever; S<TBD-4> is a HANG, not only an over-read; G2-J's "K 2..1000" vs G2W_MAXPOS 128;
  oracle_x86.sh has no mutants. **FIX-NOW**.

### E. Doc

- **F37 [SIM-7, HELD-1]** "26 mutants: 22 killed" -> 25 / 21 (and c4b_cap_K2 is equivalent only at head 2). **FIX-NOW**.
- **F38 [SIM-8]** five ranges/"never" sentences the outputs do not give (Q-1's 1.2-1.6x, Q-2's 10-250x, §3.1's "every
  hit-dense cell", §2.4's "forward confirm alone never pays", §2.5's 4.7 ns). **FIX-NOW**.
- **F39 [SLOT-15]** Q-1's and §2.3's "beats today in every regime" carry TABLE numbers without R-8's MAC DIRECTIONAL label
  or the spelling condition (range B loses solid 1.37x). **FIX-NOW**.
- **F40 [SLOT-9]** §2.6 attributes "a rule chooses only if no single one wins every regime (K-1)" to the kit manager and "each
  composes V and states its cut-over" to R-7; neither is in the record in force; and the owner's {min, max} sentence favours
  BACK-to-the-front, while the design files the FORWARD-first composition under "the owner's {min, max} case". **DOC** (the
  launcher can confirm whether the first is its own message; cite a record or drop; relabel the run-END reading as main's/the
  kit's).
- **F41 [SLOT-17]** "D204 add. 1 (a table and its searchers in one file)" glosses D204 (3); add. 1 (2026-12-10) is the
  representations/on-touch reading, and bears on R0's `struct wf_plan` owner. **FIX-NOW**.
- **F42 [SLOT-18]** `F-v` labelled CHOSEN (not a D149 class: UNMEASURED DEFAULT); JUMP_V_K_MIN's floor restates
  WF_VBLK_MIN instead of its `_Static_assert`. **FIX-NOW**.
- **F43 [SOUND-7]** 4c's tail "clamped to end at q" reads below p; the code clamps at max(q - W, p). **FIX-NOW**.
- **F44 [coordinator HELD-2]** §2.6's `\w{1000}` count row has no committed output. **FIX-NOW** (commit the cjcount cells).

## Questions this round raises for main / the owner

1. (owner, via main; F21) extend D147 add. 8.1 to NEON arm 4's cells, or leave NEON arm 4 unaccepted.
2. (owner, via main; F14) may a Mac reading fill the arm64 membership column (a scalar byte move), or does it stay M-range?
3. (main; F22) Q-3': are a search form's own file-scope helper DECLARATIONS, and a helper several forms share, program text
   under D207?
4. (main; F20) Q-4's ruling names "CJ's K 64/1000 cells": which cells, entering which comparison?
5. (main; F17) JUMP_HEAD as a measured minimax: a deviation from R-5's "never a hand-picked N", or re-derive.

## Per-unit verdicts (the round's overall verdict: NOT READY for any build go; L0 queueable after its job fixes)

| unit | verdict | rests on |
|---|---|---|
| R0 | not ready | F26, F24 (order behind L0), F41 |
| L0 | ready to queue AFTER the job fixes (no design change needed for a study job) | F27, F28, F29, F30, F31; F6 (decide Q-1 first) |
| U1 | not ready | F13, F14, F23, F32 |
| U2 | not ready | F1 (answer), F2, F3, F5, F12, F18, F32-F36 |
| U3 | not ready | F6, F7, F8, F10, F11, F12, F16, F17, F19, F21, F4 |
| U4 | ready with text fixes as a conditional unit | F25, F18 |

Critic verdicts diverged only on L0 (PREMISE/SLOT "ready", SIM "text fixes", MEAS "not ready": MEAS owned the job's fidelity)
and R0 (SIM "ready", PREMISE "not ready": PREMISE owned the skip readers). The table follows the owning lens.

**D27 recommendation**: a spec-first G2-J case author, denied memfn/src, writing uniform-window sites from §1.4/§2.3's
promise: F1 was invisible to every check derived from the study's whole-site model.

## PROBED-AND-HELD (summary; counts in the critic files)

- Every §1 site-map command (24) re-run in W hits its symbol; §1.1's premise rows exact; non-kit sites at main unchanged.
- The §2.3 lemma at today's shapes (wlo 0, no REST): 426,900 + 101,271 splice runs per spelling, 0 mismatches; reads stay in
  [max(F, 0), N); WF_SPAN_HEAD 64 covers every K <= 65 inline.
- Complexity without a REST: every design spelling linear (J-loop 1.00, J-front <= 1.40, J-rev <= 1.97 reads/byte; today's A
  up to 32.5 at near-miss).
- §2.5's backward-distance table, constants c_s/c_b/F (arithmetic), the heads table, §2.6's timed table, §3.1 counts, §3.2,
  §3.4, §8.3, §8.4: reproduce from the committed outputs; tables.py match counts agree in all 100 groups.
- Owner quotes R-1, R-4, R-5, R-6, R-8: 6/6 word for word; R-5's p/(1-p) vs 1/(1-p): consistent (d counts the miss).
- D155, D174, D77, D207 (FORMS token = a real bump), D144 add. 1 labels: agree (except F14).

## Which lens caught what

- Answer: SOUND (F1 by splice on real artifacts, F2, F3), PREMISE (F1 by reading hors_window), SIM (F1 SUSPECTED by reading
  the plan writer). SOUND was the only lens with a harness on REAL emitted sites.
- Reference/baseline (F6) and composition (F8): SIM and MEAS independently (one assigned owner would have saved one).
- Rulings/homes (F11-F22): SLOT alone for most; PREMISE on D202 (F19) and the "three rows" claim (F12).
- Job fidelity (F27-F31): MEAS (+ coordinator HELD-3).

## Lessons for the guide (proposed; see .coord/process.md for the full list)

1. A kit design proved on a STUDY harness (standalone scan functions over a whole-site window) needs one lens that splices
   the design's text into the REAL emitted artifact at shapes the study cannot express (holes, wlo != 0, REST positions):
   F1-F3 were found only there.
2. When a design compares a SIMD arm with a scalar arm while also choosing the scalar default, every ratio must name its
   reference row; COMMON should assign "the reference of every ratio" to ONE lens (F6 found twice).
3. The coordinator's run kit must be built FROM the committed scripts only; an arm a quoted table names that the scripts did
   not build is a finding (HELD-3 = F28 found at setup).

## RULING (kit manager, 2026-12-11)

**Verdict accepted: NOT READY for any build go.** Every proposed FIX-NOW is ruled as proposed (F1-F14, F16-F21, F23-F39, F41-F44); F15 is PLAN, F40 is DOC. Rev 2 comes from ONE fix lane (classjump2). Because F1-F4 are ANSWER-level and F7/F8 contradict their own cells, a RE-CHECK round follows rev 2. It runs at least the soundness lens WITH the real-artifact splice, and the measurement lens on the re-derived constants.
- **F1:** rev 2 defines the uniform-window fact over OFFSETS. It re-runs the splice harness on W's real artifact for every hole pattern (0 mismatches required, with the control), and adds a hole draw to G2-J plus a sabotage row with the F1 witness.
- **Q-1 (provisional):** J-front is the default for rev 2. Arm 4 is re-measured against J-front (F6), not J-loop. L0 decides by minimax.
- **L0:** NOT queued until rev 2 lands F27-F31 and F6. Main is told the window is still wanted, but the job waits for those fixes.
- **The D27 G2-J author:** ACCEPTED, as its own unit before U2's build (a spec-first author denied memfn/src, writing uniform-window sites from the design's promise).
- **Questions:**
  - (3) F22 Q-3', (4) F20 and (5) F17: sent to main.
  - (1) F21, NEON arm 4 under D147 add. 8.1: NOT asked now. Arm 4 reaches nothing until the width moves (Q-7), so it is asked when U3's trigger fires.
  - (2) F14, whether a Mac reading fills the arm64 membership column: for the OWNER, at U1's build go, with the lean "yes for the arm64 column only, since no Linux arm64 box exists; scope it as add. 8.1 is scoped".
- **Process:** proposed to main for pcrec-critic: when a design was proved on a study harness, one lens splices the design's text into the REAL emitted artifact.
