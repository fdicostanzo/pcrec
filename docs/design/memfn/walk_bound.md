# The window search's one loop for gcc, with its stop-path bound kept (R-69, the mend of R-67)

**Status: PROPOSED rev 1** (lane r69d, 2027-01-01, off main c51bc6c0a, abi 124). Design only: no kit source changed, no kit
built, nothing timed. Request: R-69 (`memfn/docs/requests.md`, its three sections, binding). Cause: lane r69why
(`docs/dev/lanes/r69why_report.md` and `r69why_evidence/cause.md` on `origin/lane/memfn-r69why` a0458d586; the kit's notice
"R-69 NEED 1 ... ANSWERED", `memfn/docs/responses.md` on lane/memfn-r64). Base design: R-67's `docs/design/memfn/walk_loop.md`
rev 2.2 on `lane/memfn-r67` (09465a29e; code 40810e1a3), which this note AMENDS and does not restate. Rulings: D249 (the build
go), D252 (one text, no compiler in a table), D155 addendum 1 (no `#if` in a function that does work; review r454 F1), D207,
D233, D77. Review: main's critic round r447 (to come). Marks: READ (from a text or machine code), MEASURED (a figure someone's
run recorded), DIRECTIONAL (a Mac hand probe, gcc-16 16.2 arm64; never a verdict), PROPOSED.

## 0. The design in one page

- **The loop (§2).** R-67's gcc arm of `<UP>_MF<h>_WL`, with two changes and nothing else: the pointer limit is the STOP BYTE's
  bound, `S + N` at d = 0 (`S + (N > d ? N - d : 0)` at d > 0), not the window's; and at each stop, directly after
  `C = (size_t)(P - S);`, the window's bound `if (!(C + w < N)) break;` is tested, in the same text the `#else` arm (today's
  loop) writes after its walk. That is r69why's checked program N.bnd (P5: today's misses on 13 of 13 cells) in the kit's
  general form. The `#else` arm does not change.
- **The bit test (§3).** Its place is a threshold T on the written compares (3, 4 or none), chosen by a frozen rule on a
  CALIBRATION draw of fresh bit-test candidates (draw A) and judged, with T fixed, on a disjoint VERDICT draw (draw B), both
  drawn at once from one frozen seed before any run. Never from R-67's 120 patterns. A lever row, `walk-loop-bits` (pair),
  gives the arms.
- **clang (§4).** Unmoved by construction (it reads the `#else` arm, today's tokens) and checked by a compile-only object
  check on R-72's model: clang's object of the default equals its object of the deny and of main's build, at -O2 and -O3,
  on every row timed and on R-67's 606-row census population. The `#if` stands at file scope only; the one compiler test
  string becomes one kit constant shared with R-72's walk.
- **Rows, abi, spec (§5).** `walk-loop` (deny; R-67's row, unchanged), `walk-loop-bits` (pair; new). The landing adds the
  macros WT and WL to the artifact: an abi event (`match_api.md` §6¶17), the number main assigns (125 is unit C's). New
  `tuning.md` section (§2.67 at this base), `registry.md` §6¶8a rows.
- **Protection (§6).** The owner's comment at the writer, a shape check red when the bound leaves the gcc arm or the limit
  becomes the window's, and S6075 planting exactly that tidy-up (R-67's first form, answer-identical). LIMIT: it reads our
  text, not what a later compiler does.
- **Timing (§7).** R-67's rule word for word (marks, null, placements, texts' kinds), on draw B, Linux box, gcc 15.2 -O2.
- **If it fails (§8).** The figures go back; the text stays on the lane; main takes an off-by-default form to the owner.

## 1. Goals, priority order, non-goals

1. **Answers equal** in every arm and form (R-67 §6's answer leg, re-run). Benefits every caller. Form: 0 differences.
2. **clang's machine code equal to today's** (R-69 DONE WHEN). Form: object equality, every row, -O2 and -O3 (§4).
3. **gcc keeps R-67's saving without the stop-path misses:** R-67's marks hold on draw B (§7). Benefits gcc callers of every
   window search that walks with 1 to 4 compares. Form: the three marks, unchanged.
4. **The bit test only where it earns its place:** T by the frozen rule on draw A (§3). Form: the rule's margin.
5. **The loop's shape survives edits:** the comment, the check, S6075 (§6). Form: S6075 DETECTED.
Conflicts: 1 over all; 2 over 3 (no clang move buys a gcc gain); 3 over 4 (the bit test is judged inside the mend, never
instead of it). **Non-goals:** anything for clang; the table walks and five-compare walks (R-67 §3, unchanged); the landmark
walk (R-70 to R-72's, untouched); any SIMD level; the 17 grouped patterns' temporary row (D257; their causes are grouprest's,
main's to re-read after this lands); a forced `walk-loop` arm (no timing asks for one: D77).

## P. Predictions (written BEFORE reading the kit's code, R-67's timing record, covchoice/grouprest, or any probe; read
## before them: the brief, R-69's ledger sections, r69why's report and notice)
- PR1 The mend is N.bnd's text in the gcc arm only: one loop bounded at s+n, the `c+K<n` test on the stop path before TEST.
- PR2 gcc 15.2 -O2 keeps that compare on the stop path for every row where the window reaches past the stop; risk: gcc
  re-derives the limit on some rows (checked by §4.3's fold census).
- PR3 clang's machine code equals today's on every row if the gcc arm sits behind R-72's `#if` with today's text in `#else`.
- PR4 On a fresh draw the bit test at 3 compares loses on natural text in more cells than it gains; at 4 roughly even.
- PR5 No abi bump for the mend itself (a text change inside an existing macro). [Corrected on reading, §5.3: WL and WT are
  NOT on main (R-67 never landed), so the landing adds macros: an abi event. The mend alone, over a landed WL, would not be.]
- PR6 On draw B the mend passes R-67's natural-text mean and tail marks; the likeliest failure is the bit test at 3.

## 2. The loop text (brief item 1)

### 2.1 As emitted (gcc arm; `\b[P-R]{2}[a-z]\b`-like shape, d = 0, w = 2, prefix `rx`)

    #if defined(__GNUC__) && !defined(__clang__)
    #define RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) { const unsigned char *rx_mf1_p = rx_mf1_s + rx_mf1_c, *rx_mf1_l = rx_mf1_s + rx_mf1_n; for (; rx_mf1_p < rx_mf1_l; rx_mf1_p++) { if (__builtin_expect(!(STOP(*rx_mf1_p)), 1)) continue; rx_mf1_c = (size_t)(rx_mf1_p - rx_mf1_s); if (!(rx_mf1_c + 2 < rx_mf1_n)) break; if RX_MF1_WT(rx_mf1_s, rx_mf1_n, rx_mf1_c) { rx_mf1_f = 1; break; } } } 
    #else
    #define RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) for (;;) { RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) if (!(rx_mf1_c + 2 < rx_mf1_n)) break; if RX_MF1_WT(rx_mf1_s, rx_mf1_n, rx_mf1_c) { rx_mf1_f = 1; break; } rx_mf1_c++; } 
    #endif

Against R-67's gcc arm (40810e1a3, `walk_loop.md` §2.1) exactly two spans differ: `*rx_mf1_l = rx_mf1_s + rx_mf1_n` (was
`rx_mf1_s + (rx_mf1_n > 2 ? rx_mf1_n - 2 : 0)`) and the inserted `if (!(rx_mf1_c + 2 < rx_mf1_n)) break; `. At d = 0 this is
r69why's N.bnd byte for byte (`r69why_evidence/mkvar.py`, `bnd`), the program whose misses equal today's on 13 of 13 cells.

### 2.2 The general form: today's two bounds, in today's two places
Today's loop (the `#else` arm) has two bounds: the WALK's, `C + d < N` (the stop byte in range; `c < n` at d = 0, READ in
R-67's `d2_rev2.c`: `rx_mf1_c + 2 < rx_mf1_n` in WV at d = 2), in the walk's own test, and the WINDOW's, `C + w < N` (w >= d the
window's last offset), tested once per stop after the walk. R-67 merged both into one pointer limit at the window's bound; the
mend restores the split:
- **LIM** = `S + N` at d = 0, `S + (N > d ? N - d : 0)` at d > 0: so `P < L` is the walk's bound `C + d < N`, and `P[d]` is read
  only inside the subject (R-67 §2.2's no-pointer-outside argument holds unchanged: L lies in [S, S + N], P stops at L).
- **The stop path**: `C = (size_t)(P - S); if (!(BOUND)) break;` with BOUND the text `wf_bound` already writes for the `#else`
  arm (one writer of the bound, two readers). A failed bound leaves with F = 0: every later candidate fails it too (C only
  grows), which is today's `break`. So F, and C where F = 1, are today's, the contract of R-67 §2.2.
- **START** stays R-67 rev 2.2's (`S + (C < N ? C : N)` at a RAISE site, `S + C` else).
- **At w = d** the window's bound is the walk's: gcc drops the test as it merges today's (READ: R-67's `d2_rev2.c`, d = w = 2,
  where today's `if (!(c + 2 < n)) break;` repeats WV's own bound). The text still writes it (one text rule, no special case);
  the fold census (§4.3) counts only rows with w > d.
- **Bit-test candidates** take the same two changes; only STOP differs (§3). The hot loop is unchanged by the mend (MEASURED by
  r69why: `none` 5.010 against 5.009 instructions a byte); the price is about three instructions a stop (MEASURED: +0.02 to
  +0.10 instructions a byte at rare stops, +0.5 to +0.75 at 17-25 % stops).

### 2.3 Where it sits
- In the kit: `wf_loop_define` (memfn/src/window_find.c, R-67's writer): the LIM line reads the stop's offset
  `w->off[w->stop_ix]` where R-67's reads `w->chi`, and the gcc arm's `kb_printf` of the stop path writes `if (!(%s)) break; `
  over `bound.p` before the WT use. The owner's comment (§6.1) stands directly above those two lines.
- In the artifact: at file scope in the DEFINE sink, directly after the walk macro's line, as R-67 §2.1 (D155 add. 1 holds:
  no function body holds the `#if`; review r454 F1's ruling for R-72 applies word for word).
- In the tree: R-67's 34 commits re-based onto main (U3, R-70 to R-72 and K290 landed since a8c7020f0); U3 being on main, the
  WL pair of R-67 §4's PLACE CLAUSE (one `#undef`/`#define` of WL, a byte copy of the `#else` line, directly after the WV pair
  at a vector level) is now the build's to write, with simdfloor's check, as R-67 §4 specifies.

### 2.4 Considered and not taken
- **The stop-path bound over the pointer** (`P < B`, B = `S + N - w` precomputed): might save arm64's second induction
  variable (DIRECTIONAL: gcc-16 arm64 keeps one in N.bnd, r69why), but it is not the program r69why checked, and the verdict
  is x86. Untimed; D77.
- **`__builtin_expect` moves**: refuted as the cause (r69why P1, P2).

## 3. The bit test's place (brief item 2)

### 3.1 What is known (MEASURED, R-67's night, a reading after the verdict: a lead, not a result)
3 compares: bit test 1.041 natural (24 of 52 cells over 1.10), written as compares 0.897 (0 of 68); 4 compares: bit test 0.870
(1 of 52), compares 0.915 (0 of 68). The cause at 3 is the bit test's own instructions (12 a byte against 9, g0075 read), not
the stop path: the mend does not touch it. Why the bit test exists (R-67 §2.5, r425 LOOP-12): on arm64 gcc-16 folds some 3-4
compare chains into a bit test with a forward jump (8 of 149 sites); on x86 gcc 15.2 that was not censused before the night.

### 3.2 The lever: row `walk-loop-bits` (pair, PROPOSED)
The candidate test is R-67's `wl_bits` (members or non-members in one 64-value span, 3 or more written compares). The default
writes the bit test at a candidate whose compares are at least T (a compiled constant, §3.4); FORCED (`--memfn=walk-loop-bits`)
at every candidate (T = 3); DENIED (`--memfn=no-walk-loop-bits`) at none (the compare chain). The `#else` arm never changes.
Inert where `walk-loop` is denied. If T comes out "none", the landing deletes `wl_bits`, the row and its spec hunk (no dead
form ships, D77), and S5994/S5998 (R-67's bit rows) go with them.

### 3.3 The draws (frozen before any run; the list lane writes them, it builds nothing and times nothing)
- **One seed, written in the rule before the draw:** the ASCII string `R-69 draws 2027`; order = sha256(seed, tab, pattern, tab,
  args); candidates in that order, first come first kept. Generator: r67list's `fresh3.py` method (random classes in the
  shapes it lists, built `pcrec -p rx --features all ARGS`, half with `--no-captures`), its class read from the emitted text
  of main at the rule's commit.
- **Exclusions:** every pattern, loop text and stop set of R-67's `fresh3.tsv`, r69why's nine ids, and every list fresh3.py
  already excluded (its `check.txt`); A and B disjoint from each other in pattern, loop text and stop set. The exclusion check
  with its planted-known control (r67list's, 9 of 9) re-runs and prints PASS before the list is frozen.
- **Draw A (calibration):** bit-test candidates only, 40 at 3 compares and 40 at 4, each loop text once, a stop set at most
  twice a stratum. Fewer than 24 found in a stratum: T is not decided from A at that k (reads "none" there), and that is said.
- **Draw B (verdict):** R-67's strata exactly: `c1`..`c4` 30 each (judged together as `c`), `table` 60 and `five` 10 (the two
  nulls, never judged). Bit-test candidates fall where the draw puts them; their count per stratum is printed, not quotaed.

### 3.4 The rule that fixes T (frozen with the draws; read on draw A only)
Arms on A: O (main), O2 (main again), Nc (the mend, `--memfn=no-walk-loop-bits`), Nb (the mend, `--memfn=walk-loop-bits`).
Cells, figures, placements and texts as §7. Null: A's O2 against O, §7's rule (over 3 % at the 95th percentile: A is VOID,
re-run unchanged). For k = 3 and k = 4 apart, the bit test EARNS k iff all three hold, else the chain keeps k:
1. natural texts together: mean over the stratum's patterns of Nb/Nc at most 0.97 (a bit test must win by 3 %, the noise
   limit; a tie goes to the chain, the shorter text);
2. natural cells with Nb/Nc above 1.10: at most 2 % (R-67's tail mark);
3. `none`: mean Nb/Nc at most 1.00.
Then **T = 3** if it earns 3 and 4; **T = 4** if it earns 4 and not 3; **T = none** if it does not earn 4 (a win at 3 alone is
reported to main as a finding and T stays none: "from how many compares" is a threshold). Main's guess, 4, is the build's
default until the reading; a T that differs is set before B is read (§7.4).

## 4. D252: one text; clang's machine code today's (brief item 3)

### 4.1 How
The artifact is one text for every compiler. The `#if defined(__GNUC__) && !defined(__clang__)` line stands at file scope in
WL's define only (D155 add. 1, r454 F1); clang, and any compiler that is not GNU C, preprocesses the `#else` arm, whose define
is today's loop token for token (the WV use, today's bound, WT whose body is today's test, today's resume). No row, option,
condition or limit of the kit or pcrec names a compiler (D252 ruling 3): `walk-loop` and `walk-loop-bits` read the site's facts
and the set alone. **Shared with R-72:** the one `#if` string becomes ONE kit constant (kit.h), read by pf_walk's
`PF_WALK_ROT_IF` site and by `wf_loop_define` (R-67's local `gnuc_if[]` goes); it moves no byte. R-67's D252 check
(`tests/memfn/compiler_agnostic_check.py`, with R-67's branch) lands with R-69 and its SITES list names that constant's one
writer and targets.c's two existing literals, so it holds R-72's text too, which landed without one.

### 4.2 The object check (compile only; the verdict Linux, gcc 15.2 and clang 21.1.8; Mac legs DIRECTIONAL)
`docs/dev/lanes/r69_evidence/objcheck_cmd.sh` on R-72's model (`r72_evidence/objcheck_cmd.sh`: OUTDIR, the binaries as
arguments, OBJ_LEGS, `-j`, one verdict line per leg, `objcheck: COMPLETE`, exit 0 iff every count is 0). Rows: draw A, draw B,
and R-67's census population (u2time_pop.tsv, 606). Binaries: NEW (the lane's tip), BASE (main at the lane's merge base).
- **clang, -O2 and -O3:** NEW default .o == NEW `--memfn=no-walk-loop` .o == BASE default .o, every row.
- **Text:** NEW `--memfn=no-walk-loop` == BASE, abi digits normalised, every row; the default's arms resolved (`$CC -E -P`
  without and with `-D__clang__`, R-72's r454 F8 technique) give the gcc arm's statement and today's statement.
- **gcc, not covered rows** (table, five, no walk, d < 0): NEW default .o == BASE .o.
Mac direction (`OBJ_LEGS='gcc16=gcc-16 clangarm=clang clangx86=clang:-target:x86_64-apple-macos'`) runs first; R-67's census
(`r67_census.py`, clang tokens and objects, arm64 and x86 `-target`) is re-run at the re-based tip as its own leg.

### 4.3 The fold census (compile only, Linux gcc 15.2 -O2 and -O3; BEFORE any time is read)
Over every covered row of A and B with w > d: NEW's gcc object DIFFERS from the object of the S6075 text (R-67's fold, §6.3)
of the same row. Equal objects mean gcc folded the bound back into the limit: that row is a finding to main before the run, and
the run does not start until main rules. Plus R-67 §2.5's owed x86 scan (a forward `j<cc>` inside the smallest byte-loading loop,
target inside it) over every covered row, chain and bit test, reported by stratum. DIRECTIONAL already (gcc-16 -O2 arm64, the
nine r69why ids, `r69d_evidence/probe.txt`): N.bnd has one more compare against `n` in `rx__search` than N on 9 of 9, the bit-test
loser g0075 included, and g0034's stop path reads `sub x0, x4, #1; cmp x0, x1; bcs` (the bound) before the TEST's first load.

## 5. Rows, abi, spec (brief item 4)

### 5.1 Rows (`memfn/src/options.def`; D147 add. 9: a byte-moving change lands its `no-NAME` row in the same commit)
- `walk-loop` (MF_OPT_DENY, MF_B_ANY, MF_L_SCALAR): R-67's row, its doc line unchanged. Denied: the artifact's bytes are the
  build before's, byte for byte, at every setting and target. No force: no timing asks for the gcc arm alone (D77; R-72's force
  existed because R-71 timed that arm).
- `walk-loop-bits` (MF_OPT_PAIR, MF_B_ANY, MF_L_SCALAR), new: §3.2's three texts; the deny wins in one `--memfn=` string, the
  later flag across two (`cli.md` §1.16¶4), as `walk-rotated`. Doc line: "at a window search's one loop, a stop set of three or
  more compares within 64 values is tested by one bit test from T compares; forced from three; denied, by its compares".
- Both caller-facing, no flags-word bit (R-67 R-2; D195). `registry.md` §6's `memfn` floor rises by one row.

### 5.2 Spec hunks (D80; the same commit)
- `tuning.md`: a new section after §2.66 (§2.67 at this base; the build takes the next free number), "The window search's byte
  walk is one loop for gcc (the kit denies `--memfn=no-walk-loop`, `--memfn=no-walk-loop-bits`, no bit)", on §2.66's model:
  ¶1 the rule and the five-line block with the two bounds named; ¶1a the arms, the file-scope `#if`, D252; ¶2 why, with
  r69why's and R-69's figures and "a change to the loop, its bounds, its hint, its test or its macro owes a new timing; the
  checks read the text, not what a later compiler makes of it"; ¶3 answer-identity, the size and cap edge (R-67 §7's bytes: a
  size, stamp, listing or refusal reads both arms, D252), no stamp of its own; the abi sentence; ¶4 the bit-test threshold T
  with its rule; ¶5 dial: no cell, NOT A RUNG. R-67's own §2.66¶1 hunk (SPEC-1) is renumbered into this section.
- `registry.md` §6¶8a: the two rows, and `walk-loop-bits` joins the `pair` rows' list.
- `match_api.md`: the abi value sentences (§6¶17 and the stamp table), and §6.3.10¶15 with `limits.md` §8.3¶1 for the WL pair
  under a vector level (R-67 §4's re-wording, now R-69's since U3 landed first).

### 5.3 The abi (D207, D76/D94)
Main carries no WT or WL macro today (R-67 never landed). The landing ADDS two macros a covered artifact carries, and every
macro is scaffolding (`match_api.md` §6¶17): an abi event, the number main assigns when the build is ready (124 at this base,
125 reserved for main's unit C). The readers are found by grep at the build (the `.abi` stamp, test expectations, every spec
sentence, the identity gate's (B) pin) and `make test-codegen` plus the registry, codegen and rxtsource suites run, per the
root guide's abi row. Within the landed form, moving T (a re-timing) moves program bytes only at candidate sites: a (B)
re-pin, not an abi event.

## 6. The protecting comment, the check, the planted row (brief item 5)

### 6.1 The comment (at `wf_loop_define`, above the LIM and stop-path lines; the owner's words quoted, as R-72's)
    /* THE STOP PATH'S BOUND, gcc arm of the window search's one loop (R-67,
     * R-69; tuning.md §2.67). DO NOT FOLD IT INTO THE LOOP'S LIMIT. The owner
     * asked for this note ("Add notes around that loop code if it passes so
     * it doesn't get edited away in the future", R-69). The loop runs P to
     * the STOP byte's bound and tests the WINDOW's bound `C + w < N` at each
     * stop, as today's loop (the #else arm) does after its walk. Moving that
     * bound into the limit (`S + N - w`, R-67's first form) and dropping this
     * test gives the same answers and looks like a compare saved a stop. It
     * is not: at equal instructions a byte, gcc 15.2's layout of that form
     * took 0.15 to 1.84 more wrong branch guesses a stop on Zen 4, up to
     * 1.27 times today's cycles on natural text; this form has today's
     * (lane r69why, docs/dev/lanes/r69why_report.md, program N.bnd; R-69's
     * timing, docs/dev/lanes/r69time_rule.md). BEFORE ANY CHANGE to the
     * limit, this test, the hint or the #if, A NEW TIMING IS OWED, on the box
     * that took this one. THE LIMIT of the checks that hold it
     * (tests/memfn/wrap_shape_check.py's walk-loop form, planted row
     * S6075): they read OUR TEXT, not what a later compiler does with it; a
     * gcc that folds the test itself turns nothing red. */
The kit's spec section and the check's header carry the same LIMIT sentence.

### 6.2 The shape check (in R-67's walk-loop form of `tests/memfn/wrap_shape_check.py`, run by make test)
For each WITNESS, a row of the check's own list (pattern, flags, d, w), written from this design and never read off the kit: at
least one chain site at d = 0 and w > 0, one bit-test candidate, one d > 0 with w > d, one RAISE site, one w = d. On the DEFAULT
artifact the gcc arm's `#define <UP>_MF<h>_WL(` line holds, in order, `*<H>l = <H>s + LIM;` with LIM `<H>n` at d = 0 and
`(<H>n > d ? <H>n - d : 0)` else, then `<H>c = (size_t)(<H>p - <H>s); if (!(<H>c + w < <H>n)) break; if <UP>_MF<h>_WT(`; and the
`#else` line holds the same `if (!(<H>c + w < <H>n)) break;`. Red when the bound leaves the gcc arm, when LIM is the window's
bound, or when the two arms' bound texts differ. Plus the arms as a compiler picks them (`$CC -E -P` of the default equals the
deny's with `-D__clang__`). In-script controls (each must be red): the bound line cut; LIM written with w; the `#else` bound
changed; the block moved into the function body.

### 6.3 The planted row: S6075 (reserved for this by main; the brief names it)
`S6075-walk-loop-bound-folded`: two edits (`SAB_FILE`/`SAB_BEFORE`/`SAB_AFTER` and `SAB_FILE2`/`SAB_BEFORE2`/`SAB_AFTER2`, both
`memfn/src/window_find.c`): the LIM line reads `w->chi` again, and the stop path's `if (!(%s)) break; ` is cut. The result is
R-67's first form exactly, the realistic "tidy" edit, and answer-identical, so no `.rxt`, oracle or identity gate of another
row sees it: SAB_SUITES names the shape check alone, SAB_EXPECT DETECTED. SAB_REACH: a witness's default artifact holds the gcc
arm's `if (!(rx_mf1_c + 2 < rx_mf1_n)) break; if RX_MF1_WT(`. The lane runs the row once (`run_sabotage_matrix.sh S6075`) and
the population scripts the boilerplate names. (Cutting the bound alone would NOT be answer-identical at w > d: the test
would read past the subject, which the answer tests and ASan see; it is not the edit the owner fears.)

### 6.4 The check's LIMIT (said in the comment, the check, the spec)
It reads the text pcrec emits. It cannot see a gcc that folds the bound itself, lays the loop out otherwise, or a new Zen
predictor: §4.3's fold census is a one-time reading at the landing, not a standing check, and a later compiler owes a timing.

## 7. The timing rule (brief item 6)

**R-67's rule (`docs/dev/lanes/r67time_rule.md`, as AMENDED before its run), word for word, with four substitutions:** the
population is draw B (§3.3); N is the lane's default (T as §3.4 fixed it); the texts are fresh stretches; draw A's arms ride in
the same job. Written by the list lane as `docs/dev/lanes/r69time_rule.md`, frozen (sha256 in its report) before the build's
text is timed; its reader `verdict69.py` with `--selftest`.
- **Under test:** gcc 15.2 -O2, the Linux dev box. clang not timed (§4).
- **Arms on B:** O (main at the merge base), O2 (O again, the null), N3, N4, Nnone (the mend at each T; a row whose three texts
  are equal is timed once and read for all three). ONLY the arm §3.4 names is read; the other two are never printed by the
  reader (kept raw, judged never).
- **Placements, rounds, figure:** four 16-byte placements, 16 rounds (four a placement), one process on one core, first arm
  rotating; a cell's figure is the mean over placements of each placement's lowest round (`ptime.py`).
- **Texts:** natural `prose log source records` (+ `short`, reported) from `texts3.py` at a NEW offset the rule names
  (stretches neither u2time's, loopwhy's nor R-67's), hashes committed; made `none late dense near freq` by the bundle's maker.
- **Null:** the 95th percentile over stratum `c`'s cells of |log(O2/O)|; over log 1.03: VOID, the run repeated unchanged.
  Undecided cells (over 3 %) labelled, counted, never excluded.
- **Marks (stratum `c`), all three:** (1) mean over patterns N/O: no text above 1.00; (2) natural together at most 0.92, `none`
  at most 0.90; (3) natural cells above 1.10 of O at most 2 %, made cells at most 5 %.
- **Reported, never judged:** `table` and `five` (their text must not move: a moved row is a finding before the run), short,
  undecided cells, every cell over 1.10 with its cycles, the bit-test candidates' cells apart, the w > d = 0 class apart.
- **Before the timing, compile only:** §4.2's object check and §4.3's fold census pass; N's text holds `_WL(` on every `c` row.
- **Outcomes:** HOLDS: the row lands (§5, §6 in the same commit; code critic round). FAILS: §8. A FAILS is never re-run.
- **Window:** about 190 x 5 x 16 + 80 x 4 x 16 = 20,300 programs at r67list's 57 ms: about 20 minutes of a quiet window.

### 7.4 Order inside the one job (so T is fixed before B is read)
The reader reads A first and prints `T=..`, then reads B's arm N_T only. The build's committed default T must equal A's T before
the verdict is final: if A's T is not 4, the lane sets it, and a compile-only check shows the new default's objects equal N_T's
timed objects on every B row; then the verdict line stands.

## 8. If the mend fails (brief item 7)
The figures go back to main: the verdict, every cell over 1.10 with its cause read from the emitted code and checked by one
change where it is new (D233), and A's T reading. Nothing lands; the text stays on lane/memfn-r69 (as R-67's on its lane). Main
takes to the owner the form he asked about ("Could it sit on a flag default off ?"): the default is today's text, and a bare
`--memfn=walk-loop` turns on the mended `#if` text (clang still unmoved); that is a different row kind (the `span-loop` kind),
built only on his go, not ahead of it (D77).

## 9. The standing questions
1. **Measurement regime: RELEVANT.** Every judged figure is throughput over 4 KB texts, find-all, gcc 15.2 -O2, Zen 4 (the Linux
   box), glibc. The cause is a branch PREDICTOR fact (r69why: not readable from the code), so another CPU can flip it both ways:
   the verdict claims Zen 4 only, and the comment says "on the box that took this one". arm64 gcc-16 adds a second induction
   variable in this form (DIRECTIONAL): not judged, and not a reason to change the x86 text. T is regime-dependent too.
2. **Independent control: RELEVANT.** The shape check's expected texts come from its own witness list (pattern, d, w), never off
   the kit; the object check compares against main's build; the draws exclude everything timed before, with a planted-known
   control; T is chosen on A and judged on B (no cell both picks and judges); the list lane builds nothing and times nothing.
   Population counted by the rule (stratum sizes printed by the reader, K35). S6075's REACH greps the gcc arm's bound line on a
   witness, so the row reaches its site ([MECH-REACH]).
3. **What moves on regeneration: RELEVANT (small).** No table or data file. T is a compiled constant set by a measurement; a new
   measurement that moves it moves bytes only at bit-test candidates: a (B) re-pin, the spec's ¶4, not an abi event (§5.3).

## 10. Questions for main
- Q1: S6075 is taken as reserved by the brief; confirm. R-67's rows S5990 to S5999 and S6017 exist only on lane/memfn-r67: do
  their ids stand at the re-base?
- Q2: T: is the 0.97 margin (§3.4 mark 1) acceptable, or does main want the chain to keep any tie at 0.95?
- Q3: The shared `#if` constant (§4.1) moves pffind.c (no byte): in R-69's landing commit, or its own commit before it?
- Q4: The list lane (draws, rule, reader) can start as soon as this design is ruled, beside the build: agreed?
