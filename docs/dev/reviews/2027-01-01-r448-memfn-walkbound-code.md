# Review r448 — memfn-walkbound-code (CODE): R-69's build, units B0, A and B

- **Date:** 2027-01-01. **Coordinator:** crit-memfn-walkbound-code (opus). **Mode:** code.
- **Subject:** `lane/memfn-r69` at `2e68a0b40` (worktree r69d). **BASE:** main `c51bc6c0a` (origin/main). Per-unit bases:
  B0 = `c51bc6c0a..8d8f652e1`, A = `8d8f652e1..cfb49dfdf`, B = `cfb49dfdf..2e68a0b40` (abi readers in `2449bb2f3`).
- **Design built:** `docs/design/memfn/walk_bound.md` rev 3 (`b100ce22b`) §12, with its rev 3.1 note in §2.3 (`62494c45d`).
  Design review: r447 (memfn-r64 worktree, with INPUTS). **Rulings:** `docs/dev/lanes/r69d_rulings.md` R-0..R-9 at the
  subject (`7c6f015da`). **Request:** memfn/docs/requests.md, the three R-69 sections.
- **Out of scope:** the timing (unit T), its harness fidelity, the draw (unit L), the Linux-only legs (OWED).
- **Status: DRAFT with PROPOSED dispositions, for the manager to rule.**

## Verdict in one paragraph

No answer-level finding. The mend's text is what the design says at every class and target we could reach. It held
194 ASan + libpcre2 cells at default, armv8-a (gcc-16 and clang) and x86-64 / x86-64-v3 (clang under Rosetta), N = 0..120,
every start offset, with 0 differences. The hard gate is red on S6075 at all four targets. Unit A's proof re-runs to
3,870/3,870 equal. Every abi reader moved in the one commit. The PLACE CLAUSE moves only WL sites.

The findings are in three groups:
- **One mech row the subject broke without re-running it (ROWS-3).** S5892's REACH now reads UNREACHED on the clean
  subject, because the PLACE CLAUSE adds a second `#undef` line.
- **Missing controls on the hard gate and the lint (SHAPE-1..5, ROWS-4).** The checks go red on the defects, but some of
  their clauses can be deleted with nothing red. One of these is the bound written from d in place of w, in every arm.
- **Text that says more than its evidence.** This covers the owner's comment's "up to 1.27" citation (CONTRACT-1), a
  spec size range (CONTRACT-2), §6.5's lost "a later compiler owes a timing" (CONTRACT-3), unit A's record (IDENT-1/2)
  and the vector-level answer leg (EMIT-1/2).

Proposed: 15 FIX-NOW (all small, no code path of the emitted text changes), 3 DOC, 5 NOTED, 1 REJECTED. No blocker at
the answer level. ROWS-3 must be fixed before the full mech run, or that run reads S5892 UNREACHED.

## Lenses as run

| lens | model | one question | why chosen | state |
|---|---|---|---|---|
| EMIT | opus | What does the new emitted text do worse or differently, and do its answers hold where it is RUN (main's ask 6)? | emitted C; the PLACE CLAUSE; R-8 (b) | complete, 3 findings |
| CONTRACT | opus | Do the spec hunks, the option row and the owner's comment say exactly what the code does, and is the abi ritual whole (asks 1, abi)? | caller-facing contract; rulings; the one quote-checking lens | complete, 3 |
| SHAPE | opus | Is the walk-loop form of wrap_shape_check.py red on every edit that removes or folds the bound from OUR text, and on nothing else (asks 2, 7)? Includes a per-clause mutation harness. | check adequacy, hard gate; R-9 | complete, 5 |
| ROWS | opus | Does each added, re-aimed, re-anchored or dropped row plant its defect and reach a detector, and does the lint's PLACE CLAUSE rule go red on the feared order (asks 3, 5)? Owns the plants. | sabotage rows moved (>5) → opus | complete, 4 |
| IDENT | opus | Are unit A's "no emitted byte moves" and B0's re-base what they claim (ask 4, B0 resolutions and the merge-defect class)? | identity claim; merge | complete, 3 |
| HOUSE | sonnet | Does the plain C follow the house rules, and does every test runner added or changed use the cores? Adds the two standing questions. | plain C; the owner's parallelism item | complete, 6 |
| VERIFY | sonnet | Re-run every CONFIRMED finding that would change code or a check | — | complete, 8 items HOLD |

Six critics, one more than the skill's 2-5, because main named seven asks across three units (process.md).

## What the coordinator ran (setup, `jobs/`)

- Built the review worktree, BASE, b0 and unitA trees (gcc-16, about 25 s each).
- Built row plants S6075, S5992, S5990, S5990_at_A, and coordinator plants V1 to V4:
  - V1: the pair stands BEFORE the block.
  - V2: the PLACE CLAUSE is dropped.
  - V3: the one-arm copies the gcc arm.
  - V4: the bound is written from d in wf_loop_define only.
- Ran `wrap_shape_check.py --form walk-loop --every 1` (all four targets) on each tree. Failed-check counts:

| tree | failed | note |
|---|---|---|
| subject | 0 | 51 passed |
| S6075 | 375 | |
| S5992 | 367 | |
| S5990 | 1152 | |
| V1 | 120 | |
| V2 | 24 | |
| V3 | 24 | |
| V4 | 85 | also an ASan heap-buffer-overflow at `\d{8}` |

  V3 under ASan at armv8-a: 163,003 cases, differ 0 (answer-neutral, as expected).
- Also green: `cloud_population.sh`, `m6read_check_sab_anchors.py` and `check_sab_reach_arms.py --selftest`, all at the subject.
- `run_simd_floor.sh --every 1` on V1 and V2: stopped, see "Job stopped" below. ROWS ran the lint's reader alone over
  V1's text at 12 cells, and it is red.

## Findings, with PROPOSED dispositions

### FIX-NOW

- **ROWS-3 — S5892's REACH is UNREACHED on the clean subject.** Found by ROWS; VERIFY HOLDS.
  - `S5892_wv_pair_names_undefined_macro.sh` REACHes `\d{8}` at `-fmemfn-simd=armv8-a` and requires exactly one `^#undef`.
    The PLACE CLAUSE adds `#undef RX_MF1_WL`.
  - The subject prints EXTRA-PAIR, the same as the plant. unitA, b0 and base print ONE-PAIR.
  - It is the only row of the 44 on the touched files, and of the 48 `-fmemfn-simd` REACHes, that is unreached. Its anchor
    is unchanged, which is why the subject's row re-run never met it.
  - Fix: count `^#undef RX_MF[0-9]*_WV$`, then REACH_ONLY=1 on the subject and the plant. Class: a REACH that counts a line
    kind the change adds (1 other `grep -c "^#undef` site, S1720, unrelated).
  - Reason: mech reds as UNREACHED from this subject on.
- **SHAPE-1 — the bound written from d in every WL arm is caught only by the undo clause, and no control reaches that
  clause.** Found by SHAPE; VERIFY HOLDS; coordinator plant V4 is red (85), and ASan sees it.
  - This is the mend's own fear class (d for w).
  - Fix: a control that edits the bound in every WL arm at a w > d = 0 witness and asserts the red comes from the undo line.
- **SHAPE-2 + SHAPE-3 — the walk-loop controls run at the portable layout only.** Found by SHAPE; VERIFY HOLDS; V2 and V3
  are red (24 each) through the clauses the controls never reach.
  - At a vector level, the one-arm byte-copy clause and the "pair dropped" clause guard the LIVE loop. Each can be deleted
    with subject, S6075 and every control green. Only the out-of-tree V2 and V3 kill them.
  - R-9's vector-layout reading has no in-tree control.
  - Fix: run the controls at one vector target too, and add "pair dropped" and "one-arm not the #else copy" (both red)
    beside (ii).
- **SHAPE-4 — control (iii) is red through the undo, not through the clause R-9 (iii) asked for.** Found by SHAPE;
  VERIFY HOLDS. The clause can be deleted with the control still red, and a control placed after the use still reads red.
  Fix: plant the redefinition in both texts.
- **SHAPE-5 — "bound folded" and "witness lost its class" are asserted by nothing.** Found by SHAPE; VERIFY HOLDS.
  S6075's SAB_EXPECT reads the suite's rc, so the row's and §6.2's "reads 'bound folded'" is unchecked. Fix: a control that
  asserts the named line on the S6075-shaped text, or drop the claim from the row.
- **ROWS-4 — simd_floor_check's WL-pair admission (3) ("the site's walk pair") can be deleted with nothing red.** Found by
  ROWS; VERIFY HOLDS. R-8 (a)'s control is real: deleting admission (2) turns it "NOT rejected". Fix: one more WL_PLANTS row
  (rename the site's WV stem in the ON text).
- **ROWS-2 — compiler_agnostic_check's READERS clause misses a `#define` wrapper and a function-pointer row.** Found by
  ROWS; VERIFY HOLDS.
  - It counts only `kit_compiler_block(`, and it skips every `#define` line that names the writer. §4.1 says "found by
    grep of the writer's name", including "a row array".
  - Fix: count every code mention of the name, skipping only its definition and prototype, and add the two controls.
- **CONTRACT-1 — the owner's comment's "up to 1.27 times today's cycles on natural text", citing
  `r67time_result/cells.tsv`.** Found by CONTRACT; VERIFY HOLDS.
  - The cited file's natural-text maximum is 1.53 (g0075 log; 14 natural cells above 1.27 by VERIFY's count, 20 by
    CONTRACT's; the max and the point agree).
  - 1.27 is the maximum over r69why's 13 loser cells (cause.md RESULTS, the night column).
  - Fix: cite cause.md's night column, or say "on the 13 cells at one and two compares". Make the same edit in tuning §2.67¶2.
  - walk_bound.md §6.1 has the same text (the build copied ruled text), so the manager rules whether the design note
    follows.
- **CONTRACT-3 — §6.5's "a later compiler owes a timing" is in none of the three places §6.5 names.** Found by CONTRACT;
  confirmed by the coordinator's grep.
  - The places are the comment, the check header and tuning §2.67¶2. Every owed-timing sentence triggers only on a change
    to OUR text.
  - §6.1's own text also lacks it, so the design is inconsistent with itself.
  - Fix: add the clause in the three places, or rule §6.5's clause out. This is main's ask 1's LIMIT.
- **CONTRACT-2 — tuning §2.67¶3's "649 to 718 bytes ... grows with the chosen position's byte set only" is the census's
  range, not the cost.** Found by CONTRACT; VERIFY HOLDS.
  - `[a-z][QXZ][a-z][a-z]` (the check's own witness) costs 723 bytes, and `[a-z][QXZ_][a-z][a-z]` costs 744.
  - The d > 0 LIM and RAISE add bytes that do not depend on the byte set.
  - Fix: say it is the census range and give the rule, or widen the bound.
- **EMIT-1 — the R-8 (b) answer leg (`vecans/`) cannot see a read past the subject, and its oracle is pcrec.** Found by
  EMIT; confirmed by reading `drv.c`.
  - Its subjects are one 128-byte stack buffer for every length, with no sanitizer.
  - Every `vec` cell runs the one-arm `#else` line. The mended gcc arm runs only on the `off` side of the 8 gcc-16 cells.
  - EMIT's own 194 ASan + libpcre2 cells (0 differ) settle the Mac answers.
  - Fix before the OWED Linux x86 run uses it: exact-size heap subjects, ASan, a libpcre2 leg, and a charter line naming
    the arm each cell runs.
- **EMIT-2 — the x86 OWED command is written two ways** (run.sh header vs vecans_mac.txt), and neither names OUT's place.
  Found by EMIT; confirmed by reading. Fix: one command.
- **ROWS-1 — `tests/memfn/timing/CLAUDE.md` still names plant p94,** which unit B deleted from r67_census.py. Found by ROWS;
  confirmed by the coordinator's grep. Trivial.
- **IDENT-3 — `tests/axes/memfn_arm.py` cites `tuning.md §2.66` for walk-loop.** That number is R-72's section after B0's
  resolution, and walk-loop's section is now §2.67. Found by IDENT; confirmed by the coordinator's grep. Trivial.

### DOC

- **IDENT-1 — unit A's leg 3 reaches no one-arm call** (no NULL `gnu_arm` caller exists at A). Its floor sums
  block + one-arm, so it cannot fail on the one-arm branch. That branch first runs in unit B, whose evidence covers it
  (simd_floor_check's WL pair, placesweep). Found by IDENT; confirmed by quote (cblock_identity.txt `onearm_WL: 0` on
  both sides). Proposed DOC: say so in cblock_identity.txt and §4.1 (leg 3's sentence cannot hold in §12's order). The
  proof's claim, that no byte moves at A, stands.
- **IDENT-2 — the committed PROOF section is not the script's verbatim output.** Found by IDENT; VERIFY HOLDS.
  - The section lacks the unconditional `control-shape:` line. On a re-run that line reads "are NOT the cond-rows", which
    is expected on an identity run, but the record trimmed it.
  - "NO normalisation" omits the stderr temp-dir rewrite.
  - The control's red is over-determined: the plant breaks the count regex, so its exit code does not show that the byte
    compare discriminates. Only the printed `ARE exactly` line shows that.
  - Proposed DOC: the record quotes the script verbatim and names the rewrite. Making the control gate `dset == condset`
    is NOTED (a one-time proof).
- **HOUSE-3 — the PLACE CLAUSE depends on slot order** (wv_define before wf_loop_define on the same rc), with no comment at
  the slot sequence. A fused path never runs wv_define. Found by HOUSE; sound today: rc is zeroed per site (EMIT and HOUSE
  agree). Proposed DOC: one comment at wf_find_define's slot sequence.

### NOTED

- **EMIT-3 — inlining flips at the former bit-test sites** (`(?:[.!?])`, `[^ac]`, gcc-16 arm64 -O2). rx__search is
  inlined into both callers, +7 % asm. VERIFY HOLDS (direction and tail calls; absolute line counts differ). The cause is
  R-2 item 1's ruled chain, not the bound. A size fact for units P and T: read gcc 15.2 for the same flip.
- **HOUSE-1 — kit_compiler_block returns -1 with no kit_fail** when the sink lacks vprintf. This is unreachable (every
  caller's sink passed kit_sink_ok or kit_out first; IDENT agrees). Optional: drop the check, or take `art` and fail loudly.
- **HOUSE-2 — sibling of a family.** kit_compiler_block, kit_level_block, the two protected-form notes and the per-form
  checker tables are the family that [PROTECTED-FORMS] already files (its trigger is the third protected loop; D77). Ask:
  name the new WITNESSES deny/macro columns and FORM_WRITERS in the row's refs.
- **HOUSE-5 — runner `--jobs` defaults are 4, not the cores.** wrap_shape_check and simd_floor_check have had this default
  since before this subject (main's). New here: stoppath.py's hard-coded `ThreadPoolExecutor(4)`, a one-time listing.
  Proposed NOTED, and a PLAN row for the pre-existing defaults if the manager wants one.
- **HOUSE-6 — vecans/run.sh is serial** over independent (witness, leg) cells, up to 8x on the box. It is evidence tooling,
  not make, but the OWED Linux run uses it (16 cells). It folds into EMIT-1's fix if that lane touches run.sh.

### REJECTED

- **HOUSE-4 — move the owner's comment above the function.** walk_bound.md §2.3 and §6.1 place it "directly above the LIM
  and stop-path lines". The request says "a comment at the loop". The placement is ruled, and it puts the note at the
  lines a folding edit would touch.

## Main's seven asks, answered

1. **The owner's comment.** It matches §6.1 word for word (a token diff; only the section number is filled in). The
   owner's quote equals the request's byte for byte.
   - Every cited path resolves, except `r69time_result/README.md`, which is staged (unit T writes it).
   - It says what breaks without the branch: 0.15 to 1.84 more wrong guesses a stop on Zen 4. This figure matches
     cause.md.
   - The LIMIT it states, that the check reads our text and not what a later compiler does, is carried word for word in
     the check header.
   - Open: CONTRACT-1 (the 1.27 citation) and CONTRACT-3 (the later-compiler timing clause).
2. **The shape check red on S6075, a HARD gate.** Red at all four targets: 375 failed at `--every 1`, with 32 witness
   "bound folded" lines. Subject green, 51/0. Gaps in its controls: SHAPE-1 and SHAPE-5.
3. **The S-row anchors in pffind.c, window_find.c and kit_kb.c.** All 44 rows anchor 1 of 1. REACH discriminates on S6075
   (all three lines flip), S5992 (d = 0, plus ASan at d = 1 and 2), S5990 (both forms, at A and at the tip) and R-67's
   riders. Exception: S5892 (ROWS-3). The PLACE CLAUSE lines have no row; V1, V2 and V3 show the shape check catches them.
4. **Unit A's byte-identity proof.** Re-run: 3,870/3,870 equal, with counts equal to the record. The population is the
   design's. The C diff holds by reading (kb_vput, kb_sink, the moved newline, error paths unreachable under pcrec).
   The FI-15 riding rows' anchors and REACH are reported. Caveats: IDENT-1 and IDENT-2.
5. **The simd_floor lint's PLACE CLAUSE rule and its planted control.** The control is a real reach: red as built, and
   it turns "NOT rejected" when admission (2) is deleted. V1's text is red through the reader. Gap: ROWS-4.
6. **One artifact per vector level RUN for answers.** EMIT ran 194 cells, 0 differ, 0 ASan:
   - armv8-a: gcc-16 and clang.
   - x86-64 and x86-64-v3: clang under Rosetta, DIRECTIONAL.
   - The x86 gcc cells are OWED.
   The lane's own leg is weaker than the ruling's intent (EMIT-1, EMIT-2).
7. **wrap_shape_check's R-9 rewrite.** The WV-in-force reading holds for the PLACE CLAUSE layout and at the use. Controls
   (i) to (iii) and the six kept controls are red as required. Gaps: SHAPE-3 (portable only) and SHAPE-4 ((iii) is red
   through the undo).

**Parallelism.** Serial and parallel output are identical (`--jobs 1` vs `--jobs 6`). A worker killed with -9 makes the
run fail in 7 s and names the unit. Defaults: HOUSE-5 and HOUSE-6.

**The abi ritual.** Every reader of the number (emit_dfa.c, run_codegen_tests.sh, match_api guard sample, stamp table,
§6¶17, S693, abi_changelog, the new §2.67¶5) moved to 126 in `2449bb2f3` and in no other commit. The recursion identity
pins (FILEPIN/ABASEPIN, still at 124) are R-6's OWED Linux-sha pins. This round could not see whether the OWED line names
the exact command, because that line lives only in the denied report.

**B0.** The 17 conflicted files' resolutions are correct toward main (U3, R-72), with R-67's intent kept and the pin
arithmetic carried. The leftover is IDENT-3.

**The merge-defect class** (the later `--memfn=` wins). It is latent only: every argv builder on the branch appends one
fixed `--memfn=` to flags that hold none today. `memfn_one` exists only in wrap_shape_check. The general home is
u2time_lib.compile_c / emit_sweep.opt_argv, which is NOTED.

## PROBED-AND-HELD (summary; counts in each critic's file)

- **PLACE CLAUSE text (EMIT):** 384 compiles, 16 patterns x 12 flag sets x 2 trees. The pair appears in 65/65 WL +
  vector-WV cells, in 0 of 53 WL cells without a vector WV, and in 0 of 3 vector cells without WL. Each define is a byte
  copy, directly after `#endif`.
  - The 74 non-WL artifacts move only the abi.
  - R-7 holds.
  - wv_on is per-site state (rc zeroed per site).
  - No multi-window-site artifact was found, so that clause stays unwitnessed, as r415 F3 noted.
- **Answers (EMIT):** 194 cells, 0 differ; controls red (LIM + 1, bound `c + 6`). Minimum witness length N = 0.
- **Deny restores BASE (CONTRACT):** bytes equal except the two abi sites. The registry floor is 27, the row's doc string
  names no compiler, and the spec hunks match the probes.
- **Shape check (SHAPE):** 44 mutants x 3 trees; 16 killed; survivors held with reasons.
- **Rows (ROWS):** S5992 plants its reason at d = 1 and 2 (ASan). The S5994/S5998 drop leaves no stale reader except ROWS-1.
- **compiler_agnostic_check:** 12/0, every in-script control red.
- **Unit A proof (IDENT):** re-run 3,870/0. emit_sweep found 0 movers at A.

## By-id completeness

| id | lens(es) | verified | proposed |
|---|---|---|---|
| ROWS-3 | ROWS | VERIFY HOLDS | FIX-NOW |
| SHAPE-1 | SHAPE | VERIFY HOLDS; V4 | FIX-NOW |
| SHAPE-2 | SHAPE | VERIFY HOLDS; V3 | FIX-NOW (with 3) |
| SHAPE-3 | SHAPE (ROWS saw V2's net too) | VERIFY HOLDS; V2 | FIX-NOW |
| SHAPE-4 | SHAPE | VERIFY HOLDS | FIX-NOW |
| SHAPE-5 | SHAPE | VERIFY HOLDS | FIX-NOW |
| ROWS-4 | ROWS | VERIFY HOLDS | FIX-NOW |
| ROWS-2 | ROWS | VERIFY HOLDS | FIX-NOW |
| CONTRACT-1 | CONTRACT | VERIFY HOLDS (count 14 vs 20) | FIX-NOW |
| CONTRACT-3 | CONTRACT | coordinator grep | FIX-NOW |
| CONTRACT-2 | CONTRACT | VERIFY HOLDS | FIX-NOW |
| EMIT-1 | EMIT | reading | FIX-NOW |
| EMIT-2 | EMIT | reading | FIX-NOW |
| ROWS-1 | ROWS | coordinator grep | FIX-NOW |
| IDENT-3 | IDENT | coordinator grep | FIX-NOW |
| IDENT-1 | IDENT | quote | DOC |
| IDENT-2 | IDENT | VERIFY HOLDS | DOC (+ NOTED gate) |
| HOUSE-3 | HOUSE (EMIT held the state) | reading | DOC |
| EMIT-3 | EMIT | VERIFY HOLDS (direction) | NOTED |
| HOUSE-1 | HOUSE (IDENT: unreachable) | reading | NOTED |
| HOUSE-2 | HOUSE | — | NOTED |
| HOUSE-5 | HOUSE | coordinator grep (defaults predate the subject) | NOTED |
| HOUSE-6 | HOUSE | reading | NOTED |
| HOUSE-4 | HOUSE | against §2.3/§6.1 | REJECTED |

## Freeze

- There is no freeze drift. origin/main is still `c51bc6c0a`, decisions.md and plan.md are unchanged since the freeze,
  and the rulings file is still at `7c6f015da`.
- FREEZE NOTE: the rulings file has no R-4 (it goes from R-3 to R-5).
- Local `main` (`feb75f7a4`) is behind origin/main. The round used origin/main.

## Job stopped (no verdict pending)

The coordinator stopped its whole `run_simd_floor.sh --every 1` on plants V1 and V2 at 08:55, before either had a
verdict (it ran 23 min on V1 with no result, and V2 would have taken about as long again). It was stopped with
`scripts/safekill` and the Mac suite lock was released.

The run would have added nothing: the runner sums its checkers' failures, and its walk-loop checker already fails on
V1 (120) and V2 (24), so the simdfloor suite is red on both. The lint's reader alone is red on V1 (ROWS). No verdict is
pending.

## Lessons for the guide (proposed)

- **A change that ADDS a line kind** (here a second `#undef`) can break a REACH anchored elsewhere, with an unchanged
  anchor. Rule: a subject that adds emitted line kinds runs REACH_ONLY=1 over EVERY row whose REACH greps that line kind
  at the touched level, not only its own rows. Check for the round: `git grep 'grep -c "^#undef'` in tests/mech (ROWS-3).
- **Mutation harnesses on the hard gate found five control gaps** in a check that was red on its planted row. Lesson
  (r56's, re-learned): a hard gate ships with a per-clause mutation table, and each surviving clause gets a control at the
  layout it guards (vector targets included), not only at the portable one (SHAPE-1..5).
- **An answer leg whose subjects sit in one larger buffer** cannot see the read-past-the-end class it exists for. Rule:
  answer legs use exact-size heap subjects under ASan (EMIT-1).
