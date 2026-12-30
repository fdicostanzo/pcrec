# r426 memfn-walkloop-code: code review of R-67 unit U1 (DRAFT, coordinator crit-memfn-walkloop-code, 2026-12-30)

## Subject (frozen)
- Branch lane/memfn-r67. CODE tip `fefe435e8` (the night job's N_SHA, the timed code); branch tip `4c57fae73` (test-side
  edits only: simd_floor_check.py, run_recursion_identity.sh, cli.md, CLAUDE.md, and the job's N_SHA line).
- BASE `a8c7020f0` (the lane's merge-base with origin/main). Review tree `worktrees/crit-memfn-walkloop-code` at
  fefe435e8. BASE was a `git archive` in the round dir. Both were built with gcc-16, clean.
- Design: docs/design/memfn/walk_loop.md rev 2(.1). Rulings: worktrees/r67design/docs/dev/lanes/r67design_rulings.md
  (R-1..R-11, R-D252, R-D252b). Reviews: r425 and its re-check addendum.
- FREEZE NOTES:
  - origin/main was `a75e7dc30` at the freeze, 19 commits past a8c7020f0. BASE stays a8c7020f0, the lane's merge-base.
  - The night job's copy at fefe435e8 carries `N_SHA=47fad13cc`, the design commit, which has no loop slot. Only
    4c57fae73's copy names fefe435e8, so the job must be queued from 4c57fae73 or later. Its census would also catch the
    wrong copy: every stratum-c row would print FINDING "N has no _WL(".

## Lenses as run
| lens | model | question | why |
|---|---|---|---|
| soundness + emitted-vs-replaced (`loop`) | opus | Does the loop slot change any match, or read outside the subject, at any site `loop_walk_holds` admits, including shapes the 605-row population never reached? (a) the gcc arm against today's loop; (b) the predicate against §3/§2.2 | One critic per R-67's process. The answer level is the gate for tonight's timing |
| coordinator jobs (no critic) | - | Identity sweep (deny = BASE; clang tokens and machine code); D252 check and its controls; plants S5990-S5999 plus V1 (REACH clean vs plant, each detector); mixed-set pins under both compilers; the night job's four conditions; spec hunks | Mechanical checks the brief listed. Coordinator jobs freed the one critic for answers |

## Coordinator evidence (re-runnable from the round dir)
- **Identity sweep** (`.coord/ident.py`, `ident.tsv`). It covers u2time_pop.tsv's 606 rows, BASE pcrec against SUBJECT
  pcrec:
  - `--memfn=no-walk-loop` is byte-identical to BASE's default, .c and .h, at 606 of 606 rows.
  - The 241 rows with no `_WL(` are byte-identical to BASE (nulls unmoved).
  - At the 365 WL rows:
    - clang `-E -P` tokens equal BASE on arm64 and x86 (`-target x86_64-apple-macos`), 365 of 365.
    - clang machine code (objdump, addresses cut) equals BASE at -O2 and -O3, arm64 and x86, 365 of 365 in each of the four cells.
    - gcc-16 -O2 machine code moved, 365 of 365.
  - 91 of the 365 texts carry the bit test, the population count R-9 asks to keep.
- **D252 check** at SUBJECT: 8 passed, 0 failed. All four in-script controls are red: (a) 1, (b) 1, (c) 1, (d) 3.
- **Plants** (`plants/<ID>/tree`). Each is a SUBJECT archive with SUBJECT's build seeded, the binaries deleted and every
  declared edit applied at its exact SAB_COUNT. All 11 built rc 0 with gcc-16, and the 10 rows built warning-clean.
  Per-plant results are in `plantruns/` and in the table under CHECK.
- **Mixed-set pins** `tests/memfn/walkloop_mixed.rxt`: verify_rxt.py ALL CHECKS PASSED (python re). Harness runs are
  under CHECK.

## Findings (PROPOSED dispositions)

### LOOP-1 (critic `loop`; verified by the coordinator) — CONFIRMED, severity latent UB + doc; touches the TIMED TEXT if fixed
- At a site with RAISE (a core offset < 0, e.g. a leading `\b`), the statement writes `if (C < 1) C = 1;` and then the WL
  use. The gcc arm then forms `P = S + C`. With N < |clo| (an empty subject at search_from 0) that pointer is S + N + 1,
  past one-past-the-end: undefined under C11 6.5.6p8.
- The cause: `loop_walk_holds` (memfn/src/window_ren.c:518) admits `clo < 0`; it tests only `chi >= 0` and the stop's
  d >= 0. walk_loop.md §2.2 ("C <= N at entry ... so `S + C` is at most `S + N`") and the header at
  window_find.c:249-250 ("no pointer outside [S, S + N] is formed") are false at these sites.
- No byte is read (`P < L` fails at once), and no answer moved: the critic ran 31,588 guard-page subjects over every
  arm, with 0 mismatches.
- REACH: the u2time population has 0 RAISE sites, which is why the census never saw this. Main's FROZEN LIST has three,
  all judged: g0008 `\b[\xc7-\xff][A-Z]` (c1), g0026 `\b([\xc5-\xff]{3})\b` (c1) and g0040 `\b([\x10-\x15]{3})\b` (c2).
  The coordinator compiled all 190 rows at fefe435e8: 120 c rows hold `_WL(`, 3 of them with RAISE. The 70 nulls
  hold none.
- Fix options:
  - (i) Clamp the gcc arm's start where RAISE is written. This moves the 3 rows' text.
  - (ii) Have the predicate require `clo >= 0`. The 3 judged rows then go back to today's text, so 3 of 120 sit at
    1.00 by construction.
  - (iii) Rule it doc-only and accept the pointer.
- **PROPOSED: FIX-NOW (i), at RAISE sites only**, with §2.2 and the header comment corrected and a RAISE witness added
  to the shape check and the census. The manager was messaged at once. The R-8 gate applies: the run waits for the
  ruling, or runs and is VOIDed by the fix.

### LOOP-2 (critic `loop`) — CONFIRMED, doc
§2.4's last sentence says the kit fails the define when WT's body holds a newline or `#`, "as for WV". No such scan
exists in either `wf_loop_define` or `wf_fn_define`. Today it holds by construction: the writers emit no newline, and
runcmp literals go through `pcrec_sb_ctext`, which escapes `\n`. **PROPOSED: DOC** (strike the sentence). The
alternative is PLAN: one shared body scan for both defines, at the first writer that could emit a newline.

### SPEC-1 (coordinator) — CONFIRMED, doc (contract; D80)
the tuning spec's new walk-loop section (2.66 paragraph 1, on lane/memfn-r67) states rev 2's WRONG bit-test candidacy, the one R-9 replaced: "the bytes they compare
with lie within 64 values of each other". The `registry.md` §6 walk-loop row says the same: "three or four compares
whose bytes lie within 64 values". The code (`wl_bits`) and walk_loop.md rev 2.1 use MEMBERS or NON-MEMBERS within 64,
so the contract contradicts the code at exactly the mixed sets R-11 pinned. The same stale words stand in two more
places: the tests/memfn/wrap_shape_check.py module docstring (:57-59, "the compared constants within 63 of each other";
its code is right) and S5998's header ("constants within 63"). **PROPOSED: FIX-NOW** (text only; no timed byte).

### JOB-1 (coordinator) — CONFIRMED, measurement record (R-8 condition 1)
The night job's manifest hashes `find O O2 N -name '*.c'` (r67time_job.sh, step manifest). But pcrec writes `ID.h`
beside every `ID.c`, the .c includes it (`#include "t.h"`), and the timed `.so` is built with `-I $OUT/c/$ARM`. So a
generated text that is compiled into the timed object is not in the manifest. A later fix that moved only the header
(an abi or interface change) would not VOID the verdict. The headers are equal O vs N today (checked at `\b(\d{4})\b`).
**PROPOSED: FIX-NOW in the job script before the run** (`-name '*.[ch]'`). This touches no timed text. The other
three conditions hold as written:
- (1) commits recorded: N and O HEADs on the `R67TIME TIMES` line and in verdict.txt.
- (3) `boxqueue: not-before` is the next 01:00, or today's 01:00 when run between 00:00 and 00:59. The equal-matches
  check is inside the run: verdict3.py prints `VERDICT FAILS both` on a match-hash difference between arms.
- The rule and list sha256s are checked in --dry-run AND in the run (STOP on a mismatch). The fetched list hashed to
  55bfaab9.., as frozen.
- NOTE: the job must be queued from 4c57fae73's copy (see FREEZE NOTES).

### CHECK-1 (coordinator) — CONFIRMED, check (a stale REACH)
S5899 was re-anchored to `_W[VLT][(]`, but its SAB_REACH still greps `"^WALKMACRO=.*_WV\[(\]"`. On the clean tree it
prints `0` against SAB_REACH_EXPECT `1`, so mech reads the row as UNREACHED. Repro: `grep -c "^WALKMACRO=.*_WV\[(\]"
tests/codegen/run_facts_checks.sh` gives 0 at fefe435e8. **PROPOSED: FIX-NOW** (one line: `_W\[VLT\]\[(\]`).

### CHECK-2 (coordinator) — CONFIRMED, check (r144 GATE-1 shape)
S5999's REACH prints `LOOP-HOLDS DEFAULT-WL` on the plant and on the clean tree alike, so it cannot tell the plant
from the clean tree. The other nine rows' REACH prints its expectation on the clean tree only (table below).
**PROPOSED: FIX-NOW (small)**: grep the row's own BEFORE line (`const unsigned k = kit_set_cmps(w->set[w->stop_ix]);`),
which the plant replaces.

### CHECK-3 (coordinator) — CONFIRMED by plant, check gap (the D252 check R-68 reuses)
- (b)'s MACROS misses clang's own identifying macros. A planted `#ifdef __llvm__` or
  `#if defined(__apple_build_version__)` in a kit predicate gives 0 problems (`v/d252probe.py`). `__GNUC_MINOR__` is
  caught.
- (a) reads only `static const` brace arrays in `memfn/src/*.c`. A non-static `const T x[] = {..}` and an array in a
  kit `.h` are unread (0 problems on a planted `"gcc"` field). No row is lost today: the one non-static table,
  levels.c `mf_formlv`, takes its rows from formlevels.def, which (a) reads whole. window.h's `use_nothing` holds no
  text.
- **PROPOSED: PLAN** (add `__llvm__`, `__apple_build_version__`, `__INTEL_LLVM_COMPILER`; widen the array regex as
  r211/r213 taught), due at R-68, which reuses the check.

### RULING-1 (coordinator) — design, ruling compliance
R-9 says "the shape check uses the SAME definition, from one shared predicate, never a copy". wrap_shape_check.py
instead RE-IMPLEMENTS the candidacy in Python (members first, then non-members, span <= 63, compares >= 3 read from
the WV text). Design §9 requires exactly that independence ("recomputed by the check ... never read from the kit"),
and it is the stronger control: V1 below shows it red where the kit's writer went wrong. The two definitions agree
(the identity sweep found 91 candidates; the shape check passes at --every 200 and at every witness). **PROPOSED:
NOTED**, with the kit manager to confirm that R-9 meant one DEFINITION, not one code path.

### PLACE-1 (coordinator) — NOTED
The WL pair's place clause and main's byte-copy condition (R-2(3)) are U3's lint (design §4; the prototype
u3place.py, its 51-of-51 controls in r67rev2_evidence). U1 writes no WL pair and ships no place lint. The only U1
code on that path is the `_W[VLT]` facts exemption, which is general (RECHECK-2's PLAN row carries u3place's regex).
Nothing to review in U1. The clause is due at U3's landing.

## Sabotage rows (coordinator plants; REACH on the CLEAN tree as mech runs it, and on the plant)
| row | REACH clean / plant | net run | verdict |
|---|---|---|---|
| S5990 | WL-CONDITION / NO-WL-CONDITION | wrap_shape walk-loop --every 200: 40 FAIL (`not one use per defined site`) | red |
| S5991 | WL-HINT / NO- | 21 FAIL (`the gcc arm is not the design's literal`) | red |
| S5992 | WL-LIMIT / NO- | 21 FAIL (literal) | red |
| S5993 | WL-STOP-AT-D / NO- | 8 FAIL (the d = 2 witness) | red |
| S5994 | WL-BITTEST / NO- | 16 FAIL (the bit-test witness) | red |
| S5995 | FIVE-NO-WL FIVE-WALKS / FIVE-HAS-WL | 4 FAIL (the null `[jkxzq][a-z]` at every target) | red |
| S5996 | DENY-HONOURED DEFAULT-WL / DENY-IGNORED | 40 FAIL (`moves=False calls=1`) | red |
| S5997 | WL-USE-IN-STATEMENT / NO- | wrap 40 FAIL; harness tests/ucp CC=gcc-16: 353 cases failed (`stray '#' in program`) | red |
| S5998 | WL-BITTEST / NO- | 16 FAIL (literal) | red |
| S5999 | LOOP-HOLDS DEFAULT-WL / the same (CHECK-2) | compiler_agnostic_check: `FAIL: (b) memfn/src/window_ren.c:516: the compiler macro __GNUC__` | red |
| V1 (coordinator's: rev 2's wrap, the mask clipped to 64 values) | - | wrap 16 FAIL; walkloop_mixed.rxt under gcc-16: 8 of 26 cases failed; under clang 0 (the #else arm) | red under gcc only |

The controls were green: the unplanted SUBJECT's wrap_shape walk-loop gave `checks passed: 30, failed: 0`, and the
D252 check gave 8/0. NOTE: on the Mac the harness defaults to clang, so the mixed-set pins test the gcc arm only
under `CC=gcc-16` (design §11's "make test (CC=gcc-16)"). Linux CI compiles with gcc.

## PROBED-AND-HELD
- **Critic `loop`:**
  - 118 witness artifacts, 103 of them admitted, and 31,588 subjects of length 0-257 run at every start position.
  - 356,273 expected matches. 0 mismatches against python re and against BASE, over 5 arms (gcc own, clang own, both
    forced, x86 clang) and both guard modes. 0 faults.
  - The bit-test edges: span 63 and 64, LO 0, byte 255, negated sets.
  - d up to 4, N < w, every `--list-cpu-targets` row, `-e utf8`, case-insensitive sets.
  - The predicate read against §3/§2.2: the stop is always core, no test writer assigns C, and the stream is C++ only.
  - Unreached: a run compare inside WT, and two walk sites in one artifact.
- **Coordinator:**
  - The identity sweep: 606 rows; the deny equals BASE at all 606; clang tokens and machine code equal BASE at all 365
    WL rows in 4 cells; gcc moved 365.
  - The D252 check is green, with all 4 controls red.
  - The 10 rows are red through their plant, and 9 of the 10 REACH lines distinguish the plant.
  - The mixed-set pins are oracle-verified, and red under the rev-2 wrap plant with gcc.
  - All 190 frozen rows compile at fefe435e8: 120 with WL, the 70 nulls without.

## Which lens caught what
`loop`: LOOP-1 and LOOP-2. Coordinator: the frozen-list reach of LOOP-1, SPEC-1, JOB-1, CHECK-1/2/3, RULING-1 and
PLACE-1.

## Lessons for the guide
1. A predicate admits a shape (RAISE) that the review POPULATION lacks but the TIMED LIST holds. Census the TIMED list
   for every predicate clause, not only the design's population (here 0 of 606 against 3 of 120).
2. A manifest of "the texts timed" has to follow the compile's include path, not a file-name glob.
3. A re-anchored sabotage row needs its REACH re-run as well as its BEFORE text (S5899).

## FREEZE DRIFT (at hand-back, 15:1x)
- origin/main moved a75e7dc30 -> d00a26dea, adding D253 (finisher-table, not R-67's) and two R-68 entries in
  memfn/docs/requests.md. One of them: "(b): the row at 3 to 5 written compares ACCEPTED ... R-67 writes no compare
  walk at 6 and more". It does not reopen any R-67 finding, but R-68's 3-5 band overlaps R-67's 1-4 band at 3-4
  compares. R-68's design owns that seam (the loop slot versus its form at those sites); it is noted here, not judged.
- lane/memfn-r67 is still 4c57fae73.

## Findings that interact with LOOP-1's ruled fix (manager: fix (i), general, a clamped start wherever C can exceed N)
- **JOB-1 / the timed commit.** The fix moves timed bytes at RAISE sites, which include g0008, g0026 and g0040.
  N_SHA in tests/memfn/timing/r67time_job.sh must move to the fix's commit, and the manifest fix (`*.[ch]`) should land
  in the same commit, so the first real run records the full manifest. The job is queued from the branch tip, which
  then carries the new N_SHA.
- **The shape check's literal.** `wl_gcc_arm` (wrap_shape_check.py) builds `P = S + C` itself, from the design text.
  The fix must re-derive it there from the same RAISE fact; a site-list copy is not acceptable, as in RULING-1. If the
  check is not re-derived, every RAISE mover reds `the gcc arm is not the design's literal`. A RAISE witness (for
  example `(?<=[a-c])[0-9]{2}` or `\b[\xc7-\xff][A-Z]`) should join walk-loop's WITNESSES, since the 606-row
  population has none.
- **S5992's anchor.** Its SAB_BEFORE is the line that writes `{ const unsigned char *P = S + C, *L = LIM; `
  (window_find.c, `kb_printf(&g, "{ const unsigned char *%s = %s + %s, ...`). If the fix edits that line, the row's
  SAB_COUNT match fails and the row needs re-anchoring. Its REACH (`*rx_mf1_l = rx_mf1_s + (rx_mf1_n > 7 ? ...); for`)
  should still match at `\d{8}` (no RAISE). Run `scripts/m6read_check_sab_anchors.py` on the fix.
- **A new sabotage row.** It should plant the clamp dropped at a RAISE site. Its net is a shape-check RAISE witness;
  answers cannot see it.
- **SPEC-1 and the design.** the tuning spec's walk-loop section (2.66, lane/memfn-r67) and walk_loop.md §2.2 (the "C <= N at entry" proof) are re-worded in the
  same change. SPEC-1's candidacy text can ride along.
- **The census (r67_census.py).** It needs RAISE rows in its population or its own witness list. The guard-page leg
  cannot see the fix, since no byte was ever read. The proof is the shape literal plus a pointer probe such as the
  critic's `PTR-OUT` check.
- **Unaffected:** CHECK-1, CHECK-2, CHECK-3, LOOP-2, PLACE-1. The identity and clang proofs need a re-run on the fix
  commit, because the `#else` arm must stay today's loop. The clamp belongs in the gcc arm only.

## RULINGS (kit manager, 2026-12-30)
- **LOOP-1:** FIX-NOW, in the GENERAL form (R-12 to the lane): the start is clamped into range wherever C can exceed N, derived from the RAISE fact, not a site list. Accepting the UB is REJECTED. Sabotage S6017 (main). Fix lane r67loop1; main relaxed its condition 2 for tonight (R-13).
- **SPEC-1, JOB-1, CHECK-1 and CHECK-2:** FIX-NOW in the same lane.
- **The job copy:** queue it from the fix tip, whose N_SHA is that tip.
- **The scope slip** (tests/harness/run.sh mktemp under /var/folders): reported to main; the harness is main's.
- **The process change:** for a subject that will be timed, census the frozen timed list at setup. ACCEPTED as a proposed skill change for main.

## ADDENDUM: the reviewer's read of the LOOP-1 fix (code 40810e1a3, tip 87f94fe98), 2026-12-30 ~18:10

The coordinator's verdict: no open item changes the timed text or the matches.
- **LOOP-1 HOLDS.** One predicate, `wf_raises` (ncore && clo < 0), drives RAISE, the F read and the gcc start `S + (C < N ? C : N)`, in the gcc arm only; the #else arm is untouched. Non-RAISE starts print the same `S + C` as before, and only g0008, g0026 and g0040 move.
- **No src/cli/lib/memfn/src change** between 40810e1a3 and 87f94fe98.
- **Identity, 606 rows:** the deny equals BASE 606/606, the 241 nulls are unmoved, clang tokens and machine code equal BASE in 4 cells 365/365, and gcc moves 365. D252 8/0 with its controls red.
- **The shape check** with the RAISE witness: 34/0, and 30/0 at 40810e1a3's own check.
- **SPEC-1 HOLDS** in the spec. PARTLY elsewhere: two stale comment phrases remain (the wrap_shape_check.py docstring and the S5998 header), no timed byte. Ruled: a follow-up, owed before R-67 lands on main.
- **JOB-1, CHECK-1 and CHECK-2 HOLD.** S5992's anchor matches once, and S6017 was added.
- **Not re-run by the reviewer:** S6017's mech and the guard-page answers on walkloop_raise.rxt; both are the lane's evidence.
