# The window search's one loop for gcc, with its stop-path bound kept (R-69, the mend of R-67)

**Status: RULED rev 3, the LAST design revision; the build starts from it** (lane r69d3, 2027-01-01, off main c51bc6c0a,
abi 124; rev 2 2a9f6a388 by lane r69d2, rev 1 f1de0fd1f by lane r69d). Design only: no kit source changed, no kit built,
nothing timed. Rev 3 answers r447's fix-induced re-check of rev 2 (`fixind_rev2.md` in the review's directory, FI-1 to
FI-16, and the review's addendum 1) as ruled in `docs/dev/lanes/r69d_rulings.md` R-3, which also gives D249's build go and
rules that no further design round follows; §11.2 maps FI-1 to FI-16. Rev 2 answered r447
(`docs/dev/reviews/2027-01-01-r447-memfn-walkbound-design.md`, filed on `lane/memfn-r64` c03b369ac) by R-2 (and R-1 as R-2
amends it); §11.1 maps those findings. **§12 is the BUILD PLAN**: two lanes are briefed from it alone. Request: R-69 (`memfn/docs/requests.md`, its three
sections, binding). Cause: lane r69why (`docs/dev/lanes/r69why_report.md`, `r69why_evidence/` on `origin/lane/memfn-r69why`
a0458d586; both LAND WITH R-69, §6.1). Base design: R-67's `docs/design/memfn/walk_loop.md` rev 2.2 on `lane/memfn-r67`
(09465a29e; code 40810e1a3), which this note AMENDS and does not restate. Rulings: D249 (the build go), D252 (one text, no
compiler in a table), D155 addendum 1 (no `#if` in a function that does work; review r454 F1), D207, D233, D77, D258. Marks:
READ (from a text or machine code), MEASURED (a figure someone's run recorded), DIRECTIONAL (a Mac hand probe, gcc-16 16.2
arm64; never a verdict), PROPOSED. Rev 2's own probes: `docs/dev/lanes/r69d2_evidence/` (DIRECTIONAL, run on r447's prototype
binaries `proto/mend` = rev 1 §2.3 on 40810e1a3, and `proto/r67` = R-67 as built = S6075's planted form; no kit was built).
Rev 3's: `docs/dev/lanes/r69d3_evidence/` (DIRECTIONAL: the listing's reader as R-3 rules it, re-read on rev 2's texts).

**Rev 4 (R-69 v2, lane r69b, 2027-01-01; DRAFT, NOT FROZEN until main's x86 listing of 2e68a0b40 is read, r69b_rulings.md
R-0 item 3, R-2):** §2.5. At a site whose test is `(1)` (w = d = 0), WL is the `#else` loop under every compiler (P2); every
other site keeps rev 3's gcc arm. P1 (one `while` walk on the pointer for every row) was built and FAILED the bar by listing.
The cause, the bar and the counts are in §2.5, and the evidence is in `docs/dev/lanes/r69b_report.md`.

## 0. The design in one page

- **The loop (§2).** R-67's gcc arm of `<UP>_MF<h>_WL`, with two changes and nothing else: the pointer limit is the STOP BYTE's
  bound, `S + N` at d = 0 and `S + (N > d ? N - d : 0)` at d > 0 (d >= 0 always: R-67's eligibility, §2.2), not the window's;
  and at each stop, directly after `C = (size_t)(P - S);`, the window's bound `if (!(BOUND)) break;` is tested, BOUND being the
  text the `#else` arm (today's loop) already writes after its walk. ONE FORM at every covered site, w = d included (R-2 item
  2). At d = 0 it is r69why's checked program N.bnd (P5: today's misses on 13 of 13 cells). The `#else` arm does not change.
- **No bit test (§3, R-2 item 1).** R-67's `wl_bits` leaves R-69: the stop set is the compare chain at every covered site.
  No second row, no threshold, no calibration draw. The figures and the idea go to `memfn/docs/ideas.md` (in this commit)
  with the trigger "a measured loss at a four-compare site".
- **One draw (§3.2).** The verdict population is ONE fresh draw in R-67's strata, every input of its seed and order written.
- **clang (§4).** Unmoved by construction (it reads the `#else` arm, today's tokens), checked by the object check on R-72's
  model. The compiler test is written by ONE kit writer, `kit_compiler_block`, in its own commit before the build, proved to
  move no emitted byte over R-72's 684 rows (default, forced, denied) and R-67's 606 (§4.1).
- **The stop-path bound LISTING (§4.3; R-3 item 1: no red condition, no floor, no ruling before the run).** Reads the bound's
  compare and branch ON THE STOP PATH, per function and per inlined copy, pairing each copy by the marked loop's index;
  MERGED dominates UNREAD; neither blocks the run, both are counted and their rows named. Its reader's selftest is two small
  planted listings (one merged, one kept). If gcc folds the bound back, the timing marks fail by themselves and the listing
  helps name the cause (D233). Prototype (gcc-16 arm64 -O2): w > d KEPT 80 of 82 (2 UNREAD); w = d = 0 MERGED 254 of 280.
  The x86 jump scan is a LISTING too (§4.4). The HARD gate on the bound is the shape check on OUR text (§6.2, S6075).
- **Rows, abi, spec (§5).** One row, `walk-loop` (deny): the `memfn` floor 26 -> 27. The landing adds macros WT and WL: an abi
  event (it reverses R-67's "abi: none", by r454's ruling for R-72); the number is main's at landing (125 is unit C's).
- **Protection (§6).** The owner's comment at the writer; R-67's shape-check literal mended in two spans; S6075 planting R-67's
  fold with both edits asserted; R-67's riding rows re-aimed; one owed-timing sentence shared with R-72's form.
- **Timing (§7).** R-67's rule VERBATIM (Appendix A) plus a diff list; "Different matches between arms fail it, whatever the
  times" kept; arms O, N, O2 on the one draw; about 9,120 programs, about six minutes.
- **If it fails (§8).** The figures go back with D233's causes; the text stays on the lane; main takes an off-by-default form
  to the owner.
- **Build plan (§12).** Two lanes side by side: BUILD (the `kit_compiler_block` commit FIRST with its byte-identity proof, then
  the mend) and LIST (the draw, rule, texts and reader, frozen and committed before any cycle; the builder does not see the draw
  before the build's text is frozen); then the compile-only pre-runs and the timing; then code round r448.

## 1. Goals, priority order, non-goals

1. **Answers equal** in every arm and form (R-67 §6's answer leg, re-run). Form: 0 differences; §7's "Different matches
   between arms fail it, whatever the times".
2. **clang's machine code equal to today's** (R-69 DONE WHEN). Form: object equality, every row, -O2 and -O3 (§4.2).
3. **gcc keeps R-67's saving without the stop-path misses:** R-67's marks hold on the one draw (§7). Benefits gcc callers of
   every window search that walks with 1 to 4 compares.
4. **The loop's shape survives edits:** the comment, the check, S6075 (§6). Form: S6075 DETECTED.
Conflicts: 1 over all; 2 over 3 (no clang move buys a gcc gain); 3 over 4. **Non-goals:** anything for clang; the table walks
and five-compare walks (R-67 §3); the landmark walk (R-70 to R-72's; §4.1 touches only where its `#if` string is written, no
byte); any SIMD level; the bit test (R-2 item 1); a forced `walk-loop` arm (D77).

**What the mend mends, cause by cause (the request's "its wait is over" facts; covchoice_report.md "Cause", grouprest).**
- covchoice cause 1 (gcc joins the two steps, up to 3 jumps a byte): mended by R-67's one loop already (C67: 1.00 jumps a byte
  on `\b\d{4}\b`); R-69 keeps it (the byte loop is unchanged, r69why: 5.010 against 5.009 instructions a byte).
- R-67's own stop-path misses (r69why: 0.15 to 1.84 more wrong guesses a stop): mended (N.bnd, P5 13 of 13). This is the cause
  of R-67's failed tail on its night; whether it is the cause of covchoice's "R-67's loop slower than today on 31 of 118" is
  NOT known: covchoice's C67 arm is R-67's text, its 31 were never read for the stop path. The §4.4 listing over covchoice's
  C67 losers (compile only) is owed with the §4.3 listing; their timing is §7's (they are not in the draw: seen patterns).
- covchoice cause 2 (compares instead of a table) and cause 3 (gcc turns scattered-byte compares into a range jump it cannot
  predict): NOT mended. The compare chain R-69 writes at every site is exactly what gcc may turn into cause 3's range jump; the
  bit test is gone (§3), so R-69 adds no new instance of it, and removes none.
- D257 item 2 (the 17 grouped patterns' temporary row goes "when the window search's byte loop and hop no longer lose to the
  forward scan (R-69 and what follows it)"): R-69's DONE WHEN is R-67's marks against TODAY's loop, not against the forward
  scan, so a HOLDS does not by itself discharge item 2. What follows it (cause 3, the table with the step apart, the hop's HBR)
  is main's to request; the 17 are main's to re-read after R-69 lands.

## P. Predictions (written BEFORE reading the kit's code, R-67's timing record, covchoice/grouprest, or any probe; rev 1's)
- PR1 The mend is N.bnd's text in the gcc arm only: one loop bounded at s+n, the `c+K<n` test on the stop path before TEST.
- PR2 gcc 15.2 -O2 keeps that compare on the stop path for every row where the window reaches past the stop; risk: gcc
  re-derives the limit on some rows (checked by §4.3's census). [Rev 3: §4.3 is a listing that reads it, not a check.]
- PR3 clang's machine code equals today's on every row if the gcc arm sits behind R-72's `#if` with today's text in `#else`.
- PR4 On a fresh draw the bit test at 3 compares loses on natural text in more cells than it gains; at 4 roughly even.
  [Rev 2: no subject; the bit test left R-69 by main's ruling, R-2 item 1.]
- PR5 No abi bump for the mend itself. [Corrected on reading, §5.3: the landing adds macros WT and WL: an abi event.]
- PR6 On draw B the mend passes R-67's natural-text mean and tail marks; the likeliest failure is the bit test at 3.
  [Rev 2: the bit test is gone; the likeliest failure is now a stop-path cost at dense stops, r69why's +0.5 to +0.75
  instructions a byte at 17-25 % stops.]

## 2. The loop text

### 2.1 As emitted (gcc arm; `\b[P-R]{2}[a-z]\b`-like shape, d = 0, w = 2, prefix `rx`)

    #if defined(__GNUC__) && !defined(__clang__)
    #define RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) { const unsigned char *rx_mf1_p = rx_mf1_s + rx_mf1_c, *rx_mf1_l = rx_mf1_s + rx_mf1_n; for (; rx_mf1_p < rx_mf1_l; rx_mf1_p++) { if (__builtin_expect(!(STOP(*rx_mf1_p)), 1)) continue; rx_mf1_c = (size_t)(rx_mf1_p - rx_mf1_s); if (!(rx_mf1_c + 2 < rx_mf1_n)) break; if RX_MF1_WT(rx_mf1_s, rx_mf1_n, rx_mf1_c) { rx_mf1_f = 1; break; } } } 
    #else
    #define RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) for (;;) { RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) if (!(rx_mf1_c + 2 < rx_mf1_n)) break; if RX_MF1_WT(rx_mf1_s, rx_mf1_n, rx_mf1_c) { rx_mf1_f = 1; break; } rx_mf1_c++; } 
    #endif

Against R-67's gcc arm (40810e1a3) the mend differs in the inserted `if (!(BOUND)) break; ` at every covered site, and also in
the LIM span where the window reaches past the stop (w > d): there R-67 wrote the window's bound
`rx_mf1_s + (rx_mf1_n > 2 ? rx_mf1_n - 2 : 0)`. Where w = d the two LIMs are the same text and only the inserted test differs
(283 of the 365 covered rows of R-67's 606-row census, §2.2). STOP is the compare chain at every site (§3). At d = 0 this is
r69why's N.bnd byte for byte (`r69why_evidence/mkvar.py`, `bnd`; r447 sound: 9 of 9).

### 2.2 The general form: today's two bounds, in today's two places
Today's loop (the `#else` arm) has two bounds: the WALK's, `C + d < N` (the stop byte in range; `c < n` at d = 0), in the walk's
own test, and the WINDOW's, `C + w < N` (w >= d the window's last offset; `c < n` at w = 0), tested once per stop after the
walk. R-67 merged both into one pointer limit at the window's bound; the mend restores the split:
- **Eligibility (unchanged, cited):** a gcc arm is written only where R-67's `loop_walk_holds` (memfn/src/window_ren.c on
  R-67's branch) holds, which requires `w->chi >= 0 && w->off[w->stop_ix] >= 0`: d >= 0 and w >= 0 at every covered site. The
  stop is a core position (window_find.c's header) and no census row has d > w (r447 sound: hand-execution, 365 rows).
  A d < 0 site keeps today's text; a later widening of the eligibility must re-derive LIM (substituted literally at d = -1,
  `S + (N > -1 ? N - -1 : 0)` is `S`: an empty loop that misses every match; r447 SOUND-2).
- **LIM** = `S + N` where d = 0, `S + (N > d ? N - d : 0)` where d > 0; the writer tests `d > 0`, never `d != 0`. `P < L` is the
  walk's bound `C + d < N`, and `P[d]` is read only inside the subject (R-67 §2.2's no-pointer-outside argument holds: L lies in
  [S, S + N], P stops at L).
- **The stop path**: `C = (size_t)(P - S); if (!(BOUND)) break;` with BOUND the text `wf_bound` writes for the `#else` arm
  (one writer of the bound, two readers): `c < n` at w = 0, `c + w < n` at w > 0. A failed bound leaves with F = 0: every later
  candidate fails it too (C only grows), which is today's `break`. So F, and C where F = 1, are today's (R-67 §2.2's contract;
  r447 sound: 365 rows at every start offset, 2.4M and 6.2M calls, 0 differences).
- **START** stays R-67 rev 2.2's (`S + (C < N ? C : N)` at a RAISE site, `S + C` else).
- **At w = d the test is written too (R-2 item 2: one form, no special case).** Rev 1 said gcc drops it there; that is FALSE
  (r447 F1). What gcc does with it (DIRECTIONAL, gcc-16 arm64 -O2, `r69d3_evidence/stoppath3_mend_O2.txt`, the listing of §4.3):
  - w = d = 0 (280 of 365 covered rows): the bound `c < n` is implied by `P < S + N` only for a pointer that started inside the
    subject; gcc MERGES it into a compare the loop already has on 254 rows by rev 3's reader (252 by rev 2's; no branch of its
    own on the stop path; r447 V-A: `beq` becomes `bls` in rx_search, one `csel` more in rx_next), KEEPS a compare and branch
    of its own on 10 (c0004 c0040 c0069 c0070 c0124 c0127 c80436 c80468 c80469 c80490: e.g. c0127 `(*UCP)\b\d` keeps
    `cmp x1, x2; bls` before the TEST's first load, gcc carrying C in a register of its own), and 16 are UNREAD
    (`r69d3_evidence/stoppath3_mend_O2.txt`). Whether gcc merges depends on the code around the bound, not on its text: the
    same relation planted at the 76 w > d, d = 0 rows reads KEPT 74, UNREAD 2, MERGED 0 (r447 FI-1, plant 2). So this count is
    a reported figure, never a control (§4.3).
  - **w = d > 0, the class reported apart (3 of 365: c0084 `[aeiou0-9_]{2}[A-Z]` and n0535, d = w = 2; n0553, d = w = 1):**
    the LIM clamp `(N > d ? N - d : 0)` hides the implication from gcc, so the stop path gains add, cmp and a branch on 3 of
    3 (READ: c0084 `add x2, x6, x4; cmp x1, x2; bls`; listing KEPT 3 of 3). This is the mend's full stop-path price at rows
    whose window bound equals the walk's: answer-neutral, about three instructions a stop, timed with the rest (§7 reports
    the class apart).
  - Skipping the test where w == d (the two bounds being one) was considered and is NOT taken: main ruled one form
    (R-2 item 2), and r69why checked the written form, not a form without it.
- **The price** (MEASURED by r69why on x86): the hot loop is unchanged (`none` 5.010 against 5.009 instructions a byte); about
  three instructions a stop (+0.02 to +0.10 instructions a byte at rare stops, +0.5 to +0.75 at 17-25 % stops). r69why's nine
  ids are all w > d = 0 or w = d = 0 chain sites at d = 0; the w = d > 0 class was never timed (3 census rows; the draw prints
  its count).

### 2.3 Where it sits
- In the kit: `wf_loop_define` (memfn/src/window_find.c, R-67's writer): the LIM line reads the stop's offset
  `w->off[w->stop_ix]` where R-67's reads `w->chi`, under `if (d > 0)`; the stop path's `kb_printf` writes `if (!(%s)) break; `
  over `bound.p` before the WT use; the two arms go through `kit_compiler_block` (§4.1). The owner's comment (§6.1) stands
  directly above the LIM and stop-path lines.
- In the artifact: at file scope in the DEFINE sink, directly after the walk macro's line, as R-67 §2.1 (D155 add. 1 holds:
  no function body holds the `#if`; review r454 F1's ruling for R-72 applies word for word).
- In the tree, the build's order (§12 is the plan of record): (1) R-67's 34 commits re-based onto main (one is a merge,
  30e718ac6, which a rebase drops); (2) the `kit_compiler_block` commit (§4.1) with its proof; (3) the mend, its checks,
  rows, spec and evidence (one commit or a run of WIP commits squashed at merge: a byte move lands with its pins, D207).
  Only the MERGE is gated (r447 FI-16, NOTED by R-3 item 4): at step (1)'s tip R-67's `compiler_agnostic_check.py` (c) SITES
  does not list R-72's `#define PF_WALK_ROT_IF` (pffind.c), so that check is red there until step (2); BASE still builds. U3 being on main, the WL pair of R-67 §4's
  PLACE CLAUSE (one `#undef`/`#define` of WL at a vector level, a byte copy of the `#else` line) is the build's to write, with
  simdfloor's check, as R-67 §4 specifies; it is written by `kit_compiler_block` called with a NULL condition, which writes
  the one arm (`#define NAME(PARAMS) <arm(ctx, 0)>`) and no `#if`: one writer of every such `#define` line, never a second
  copy (r447 FI-10, R-3 item 3; §4.1). The `#undef` before it is the caller's line, as today.
- **Rev 3.1 note (build; lane r69build, ruled R-7 by the kit manager with main's agreement, 2027-01-01).** Rule 1 of the
  PLACE CLAUSE changes: the vector level's one-arm WL pair stands in its OWN bracket DIRECTLY AFTER the WL block, not
  after the WV pair; bracket B does not move. Why: at a vector level bracket B (the WV pair) is written before WT and the
  WL block, so a pair "directly after the WV pair" would precede WL's own definition; moving bracket B after the block
  would move bytes at every vector-level window site (D77), while this moves bytes only where WL exists.

### 2.4 Considered and not taken
- **The stop-path bound over the pointer** (`P < B`, B = `S + N - w` precomputed): might save arm64's second induction
  variable, but it is not the program r69why checked, and the verdict is x86. Untimed; D77.
- **`__builtin_expect` moves**: refuted as the cause (r69why P1, P2).
- **No test at w == d**: see §2.2 (R-2 item 2).

### 2.5 Rev 4: the one-arm loop where the test is `(1)` (R-69 v2; lane r69b)

- **The cause** (lane r69zwhy; READ on gcc-16 arm64, x86 OWED to main's listing):
  - Rev 3's gcc arm `for (; P < L; P++) { if (__builtin_expect(!(STOP), 1)) continue; .. }` has its step placed by gcc AFTER the
    stop test. A test branch that leaves on "not a stop" jumps forward to the step, and the step jumps back: TWO taken jumps a
    non-stop byte.
  - The `#else` walk `while (C < N && !STOP) C++;` has its step placed before the head: ONE taken jump.
- **The bar** (R-0 item 2). It is read by a LISTING, `docs/dev/lanes/r69b_evidence/jumps_all.py`, a per-byte simulation of each
  row's byte loop in O and N:
  - no row of either population (fresh69.tsv, fresh69z.tsv; 323 rows) takes more taken jumps a non-stop byte in N than in O;
  - the `wt test` rows keep their single back edge.
- **P1 was tried and FAILED** (`r69b_evidence/arm64_O_P1.txt`). The text was `for (;;) { while (P < L && !(STOP)) P++; if (!(P <
  L)) break; ..; P++; }`: 87 of 323 rows BAR FAIL.
  - gcc merges the failed test's `P++` and the walk's step into one block after the test, which is the same two-jump shape.
  - Four one-change variants of the text did not mend it (`arm64_p1_variants.txt`).
- **P2 (this revision).**
  - Where C-find's test writes no entry (`wf_test_is_true`, window_test.c, reading the ONE skip rule `wf_entry_skipped` that the
    test's own writer reads), `wf_loop_define` calls `kit_compiler_block` with a NULL gcc arm. WL is then one `#define`, the
    `#else` line, and no `#if` is written.
  - With no test there is no stop path for the gcc arm's bound to save (r69why's gain). The `#else` text compiles to O's loop
    instruction for instruction on all 323 rows (`arm64_O_N0else.txt`).
  - At a vector level such a site writes NO place-clause pair (§2.3's rule 1): the pair would be the one arm's byte copy, and
    the walk the one arm calls is WV, which bracket B redefines. (simd_floor_check.py's guard lint read the copy as
    inserted text; the lint is unchanged.)
  - Every other site keeps rev 3's two arms byte for byte.
  - The deny `--memfn=no-walk-loop` still gives today's text, O's bytes but the abi number.
- **Counts** (gcc-16 arm64, O = c51bc6c0a, all 323 rows):
  - rev 3: 3 BAR FAIL (z0090, z0098, z0101);
  - P1: 87;
  - P2: 1. The one left is z0090 `\b[9ert]`, a w > d site (O 1 taken, N 2), the cause's shape where a test stands. P2 does not
    reach it. R-2: P2 alone is not enough where w > d rows read 2; what w > d needs is OWED after main's x86 reading.
  - 93 `wt test` rows take fewer jumps than O, and 1 has an uncond back edge.
  - clang x86: `rx__search`/`rx_search` equal O's on 323 of 323 (`clangx86_ident_O_P2.txt`).
- **Checks moved:**
  - `tests/memfn/wrap_shape_check.py` reads the one-arm block: the clause `one-arm` (one arm exactly where WT is `(1)`) with
    its planted control. Its four w = d = 0 witnesses now hold the one arm's text.
  - `compiler_agnostic_check.py` (d) takes a d > 0 witness where `(?:[.!?])` (now one-arm) stood.
- **Timing: OWED** (R-0 item 4). This is a change to the loop, so the owner's comment at `wf_loop_define` holds: a new timing is
  owed before landing.

## 3. The bit test leaves R-69; the one draw

### 3.1 Deleted (R-2 item 1, main's ruling: T = none, not by a draw)
R-69's build does NOT carry, from R-67's branch: `wl_bits` and its mask writer (the stop set is the compare chain at every
covered site, as `wl_stop` writes it below three compares today); the bit-test clause of the shape check's literal (§6.2);
the rows S5994 (`walk_loop_bit_mask_member_lost`) and S5998 (`walk_loop_candidate_as_chain`); R-67's spec sentences on the bit
test (§5.2). Also, by grep of `wl_bits|bit test|mask shift|bit-test` over R-67's branch (09465a29e; r447 FI-7, R-3 item 2):
`tests/memfn/timing/r67_census.py` plant **p94** (a bit-test mask plant: with no mask it reads "rows 0 caught 0", a plant that
no longer reaches its site, [MECH-REACH]) is DELETED with its docstring line; the comments `tests/axes/memfn_arm.py` (the
`(?:[.!?])` witness "(the bit test)") and `tests/memfn/run_simd_floor.sh` ("band and bit-test clauses") are RE-WORDED to the
chain; `wrap_shape_check.py`'s clause is §6.2's deletion; `walkloop_mixed.rxt`'s header is already right. The build re-runs
the grep at its tip and lists every hit it leaves (each must be a word about the chain or the S404/S409 rows' own, unrelated,
masks). No row `walk-loop-bits`, no threshold T, no calibration draw, no second population. Main's reasons (R-2 item 1):
it loses at three compares; at four the reading is 0.870 against 0.915 for compares, a lead of about 5 % that does not pay for
a second row, a calibration draw, a two-population job and a landing that differs by outcome (D77); PR4 expected no more than
"roughly even" at four. The figures and the idea: `memfn/docs/ideas.md`, "2027-01-01 — the window search's one loop: the stop
set as one bit test at four compares", trigger "a measured loss at a four-compare site". Sites that were bit-test candidates
(91 of the 365 covered census rows: 43 at three compares, 48 at four) are chain sites; §7 reports them apart.

### 3.2 The one draw (F17; the list lane writes it, builds nothing, times nothing)
The list lane commits `docs/dev/lanes/r69list_evidence/fresh69.py` = r67list's `fresh3.py` (committed on main) with ONLY the
changes below, and its report shows `diff fresh3.py fresh69.py` with exactly these hunks. Every input is written here:
- **Pins.** `REFS['main']` = the main commit the rule is written at (the list lane names its sha in the rule's first line);
  `REFS` gains `r67design='09465a29e'` (R-67's branch, design + rows), `r69design=` the commit of this rev 3 (lane r69d3's
  delivery sha, in its report), `r69why='a0458d586'`, and `r447='c03b369ac'` (`lane/memfn-r64`: the commit that holds the
  r447 review file and its critic texts; main does not, r447 FI-5). `REPO`, `PCREC` (pcrec built at `REFS['main']`, default flags), `TMP` as fresh3's (env, the list lane's
  scratch). `shares()` reads `SAMPLE_REF` at `REFS['main']`.
- **Candidate space.** `classes(seed=69)` (fresh3: 67) and the shape sampler `random.Random(69)` (fresh3: 3); `PLAIN`,
  `GROUPED`, the corpus candidates (every `pattern ` line of `tests/**/*.rxt` at `REFS['main']`, sorted by path) and
  `classify()` unchanged. classify reads the walk from main's text (`_WV(` in the default artifact; the loop of
  `--memfn=no-walk-vector`), which main has (U2); it does NOT read WL (main has none: r447 RULES-11 Q4). Candidacy for R-67's
  former bit-test class, reported apart only, is computed from the stop set by the definition written here: the stop set's
  written compares are 3 or 4 AND its members or its non-members lie within one 64-value span (R-67's `wl_bits` test, read as
  a definition and never from a kit text); the reader counts them per stratum.
- **Three columns written at draw time (r447 FI-6, R-3 item 2).** `fresh69.tsv` is fresh3's columns `id src cmps pattern_esc
  args stratum bucket share` PLUS `d w bits`, appended in that order and written by the draw, never by the reader: `d` = the
  stop's offset, read from the walk's use in main's `--memfn=no-walk-vector` text (the offset the walk loop indexes, `P[d]`;
  `-` where the row has no walk), `w` = the window's last offset, read from the bound main's window loop tests after its walk
  (`c < n` gives 0, `c + K < n` gives K; `-` where none), `bits` = `1` for the former bit-test class above, else `0`. Each is
  read from main's text at `REFS['main']`, as `classify()` already reads the walk; a row whose d or w cannot be read is `-`, is
  kept, and is counted by the check. This is a written hunk of `fresh69.py` (below) and the rule's D4.
- **Order.** Each candidate row r (pattern bytes P, args string A = `-` or `--no-captures`) is ranked by the lowercase hex digest
  of `sha256(b'R-69 draw B 2027' + b'\t' + P + b'\t' + A.encode('ascii'))`, ASCENDING; P is the RAW pattern bytes (not the
  `pattern_esc` form); ties (none expected) by P bytewise. This replaces fresh3's `sha256(r['p'])` in `pick()`.
- **Pick.** fresh3's `pick()` otherwise unchanged: `QUOTA` c1..c4 30 each, table 60, five 10; per stratum the caps strict then
  relaxed (a third a frequency bucket, a half a half by args), a stop set at most twice a stratum, a loop text once over the
  whole list. A stratum that cannot fill its quota is short: the count is printed, the rule says so, and it is judged with the
  rows it has (`c` together); no relaxation beyond fresh3's three cap levels.
- **Exclusions.** fresh3's `seen()` unchanged (its named lists, `catch_all()` over `REFS`, `old_artifacts()`) PLUS three named
  lists: `r67` = `r67list_evidence/fresh3.tsv` (its 190 patterns; their loop texts and stop sets enter `K`, so r69why's nine ids
  g0018 g0023 g0033 g0034 g0038 g0042 g0049 g0059 g0075 are excluded by pattern, loop text and stop set; the count is printed),
  `r447` = every string of the r447 review file and its critic texts (`fixind_rev2.md` included) at `REFS['r447']` (as
  fresh3's `design` list reads a markdown file), and `r69design` = the strings of this note, `r69why_report.md` and `r69why_evidence/cause.md` at their refs.
  Disjointness is fresh3's: a loop text is the handle-stripped `for (;;) {..}` of main's `--memfn=no-walk-vector` text
  (`loops()`), a stop set the 256-entry truth of the walk (`L.walk`); a row whose loop text or stop set is in `K` or
  `old_artifacts()` is out.
- **Scratch dependencies.** `named_lists()`, `catch_all()` and `old_artifacts()` read Linux scratch
  (`/var/tmp/pcrec-pcrec/scratch/loopwhy/tm/u2time_pop.tsv`, `.../u2time/run-e280d2219/bundle/rows.tsv`,
  `.../loopwhy/*.tsv`, `.../loopwhy/fresh*/o/*.c`, `.../u2time/run-e280d2219/bundle/o/*.c`). fresh69.py first prints each
  path's entry count; if any is missing or empty the draw STOPS and goes to main as a finding: the list is never drawn against
  a shrunk exclusion set.
- **Control.** `check` as fresh3's (every list has entries, 0 overlaps) with the planted-known control extended to EVERY named
  list that has a loop text (fresh3's nine plus `r67`, and `r447`/`r69design` where they hold one): the line reads
  `plants: N lists have a loop text, N planted patterns caught` with N >= 10, and three more plants: one row of fresh3.tsv put
  into the drawn list must be caught by pattern, by loop text and by stop set (three lines). PASS is printed before the list
  is frozen; the list's sha256 and the check's output are in the list lane's report.
- **One draw only.** No draw A. The rule (Appendix A with §7's diffs), `fresh69.tsv`, `texts69.py` and `verdict69.py` are
  committed and their sha256 recorded BEFORE any cycle is read (R-1 Q4 as amended by R-2 item 6 and R-3 item 5: the list lane
  starts beside the build once rev 3 is committed; the builder does not see the draw before the build's text is frozen, §12).

## 4. D252: one text; clang's machine code today's

### 4.1 One compiler-block writer, `kit_compiler_block`, in its own commit before the build (F20, F27 (1), F19; R-2 item 7)
The artifact is one text for every compiler; the `#if defined(__GNUC__) && !defined(__clang__)` line stands at file scope in a
macro's define only (D155 add. 1, r454 F1); no row, option, condition or limit of the kit or pcrec names a compiler (D252
ruling 3). Two forms write such a block today (R-72's PFWALK, `pf_walk_define` in memfn/src/pffind.c, condition
`PF_WALK_ROT_IF`; R-67's WL, `wf_loop_define`, condition `gnuc_if[]`). They get ONE writer (memfn/src/kit_kb.c, declared in
kit.h beside `kit_out`):

    /* THE ONE WRITER OF A COMPILER BLOCK'S `#define` LINES (D252 ruling 1, D155 add. 1, r454 F1). gnu_arm and
     * else_arm are FINISHED TEXT, each everything after `#define NAME(PARAMS) `, its newline included, built by the
     * caller before this call (decision before print). With gnu_arm non-NULL it writes, and nothing else,
     *   #if defined(__GNUC__) && !defined(__clang__)\n#define NAME(PARAMS) <gnu_arm>#else\n#define NAME(PARAMS) <else_arm>#endif\n
     * With gnu_arm NULL it writes the one line `#define NAME(PARAMS) <else_arm>` (the PLACE CLAUSE's vector-level
     * WL, r447 FI-10). The whole text is composed in one buffer and written by ONE kit_out: it cannot stop halfway
     * (r447 FI-11). The condition is this function's own static string, the only compiler test in kit text but
     * targets.c's MF_NEEDS. Returns kit_out's result. */
    int kit_compiler_block(mf_sink *o, const char *name, const char *params, const char *gnu_arm, const char *else_arm);

- PFWALK: name `<UP>_MF<h>_PFWALK`, params `S, N, LO, T`; `pf_walk_define` builds both arms first (`pf_walk_loop`'s macro
  branch into a `kb` buffer once with `rot = 1`, once with `rot = 0`; the branch stops printing `#define ... ` itself), then
  makes one call. WL: name `rc->WL`, params `S, N, C, F` over the site's names, `gnu_arm` the gcc text `g`, `else_arm` the
  `#else` text `o`, both already finished strings in R-67's `wf_loop_define` (r447 FI-11: "both arms are finished strings
  before the block starts"). The PLACE CLAUSE's vector-level WL is a call with `gnu_arm` NULL (§2.3). `PF_WALK_ROT_IF` and
  `gnuc_if[]` go. D252's processor-arm observation is a later caller, not a second mechanism. No arm callback: a callback
  that returns an error after `#if ...` is printed leaves half a block (FI-11), and both forms already build their text
  before they print.
- **The commit moves no emitted byte, and that is its proof** (designed here, run by the build): BASE = pcrec at the commit's
  parent (the re-based R-67 tip), NEW = pcrec at the commit, one box, one build of each (the Mac or Linux: the bytes pcrec
  writes do not depend on the compiler that will read them). Leg 1: R-72's 684 timed rows (`docs/dev/lanes/r71_evidence/
  time/pop.tsv`, each with its own encoding and flags columns) x {default, `--memfn=walk-rotated`, `--memfn=no-walk-rotated`}
  = 2,052 emits a binary. Leg 2: R-67's census (`tests/memfn/timing/u2time_pop.tsv`, 606 rows, its `args` column) x {default,
  `--memfn=no-walk-loop`} = 1,212 emits. Leg 3 (r447 FI-10): the same 606 at the TOP vector level of the target table
  (`-fmemfn-simd=TOKEN`, `cli.md` §1.24¶1, with the TOKEN `tests/memfn/run_simd_floor.sh` uses for its vector-level WL
  witnesses, one arm) = 606 emits: the PLACE
  CLAUSE's one-arm calls. Each pair: rc equal, stderr equal, `.c` and `.h` byte-equal with NO normalisation (the commit is not
  an abi event). COUNTS, NO CONSTANTS (r447 FI-9, R-3 item 3): per leg and arm, the reader counts, in BASE's text, the
  `#if defined(__GNUC__) && !defined(__clang__)` blocks PER MACRO NAME (the `#define` line that follows: `_WL(` or
  `_PFWALK(`) and the one-arm vector-level WL defines; it requires NEW's counts EQUAL to BASE's, per macro and arm, and
  each count that reaches the writer (leg 1 default PFWALK; leg 2 default WL; leg 3 WL) ABOVE ZERO (a floor: a population
  that no longer reaches the writer, K35, FAILS). It prints compared, equal, differ, and the per-macro counts of both. A row
  holding both macros is counted under each; none is assumed absent. PASS = differ 0 over 3,870 pairs, NEW's counts equal to
  BASE's and every floor held. CONTROL (must be red): the same run with NEW built from the commit plus a one-byte plant in the
  writer's condition string (`scripts/borrowtree --patch`) differs on exactly the rows whose BASE text holds a condition line
  (the reader's own count) and on no other. Plus
  `scripts/emit_sweep.py --ref-bin BASE --bin NEW` over its pinned streams: 0 movers ([BSWEEP]). The record (command, counts,
  control) is committed as `docs/dev/lanes/<build lane>_evidence/cblock_identity.txt` and the commit message says:
  "no emitted byte moves; R-72's owed-timing clause (pffind.c, 'BEFORE ANY CHANGE ... ITS `#if`') is not triggered".
  (r448 IDENT-1, IDENT-2, DOC: in §12's order, A before B, leg 3 reaches the TWO-arm branch only: no caller passes a
  NULL gcc arm until unit B's PLACE CLAUSE, so at A `onearm_WL` is 0 by construction and leg 3's floor holds on the 365
  blocks alone; the one-arm branch's evidence is unit B's (simd_floor_check.py's WL-pair lint and its three per-clause
  controls, wrap_shape_check.py's pair clauses, `r69build_evidence/placesweep.txt`). "NO normalisation" is of `.c` and
  `.h`: the script rewrites stderr's output directory to `DIR`, the two sides writing to two directories.)
- **pffind.c's riding rows (r447 FI-15, R-3 item 3: part of this commit).** Every sabotage row whose file names `pffind.c`
  (by grep at the commit: at main S68, S617, S1082, S6033, S6073, S6074, and S481 to S485; the grep is the list) has its
  anchors re-grepped 1 of 1 and its REACH run at the commit (`python3 scripts/m6read_check_sab_anchors.py`, then
  `REACH_ONLY=1` over those ids); S5990 is re-anchored here (§6.4). The result is in `cblock_identity.txt`.
- **D252's check follows from it (F19).** R-67's `tests/memfn/compiler_agnostic_check.py` (lands with R-69) clause (c) SITES
  names `kit_compiler_block` (kit_kb.c) and targets.c's `MF_NEEDS`; a new READERS clause lists every call of
  `kit_compiler_block` by (file, enclosing function), found by grep of the writer's name, and requires each to be a FORM WRITER
  in the check's own declared list {`wf_loop_define`, `pf_walk_define`}; a call anywhere else (a row array, a decision or
  options file, any other function) is red. Clause (d) ("sizes read the whole text") gains a PFWALK witness (an R-72 row of
  run_landmark_walk.sh) beside its WL witnesses. A witness CARRIES ITS FORM (r447 FI-8, R-3 item 2): WL witnesses deny
  with `--memfn=no-walk-loop` and find their arms by `_WL\(`, PFWALK witnesses deny with `--memfn=no-walk-rotated` and find
  theirs by `_PFWALK\(`; `check_sizes` and `arms_of` read the form from the witness row, never a hard-coded deny or macro,
  and (d)'s control is run once per form. In-script controls, each red: a synthetic source calling the writer from a row
  table initializer; one calling it from a function not in the list; the condition literal written outside the writer.

### 4.2 The object check (compile only; the verdict Linux, gcc 15.2 and clang 21.1.8; Mac legs DIRECTIONAL)
`docs/dev/lanes/<build lane>_evidence/objcheck_cmd.sh` on R-72's model (`r72_evidence/objcheck_cmd.sh`: OUTDIR, the binaries as
arguments, OBJ_LEGS, `-j`, one verdict line per leg, `objcheck: COMPLETE`, exit 0 iff every count is 0). Rows: the one draw
(§3.2) and R-67's census (606). Binaries: NEW (the lane's tip), BASE (main at the lane's MERGE BASE, built for this: default
== deny alone is weaker, r447 OBJECTS-2).
- **clang, -O2 and -O3:** NEW default .o == NEW `--memfn=no-walk-loop` .o == BASE default .o, every row.
- **Text:** NEW `--memfn=no-walk-loop` == BASE, abi digits normalised, every row. The default's arms resolved: gcc `-E -P
  -D__clang__` of NEW default == gcc `-E -P -D__clang__` of NEW deny (the SAME flags on both sides: `-D__clang__` also reroutes
  system headers, 2 lines on 8 of 8 otherwise, r447 CHECKS-2), and `clang -E -P` default == `clang -E -P` deny. Never clang's
  `-E` against gcc's.
- **gcc, rows not covered** (table, five, no walk): NEW default .o == BASE .o.
Mac direction (`OBJ_LEGS='gcc16=gcc-16 clangarm=clang clangx86=clang:-target:x86_64-apple-macos'`) runs first; R-67's census
(`r67_census.py`, clang tokens and objects) is re-run at the re-based tip as its own leg. r447 objects already read clang
0 of 1,095 object pairs different on the prototype (DIRECTIONAL).

### 4.3 The stop-path bound LISTING (F2 as R-3 item 1 amends R-2 item 3; compile only, BEFORE any time is read)
**A listing, not a gate (R-3 item 1).** It has no red condition, no floor and no ruling before the run. If gcc folds the bound
back into the loop's limit, the timing marks fail by themselves (§7), and this listing then helps name the cause (D233). The
HARD gate on the bound is the shape check on OUR text (§6.2; S6075 DETECTED), never this listing. Rev 1's census compared
NEW's object with S6075's, whose texts differ also in LIM (r447 F2); rev 2 reads the PROPERTY on a pair of texts that differ
ONLY in it (r447 lesson 2), and rev 3 keeps that reading and changes its row rule, its control and its status.
- **Population (r447 FI-12):** the draw's `c` rows (`fresh69.tsv`, §3.2) that hold WL in N's text, then R-67's census (606,
  `tests/memfn/timing/u2time_pop.tsv`) as a reach figure beside it. gcc 15.2 -O2 and -O3 on the Linux box (the verdict's
  compiler); the Mac arm64 reading is DIRECTIONAL.
- **Texts, per covered row:** SUBJ (N's artifact as emitted, default); CUT (SUBJ with the gcc arm's `if (!(BOUND)) break; `
  cut, nothing else: LIM, START, the hint and WT stay); MARK (CUT with `__asm__ volatile ("WLCOPY"); ` in the cut's place).
  Each is compiled `gcc OPT -S` (never assembled: the marker is a listing token). A text with no bound is not read (rev 2's
  S6075 run, CUT = SUBJ, read MERGED by construction and was only a reach count, r447 FI-1: dropped).
- **Copies:** per function F of MARK's listing, copies(F) = markers in F (a function that inlines WL k times holds k).
- **Byte loops and stop paths (the reading, rev 2's unchanged):** a byte loop is a byte load and, within 8 instructions, a
  conditional branch that jumps back (the stop path starts at its fallthrough) or jumps forward while a branch within 11
  instructions jumps back (the stop path starts at its target). Its SIGNATURE is the compares between the load and that
  branch, each reduced to its immediates, with the branch's condition (pointer steps scheduled into it, register choice and the
  `ands`/`tst` spelling move with register pressure alone). Its stop path runs, in listing order, up to the first load or
  unconditional jump; `sb` counts its conditional branches (x86: `j<cc>`, not `jmp`; arm64: `b.<cc>`, `cbz`, `cbnz`, `tbz`,
  `tbnz`).
- **Pairing by the marked loop's index (r447 FI-2, R-3 item 1; as the critic's `dup4.py`):** in F, G = the signatures of MARK's
  byte loops whose stop path holds the marker; MS = MARK's loops of a signature in G, in listing order; the MARKED INDICES are
  the positions in MS of the loops that hold the marker. SUBJ's and CUT's loops of a signature in G, in listing order, must
  number |MS| each and the marked indices must number copies(F); else every copy of F is UNREAD. The copy at marked index k
  KEEPS the bound iff SUBJ[k]'s `sb` exceeds CUT[k]'s, else it is MERGED. The pairs at other indices (WT's own byte tests,
  for example) are LISTED with their `sb` pair and never counted: a WT pseudo-loop whose `sb` rose by layout cannot make a
  merged copy read kept.
- **The row (r447 FI-3, R-3 item 1):** MERGED if any copy is MERGED (MERGED DOMINATES UNREAD); else UNREAD if any copy is
  UNREAD; else KEPT.
- **What it does to the run (r447 FI-4, R-3 item 1; the rule's D6, §7):** NEITHER UNREAD NOR MERGED BLOCKS THE RUN. Both are
  counted, per class and stratum, and their rows named with their listing lines; the listing is committed beside the verdict
  before any time is read.
- **The reader's selftest (r447 FI-1, R-3 item 1): two small PLANTED LISTINGS, nothing per compiler.** `kept`: one function,
  one byte loop, SUBJ's stop path holding the bound's compare and branch and CUT's not; it must read KEPT. `merged`: SUBJ's
  marked copy with the bound's compare and branch deleted, plus an unmarked loop of the same signature whose `sb` rises (the
  FI-2 decoy) and a second marked function with no readable loop (the FI-3 precedence case); it must read MERGED. The listings
  are literals in the reader, one pair per instruction syntax it reads (arm64, x86), so no compiler's layout enters the control.
  The w = d = 0 MERGED count is REPORTED, never a control: whether gcc merges there depends on the code around the bound, not
  on its text (r447 FI-1 (ii): the same relation planted at w > d reads KEPT 74 of 76).
- **Reported apart:** the w = d > 0 rows, the w = d = 0 rows' KEPT list, the UNREAD and MERGED rows of every class, and
  per-stratum counts.
- **Prototype (`r69d3_evidence/stoppath3.py`, arm64, gcc-16 16.2, on rev 2's texts; DIRECTIONAL):** selftest 2 of 2 (rev 2's
  rule reads the `merged` listing UNREAD).

  | level | w > d (82) | w = d > 0 (3) | w = d = 0 (280) |
  |---|---|---|---|
  | -O2 | KEPT 80, UNREAD 2 (n0536, n0539) | KEPT 3 | MERGED 254, KEPT 10, UNREAD 16 |
  | -O3 | KEPT 62, UNREAD 20 | KEPT 3 | MERGED 234, KEPT 9, UNREAD 37 |

  Against rev 2's rule no w > d verdict moves. At w = d = 0, -O2 moves 2 rows UNREAD -> MERGED (n0557, n0559: FI-3); -O3
  moves 7 UNREAD -> MERGED and 20 MERGED -> UNREAD (the index rule's price: MARK's listing holds a different number of loops
  of the signature than SUBJ's, the marker moving gcc's unrolling, so no index pairs them). What only Linux x86 can show:
  gcc 15.2's layout, the x86 reading of the same rules (movzbl/movzx loads, `j<cc>`), and the UNREAD shapes of x86 listings.
  The builder ports `stoppath3.py` to x86 with its x86 planted pair, and first reproduces the -O2 row above on the Mac.

### 4.4 The x86 jump scan: a LISTING, not a gate (F3)
R-67 §2.5's owed scan ("a forward `j<cc>` inside the smallest byte-loading loop") is printed, never judged: per covered row of
the draw and of covchoice's C67 losers, per function holding WL copies, the byte loops found by §4.3's reading and, inside each
(from its head label to its back-edge, by address), every forward `j<cc>` whose target lies inside the same range, with the
instruction and target. It has no red condition; it is read with §7's cells over 1.10 as a cause candidate (D233), by stratum.

## 5. Rows, abi, spec

### 5.1 One row (`memfn/src/options.def`; D147 add. 9)
`walk-loop` (MF_OPT_DENY, MF_B_ANY, MF_L_SCALAR): R-67's row; its options.def doc string unchanged. Denied: the artifact's bytes
are the build before's, byte for byte, at every setting and target. No force (D77). Caller-facing, no flags-word bit (R-67 R-2;
D195). The `memfn` section floor at main is 26 (registry.md §6¶8b): the landing raises it to **27**. The `pair` rows stay "the
two" (`span-loop`, `walk-rotated`).

### 5.2 Spec hunks (D80; in the landing commit)
- `tuning.md`: R-67's section lands as a NEW section after main's §2.66 (R-72's): §2.67 at this base (the build takes the next
  free number), "The window search's loop is one loop under gcc (the kit deny `--memfn=no-walk-loop`, no bit)", with its TOC
  line. Rewritten from R-67's text, not renumbered: ¶1 the rule and the block, with the two bounds named (LIM from the stop's
  offset, the stop path's BOUND, d >= 0 by eligibility) and "the stop set is the compare chain" (R-67's bit-test sentence
  goes); ¶1a the arms, the file-scope block, the one writer, D252; ¶2 why, with r69why's figures (`r69why_evidence/cause.md`
  "The cause, as checked") and the shared owed-timing sentence (§6.6); ¶3 what it gains and costs: R-67's "614 to 724 bytes"
  re-read on the landed text (the test adds bytes at every covered site), the size and cap edge (a size, stamp, listing or
  refusal reads both arms, D252); ¶4 R-67's "Whether the row stays is decided by timing ... until then it is the kit's default"
  is REPLACED by the verdict and its file; ¶5 answer-identity and no pointer outside; the abi sentence (§5.3); ¶6 dial: no
  cell, NOT A RUNG.
- `tuning.md` §2.43¶3c: R-67's rewording (naming `walk-loop` among the scalar rows) lands.
- `tuning.md` §2.66 (R-72's): ¶2's owed-timing sentence becomes the shared one (§6.6). No byte of R-72's form moves. This edits
  R-72's text, and pffind.c's note with it (r447 FI-13): `make test-spec-history` reads §2.66's paragraphs (it went red on a
  §2.66 paragraph at R-72's merge, 6f175cb92), so the hunk keeps ¶2's anchor and the landing runs that target.
- `registry.md` §6¶8a: R-67's `walk-loop` row, rewritten: no "(at three or four compares ... one mask shift)" clause, the
  §2.67 pointer, the two bounds; `walk-loop` joins the scalar layer list; §6¶8b floor 27.
- `cli.md` §2.4¶1 and §2.16¶1: R-67's D252 sentences land with their pointer re-aimed from "`tuning.md` §2.66¶2" (now R-72's
  "Why") to the new section's ¶1a.
- `match_api.md`: the abi value sentences (§6¶17 and the stamp table), and §6.3.10¶15 with `limits.md` §8.3¶1 for the WL pair
  under a vector level (R-67 §4's re-wording, now R-69's since U3 landed first).
- `docs/spec/abi_changelog.md`: the bump's entry, in the bump's own commit (§5.3).

### 5.3 The abi (D207, D76/D94; F23)
Main carries no WT or WL macro (R-67 never landed). The landing ADDS two macros a covered artifact carries, and every macro
the artifact carries is scaffolding (`match_api.md` §6¶17): an abi event, by the precedent main ruled for R-72 (review r454:
"`abi`: an event"; abi_changelog 123 -> 124). This REVERSES R-67's own text ("abi: none (D207) ... the `#if` block is the
program's, as U2's macro was (r415 F8)") and its tuning sentence "No stamp of its own, no abi event": the later ruling (r454)
governs, and the re-based spec does not carry R-67's sentence. The number is main's at landing (124 at this base, 125 reserved
for main's unit C). The readers are found by grep at the build: the `.abi` stamp, test expectations, every spec sentence
(§6¶17, the stamp table, the new section's abi sentence), `abi_changelog.md`, the identity gate's (B) pin; `make
test-codegen` plus the registry, codegen and rxtsource suites run (root guide's abi row). No T exists, so rev 1's "moving T is
a (B) re-pin" and its Q5 have no subject.

## 6. The protecting comment, the check, the planted row

### 6.1 The comment (at `wf_loop_define`, above the LIM and stop-path lines; the owner's words quoted, as R-72's)
    /* THE STOP PATH'S BOUND, gcc arm of the window search's one loop (R-67,
     * R-69; tuning.md, the section R-69 adds). DO NOT FOLD IT INTO THE
     * LOOP'S LIMIT. The owner
     * asked for this note ("Add notes around that loop code if it passes so
     * it doesn't get edited away in the future", R-69). The loop runs P to
     * the STOP byte's bound and tests the WINDOW's bound at each stop, as
     * today's loop (the #else arm) does after its walk; it is written at
     * every site, where the two bounds are one too. Moving that bound into
     * the limit (`S + N - w`, R-67's first form) and dropping this test gives
     * the same answers and looks like a compare saved a stop. It is not: at
     * equal instructions a byte, gcc 15.2's layout of that form took 0.15 to
     * 1.84 more wrong branch guesses a stop on Zen 4 (lane r69why,
     * docs/dev/lanes/r69why_evidence/cause.md, "The cause, as checked"), up
     * to 1.27 times today's cycles on the 13 cells at one and two compares
     * (R-67's night: the same cause.md, its RESULTS table's night column);
     * this form has today's (R-69's timing,
     * docs/dev/lanes/r69time_result/README.md). BEFORE ANY CHANGE TO
     * ITS LOOPS, THEIR BOUNDS, THE HINT, THE #if OR THE MACRO, A NEW TIMING IS
     * OWED (R-69's rule, on the box it was taken on). THE LIMIT of the checks
     * that hold it (tests/memfn/wrap_shape_check.py's walk-loop form and its
     * planted row S6075): they read OUR TEXT, not what a later compiler does
     * with it; a gcc that folds the test itself turns nothing red (the
     * landing's stop-path listing, walk_bound.md §4.3, only reads it once).
     * SO A LATER COMPILER OWES A TIMING TOO, because the check reads our
     * text only. */
(r448 fix, R-10 items 1 and 2: the 1.27 clause names its 13 cells and cites cause.md; the later-compiler clause is added,
as §6.5 asked. The build's comment carries these words.)
The r69why report and its evidence directory LAND WITH R-69 (r454 F9's precedent: R-72 landed r70why's and r71c's), so every
path above is on main at landing; the timing lane names its result file, and the comment cites that file (not the rule).
The kit's spec section and the check's header carry the same LIMIT sentence.

### 6.2 The shape check: R-67's walk-loop form, its literal mended in two spans and one clause deleted (F4, F5, F9; FI-14)
**This check is the HARD gate on the bound (R-3 item 6): it reads OUR text, and S6075 must read DETECTED by it.** In
`tests/memfn/wrap_shape_check.py` (R-67's walk-loop form at 09465a29e, run by run_simd_floor.sh), `wl_gcc_arm`'s literal
changes in two spans and loses one clause (three changes, r447 FI-14), and every other clause stands (the whole-line literal with START, the for head, the hint, the
stop, `C =` and WT; the undo to the deny byte for byte; the corpus floors 214/104, re-pinned by the build; the witnesses):
- `lim` from d, not w: `f"{H}s + {H}n" if not d else f"{H}s + ({H}n > {d} ? {H}n - {d} : 0)"`, d from the walk macro's body
  (`WV_WALK`, as R-67's form already parses it);
- `if (!({bnd})) break; ` inserted after `{H}c = (size_t)({H}p - {H}s); `, bnd from the `#else` arm's own bound (`WL_ELSE`):
  `{H}c < {H}n` at w = 0, `{H}c + {w} < {H}n` at w > 0 (r447 F9 (a): `wf_bound` writes no `+ 0`).
- the bit-test clause (`if n >= 3: ...` mask) is deleted: the stop is the chain at every site (§3.1).
r447 CHECKS-1 applied exactly this mend to R-67's check: mend 8 of 8 witnesses GREEN, R-67's form (S6075's) 8 of 8 RED, the
fear-class edits F1-F6 and all four controls RED, the 365 covered census rows GREEN (DIRECTIONAL, proto). Independence
(r447 F9 (c)): d and w are read from the SAME artifact's walk macro and `#else` arm, never from the pattern: the witness
list names each witness's expected CLASS (d = 0 with w > 0, d > 0 with w > d, w = d > 0, w = d = 0, RAISE), and a witness whose
read class differs reports "witness lost its class", apart from "bound folded". R-67's six walk-loop witnesses stay:
`\d{8}` (d = 0, w = 7), `[a-z]{2}[A-Z]` (w = d = 2), `(?:[.!?])` and `[^ac]` (their bit-test substrings become the chain's,
`== 33 || == 46 || == 63` and `<= 96 || == 98 || >= 100`: §3.1), the mixed set `[\xbe\xc3\xc8-\xff]`, and the RAISE row
`\b[\xc7-\xff][A-Z]`; two are added, `[a-z][QXZ][a-z][a-z]` (d = 1, w = 3: the d > 0 LIM) and `[ab]|[cd]` (w = d = 0). Controls (each must be red, and each NAMES the witness class where it can bite, r447 F9 (b)): the
bound cut (w > d witness); LIM written with w (a w > d witness: at w = d the two LIMs are one text); the `#else` bound changed;
the block moved into the function body. The rev 1 `$CC -E -P` leg is DROPPED from this check (r447 F5): R-67's undo already
pins the `#else` arm byte for byte without a compiler; §4.2 keeps a preprocessed leg with the same flags on both sides.

### 6.3 The planted row: S6075 (confirmed by main, R-1 Q1)
`S6075-walk-loop-bound-folded`: two edits, both `memfn/src/window_find.c`:
- `SAB_BEFORE`/`SAB_AFTER`: the LIM line's `if (d > 0) kb_printf(&lim, ..., d, ...)` back to R-67's `if (w->chi) kb_printf(&lim,
  ..., w->chi, ...)`;
- `SAB_BEFORE2`/`SAB_AFTER2`: the stop path's `kb_printf` as ONE multi-line literal spanning BOTH its lines, the format AND its
  argument list, with `if (!(%s)) break; ` and its `bound.p` argument removed together (cut in the format alone, the arguments
  shift, the WT name prints as the bound and the generated C fails to compile: every suite red for the wrong reason, r447 F6).
The result is R-67's first form (r447 CHECKS-3: the planted source equals R-67's but a comment and the oom line; its emitted
text is R-67's), answer-identical (r447 sound: 82 w > d rows, 1.0M calls), so SAB_SUITES names the shape check alone,
SAB_EXPECT DETECTED. `SAB_REACH_EXPECT` asserts BOTH edits' output: at `\d{8}` (d = 0, w = 7) the lines
`*rx_mf1_l = rx_mf1_s + rx_mf1_n; for` and `rx_mf1_c = (size_t)(rx_mf1_p - rx_mf1_s); if (!(rx_mf1_c + 7 < rx_mf1_n)) break; if
RX_MF1_WT(`; at `[a-z][QXZ][a-z][a-z]` (d = 1, w = 3) the d > 0 LIM `*rx_mf1_l = rx_mf1_s + (rx_mf1_n > 1 ? rx_mf1_n - 1 : 0);
for`; plus a `SAB_REACH_POP` on the check's WITNESSES line. The lane runs the row once and the population scripts
(boilerplate). Cutting the bound ALONE is not the feared edit: at w > d it reads past the subject, which ASan sees (5 of 5
w > d rows) and the shape check's bound-cut control sees; the answer tests see it only by chance (1 of 5 rows, r447 SOUND-1).

### 6.4 R-67's riding rows at the re-base (F7, F8)
All of S5990..S5999, S6017 keep their ids (R-1 Q1; none is on main). Re-checked by grep at the re-base. Changes:
- **S5992** (`walk_loop_limit_past_the_end`): the plant keeps its reason under the mend (L + 1 reads S[N]); its REACH is re-aimed
  from the window-bound LIM to `*rx_mf1_l = rx_mf1_s + rx_mf1_n; for` at `\d{8}`.
- **S5990** (`walk_loop_condition_takes_clang`): its anchor, `gnuc_if[]`, goes (§4.1); re-anchored on `kit_compiler_block`'s
  condition string, the plant flips BOTH forms' blocks, so the row names both: SAB_SUITES the shape check (simdfloor) and
  landwalk (`tests/codegen/run_landmark_walk.sh` §5), REACH one line each (WL at `\d{8}`, PFWALK at an R-72 witness). One row,
  because the writer is one site.
- **S5994, S5998**: not carried (§3.1). With no bit test and no pair row, there is no T or bit-test deny to plant (F8).
- **S5991, S5993, S5995, S5996, S5997, S5999, S6017**: anchors 1 of 1 in both trees, REACH passes on the prototype (r447
  CHECKS-4); S6017 stays shape-only. The landing regenerates `tests/ci/cloud_mech_shards.tsv` (`make cloud-reweight KIND=mech`)
  rather than merging the lane's copy (r447 checks, PROBED).

### 6.5 The checks' LIMIT (said in the comment, the check, the spec)
They read the text pcrec emits. They cannot see a gcc that folds the bound itself, lays the loop out otherwise, or a new Zen
predictor: §4.3's listing is a one-time reading at the landing with no red condition, not a check, and a later compiler
owes a timing.

### 6.6 The family, and its one sentence (F26)
The request's "the same two for R-70's loop" is DISCHARGED by R-72 (D258 item 5): pf_walk_use's note (pffind.c, quoting the
owner), `tests/codegen/run_landmark_walk.sh` §5 with its LIMIT, and S6074. R-69 does not re-do it. The two protected forms
share ONE owed-timing sentence, in both notes and both spec sections, written by the R-69 landing (no emitted byte moves):
note form "BEFORE ANY CHANGE TO ITS LOOPS, THEIR BOUNDS, THE HINT, THE `#if` OR THE MACRO, A NEW TIMING IS OWED (<rule>'s
rule, on the box it was taken on)"; spec form "A change to its loops, their bounds, the hint, the `#if` or the macro owes a
new timing first". R-72's note ("EITHER LOOP, ITS HINT, ITS `#if` OR ITS MACRO") and tuning §2.66¶2 take it. The general form
(a declared table of protected forms read by one checker) is PLAN, filed as [PROTECTED-FORMS] with its trigger, the third
protected loop (R-2 item 7, F27 (2)).

## 7. The timing rule

**`docs/dev/lanes/r69time_rule.md` = `docs/dev/lanes/r67time_rule.md` VERBATIM** (main at c51bc6c0a, sha256
`f6b062c1d6dfe6f5e006dfb887ee365fa240c50d7ea9ddd3ba28054a4eb431ab`; its text is Appendix A), its AMENDED paragraph and every
clause included, **with exactly the edits D1 to D12 below and no other**. The list lane's report prints
`diff r67time_rule.md r69time_rule.md`, and its hunks must be these. Kept, word for word among the rest: "Different matches
between arms fail it, whatever the times."; "No pattern leaves the list and no cell is excluded after any time is read.";
"A text a pattern cannot have is missing and is not replaced"; "All marks hold, or the stratum FAILS. No exception is picked
from the run."; "If it and this page disagree, this page wins and the difference goes to main."; the null and VOID clause;
"O's artifact holds one byte walk loop".
- **D1 title:** "# r69time: the reading rule for the window search's one loop with its stop-path bound (R-69; FROZEN before any
  pattern of the list was timed)".
- **D2 authorship:** "Written 2026-12-30 by lane r67list, which did not build the loop. SEEN before it: ..." becomes written
  by R-69's list lane (its date), which did not build the loop; SEEN: R-67's timing result (`r67time_result/`), r69why's report
  and evidence, walk_bound.md revs 2 and 3, review r447 with its re-check (`fixind_rev2.md`); NOT seen: any time or instruction or jump count of R-69's text on any pattern
  of the list. The AMENDED paragraph stays verbatim and in force (the table walks are a null, `c` alone decides).
- **D3 under test:** "The default text of the kit's R-67 branch" -> "of the kit's R-69 branch (`lane/memfn-r69`: R-67 re-based,
  `kit_compiler_block`, the mend)"; "the window search's byte walk as one loop" gains "with its stop-path bound".
- **D4 population:** `r67list_evidence/fresh3.tsv` -> `r69list_evidence/fresh69.tsv` (walk_bound.md rev 3 §3.2), same columns
  and strata table; "commit `dec1063a3`" -> the rule's main commit; the columns line gains `d w bits` (§3.2, r447 FI-6).
  The population line's "190 patterns" and the table's `patterns` column become the draw's printed counts, and a short
  stratum (§3.2) gets one sentence under the table: "`<stratum>` is short: N of its quota; it is judged with the rows it
  has." (r447 FI-14).
- **D5 arms:** "O and N differ only by R-67's commits (R-68's limits are not in N)" -> "O and N differ only by the lane's
  commits: R-67's re-based, `kit_compiler_block` and R-69's". O is main at the merge base of `lane/memfn-r69` with main. ONE N
  arm (the lane's default): no T, no per-T arms (F12 (a), F14).
- **D6 before the timing:** after "clang -O2 and -O3 give equal object code for O and N." add: "Compile only, also: the object
  check (walk_bound.md rev 3 §4.2) runs; the stop-path bound listing (§4.3) and the x86 jump listing (§4.4) are printed and
  committed. A row the object check fails is a finding to main before the run. Neither listing blocks the run: a row the
  stop-path listing reads MERGED or UNREAD is counted and named, and the run goes ahead." (R-3 item 1, r447 FI-4: the rule now
  says what each does; rev 1's "the run does not start until main rules" stays withdrawn, F12 (b).)
- **D7 texts:** `r67list_evidence/texts3.py` -> `r69list_evidence/texts69.py` = texts3.py with `at` moved to the NEXT stretch
  (prose, source, log at 262144; records at 1862144; same PIN `dec1063a3`, same N 262144; `short` built the same way from
  them), hashes in `texts69.sha256`; "New stretches, neither u2time's nor loopwhy's" gains "nor R-67's"; the list lane checks
  that no 4 KB block of them equals a block of R-67's, u2time's or loopwhy's texts and prints the check.
- **D8 reported:** the Reported paragraph gains: "The w = d > 0 rows, the w > d rows (d = 0 and d > 0 apart), and R-67's former
  bit-test class (three or four compares within one 64-value span, by walk_bound.md rev 3 §3.2's definition) are each reported
  apart with their counts, never judged apart." (F1, F12 (c)).
- **D9 D233:** "A loss goes to the owner only with its exact cause read from the emitted code (D233)." gains: "Every cell over
  1.10, under HOLDS or FAILS, goes to main with D233's four parts: the emitted loop or instructions that cost more, the row that
  chose them, a check that changes one thing and moves the figure, and whether the same loss exists today on another route."
  (F25; rev 1's "where it is new" is withdrawn).
- **D10 outcomes:** "`c` HOLDS: the kit's row as designed, 1 to 4 compares." -> "`c` HOLDS: R-69 lands (walk_bound.md rev 3
  §5, §6 in the landing merge; code critic round r448)." "`c` FAILS: no row; today's loop stays." gains "(walk_bound.md rev 3
  §8)". "not R-67's" -> "not R-69's" in the `cover` sentence.
- **D11 the reader:** `r67list_evidence/verdict3.py TIMES.out fresh3.tsv` -> `r69list_evidence/verdict69.py TIMES.out
  fresh69.tsv` = verdict3.py with D8's report-apart lines added (their class from fresh69.tsv's `d`, `w` and `bits` columns,
  written at draw time, §3.2; never from a time, never from a build); `--selftest` 9 of 9 plus one case per D8 class, printed.
- **D12 the carried ruling (r447 FI-14):** "**Main ruled (2026-12-30, before any time was read): every loopwhy text stays
  judged, `dense` and `late` included; none is report-only.**" -> "**Carried from R-67's rule (main's ruling of 2026-12-30,
  before any time was read, holds for R-69 unchanged): every loopwhy text stays judged, `dense` and `late` included; none is
  report-only.**"
Everything else, the marks and their numbers included, is R-67's: R-67's mark 1 reads every text, made ones included, and
mark 3 bounds made cells at 5 % (this answers F16's concern about rev 1's T marks, which are gone).
- **VOID (F15):** one population, one null: VOID means the same list, texts and arms run again unchanged (the rule's own "the
  whole run is repeated unchanged"); a FAILS is never re-run. Nothing is re-read between runs (no T).
- **Window (F13):** 190 rows x 3 arms (O, N, O2) x 16 rounds = 9,120 programs; R-67's night MEASURED 9,120 programs in 332 s
  (36 ms a program, `r67time_result` README): about six minutes of a quiet window on the Linux box.

## 8. If the mend fails
The figures go back to main: the verdict, every cell over 1.10 with D233's four parts (its cause read from the emitted code, the
row that chose it, a check that changes one thing and moves the figure, the same loss on another route today), and the §4.3
and §4.4 listings beside them. Nothing lands; the text stays on lane/memfn-r69 (as R-67's on its lane), and the
`kit_compiler_block` commit, being byte-neutral, is main's to take or leave on its own. Main takes to the owner the form he
asked about ("Could it sit on a flag default off ?"): the default is today's text, and a bare `--memfn=walk-loop` turns on the
mended `#if` text (clang still unmoved); a different row kind (the `span-loop` kind), built only on his go (D77).

## 9. The standing questions
1. **Measurement regime: RELEVANT.** Every judged figure is throughput over 4 KB texts, find-all, gcc 15.2 -O2, Zen 4 (the Linux
   box), glibc. The cause is a branch PREDICTOR fact (r69why: not readable from the code), so another CPU can flip it both ways:
   the verdict claims Zen 4 only, and the comment says "on the box that took this one". arm64 gcc-16 keeps a second induction
   variable and keeps the bound at w = d > 0 (DIRECTIONAL): not judged.
2. **Independent control: RELEVANT.** The shape check's d and w come from the artifact's other arm and walk macro, and its
   witness classes from its own list, never from the kit's choice; the object check compares against main's build at the merge
   base; the stop-path listing compares two texts that differ only in the bound, and its reader's control is two planted
   listings (one merged, one kept) that share no source with any compiler (r447 FI-1); the byte-identity proof of §4.1 has a planted one-byte control; the draw excludes
   everything timed before, with planted-known controls on every named list; the list lane builds nothing and times nothing.
   Population counted by the rule and the reader (stratum sizes, class counts, K35). S6075's REACH asserts both of its edits.
3. **What moves on regeneration: NOT RELEVANT.** No table, data file or measured constant: the bit-test threshold is gone
   (§3.1). The `memfn` floor (27) is a literal the registry check holds.

## 10. Questions for main
Rev 1's Q1 (S6075, the R-67 ids) and Q3 (the shared `#if` constant in its own commit) are RULED (R-1 Q1; R-1 Q3 as refined by
R-2 item 7); Q2 (the 0.97 margin) has no subject (R-2 item 1); Q4 is RULED (R-1 Q4 as amended by R-2 item 6 and R-3 item 5).
- Q6 (rev 2): RULED by R-3 item 1: neither UNREAD nor MERGED blocks the run; both are counted and their rows named (§4.3, §7
  D6). Rev 3 asks nothing: R-3 rules that no further design round follows.

## 11. Changes

### 11.1 Rev 1 to rev 2 (review r447, as ruled in R-2)

| r447 id | disposition as ruled (R-2) | where rev 2 answers it |
|---|---|---|
| F1 | FIX-NOW: correct the sentence; test at every site, w = d included; w = d > 0 apart (R-2 item 2) | §2.2 "At w = d" (false sentence corrected, counts 280 / 3, the 3 ids), §2.1, §4.3 (census counts w = d), §7 D8 |
| F2 | FIX-NOW: count the compare on the stop path per function and inlined copy; w = d = 0 positive control; red on S6075 (R-2 item 3) | §4.3, prototype table; `r69d2_evidence/stoppath.py` |
| F3 | FIX-NOW: a listing, not a gate; say so (R-2 item 4) | §4.4 |
| F4 | FIX-NOW: §6.2 as the two-span mend of R-67's literal | §6.2 |
| F5 | FIX-NOW (text): same flags both sides, or drop and cite the undo | §6.2 (dropped from the check, the undo cited), §4.2 (same flags both sides) |
| F6 | FIX-NOW: REACH both edits; SAB_BEFORE2/AFTER2 span both lines | §6.3 |
| F7 | FIX-NOW: re-aim S5992's REACH; re-anchor S5990 with both forms named | §6.4 |
| F8 | FIX-NOW; no subject under R-2 item 1 | §6.4 "S5994, S5998" (one line), §3.1 |
| F9 | FIX-NOW (doc): `c < n` at w = 0; controls at a w > d witness; d is the kit's choice | §6.2 (bnd, controls naming their class, class read from the other arm) |
| F10 | FIX-NOW (doc): ASan and the bound-cut control; answer tests only by chance | §6.3 last sentence |
| F11 | FIX-NOW (doc): cite the eligibility, write the test as `d > 0` | §2.2 "Eligibility", "LIM"; §2.3; §6.3 |
| F12 | FIX-NOW: R-67's rule verbatim plus a diff list; the answer-fail clause kept (R-2 item 5) | §7 (D1-D11, the kept clauses), Appendix A |
| F13 | DOC: 20,320 not 20,300; identical N texts once; about 14,700 / 9-12 min | §7 "Window" (one N arm now: 9,120 programs, about 6 min) |
| F14 | FIX-NOW; no subject under R-2 item 1 | §7 D5 (one line: one N arm, no T to set, the timed text is the landed default) |
| F15 | FIX-NOW: first half stays (VOID re-runs the same list unchanged); second half no subject | §7 "VOID" |
| F16 | FIX-NOW (a), DOC (b, c); no subject under R-2 item 1 | §7 last paragraph before "VOID" (R-67's marks, made texts included, one line) |
| F17 | FIX-NOW: one draw, every input of seed and order written (R-2 item 6) | §3.2 |
| F18 | FIX-NOW: r69why's report and evidence land with R-69; figures re-pointed | §6.1 (the comment and the sentence after it), §5.2 ¶2 |
| F19 | FIX-NOW: READERS clause, PFWALK witness, red control (follows from F20/F27 (1), R-2 item 7) | §4.1 "D252's check follows from it" |
| F20 | FIX-NOW: byte identity over R-72's 684 (default, forced, denied) in the constant's own commit (R-2 item 7) | §4.1 "The commit moves no emitted byte" (and R-67's 606) |
| F21 | FIX-NOW (doc): floor 26 at main | §5.1 (26 -> 27, the two `pair` rows) |
| F22 | FIX-NOW: complete the D80 hunk list | §5.2 |
| F23 | FIX-NOW (doc) + Q5; the landing is an abi event, number at landing (R-2 item 8) | §5.3 (the reversal named, r454's ruling, abi_changelog reader; Q5 no subject) |
| F24 | DOC: cause by cause, what the mend mends; D257 item 2 | §1 "What the mend mends, cause by cause" |
| F25 | FIX-NOW: every cell over 1.10 carries D233's four parts | §7 D9, §8 |
| F26 | FIX-NOW (doc): the sibling discharged; one shared sentence | §6.6, §6.1, §5.2 |
| F27 | (1) FIX-NOW as Q3's own commit; (2) PLAN with its trigger (R-2 item 7) | (1) §4.1; (2) §6.6 and plan row [PROTECTED-FORMS] (docs/dev/plan.md, Backlog) |
| NOTED RULES-11 | views on Q1-Q4 | §10 (all four ruled or without subject); S6075 confirmed by R-1 Q1 |
| NOTED OBJECTS-2 | the BASE term needs a binary at the merge base | §4.2 "BASE (main at the lane's MERGE BASE, built for this)" |
| R-2 item 1 | the bit test leaves R-69 | §0, §3.1, §5.1, §6.2, §6.4, memfn/docs/ideas.md |
| R-2 item 8 | abi event, number at landing | §5.3 |
| R-2 "THEN" | a fresh critic re-checks rev 2; build after main's word; code round r448 | §7 D10 (r448) |

**By-id completeness check.** r447 lists 27 consolidated findings, F1 to F27, and two NOTED groups. Rows above: F1, F2, F3,
F4, F5, F6, F7, F8, F9, F10, F11, F12, F13, F14, F15, F16, F17, F18, F19, F20, F21, F22, F23, F24, F25, F26, F27 (27 of 27),
NOTED RULES-11 and OBJECTS-2 (2 of 2). The ones R-2 item 1 leaves with no subject, each answered in one line: F8 (§6.4), F14
(§7 D5), F15's second half (§7 VOID), F16 (§7), Q2 (§10), Q5 (§5.3). R-2 items 1 to 8 and its THEN: each mapped (items 2-7
through their findings). Nothing open but Q6 (§10), new in rev 2.

### 11.2 Rev 2 to rev 3 (r447's fix-induced re-check `fixind_rev2.md` and addendum 1, as ruled in R-3)

| id | disposition as ruled (R-3) | where rev 3 answers it |
|---|---|---|
| FI-1 | the census becomes a listing; drop "red on S6075"; a selftest of two small planted listings (one merged, one kept), nothing per compiler (item 1) | §0, §4.3 (status, texts: S6075 run dropped, selftest, w = d = 0 count reported only), §2.2, §6.1, §6.5, §9.2; `r69d3_evidence/stoppath3.py --selftest` |
| FI-2 | pair by the marked loop's index, as dup4.py (item 1) | §4.3 "Pairing by the marked loop's index"; stoppath3.py `verdict3` |
| FI-3 | MERGED dominates UNREAD; no more work on that reader (item 1) | §4.3 "The row"; stoppath3.py; prototype table (n0557, n0559) |
| FI-4 / Q6 | neither UNREAD nor MERGED blocks the run; both counted, rows named; say so in D6 (item 1) | §4.3 "What it does to the run", §7 D6, §10 Q6 |
| FI-5 | FIX-NOW: the r447 list read at the ref that holds it (item 2) | §3.2 Pins (`r447='c03b369ac'`), Exclusions |
| FI-6 | FIX-NOW: the three columns written at draw time (item 2) | §3.2 "Three columns written at draw time" (`d w bits`), §7 D4, D11 |
| FI-7 | FIX-NOW: p94 deleted, two comments re-worded, all four on §3.1's list (item 2) | §3.1; §12 unit B files |
| FI-8 | FIX-NOW: a witness carries its form, (d)'s control per form (item 2) | §4.1 "D252's check follows from it" |
| FI-9 | no constants; counts per macro at BASE, NEW equal to BASE, a floor above zero (item 3) | §4.1 proof "COUNTS, NO CONSTANTS" |
| FI-10 | a condition argument of NULL writes one arm; one writer of the `#define` line; a vector-level leg (item 3) | §4.1 API and leg 3, §2.3 PLACE CLAUSE |
| FI-11 | both arms are finished text before the first print (item 3) | §4.1 API (two strings, one `kit_out`, no callback) |
| FI-12 | DOC: name the population (item 3) | §4.3 "Population" |
| FI-13 | DOC: §5.2 names the §2.66 edit and test-spec-history (item 3) | §5.2 §2.66 line |
| FI-14 | DOC: three small text gaps (item 3) | §6.2 heading and sentence; §7 D4 (short stratum, counts); §7 D12 (the carried ruling) |
| FI-15 | part of the kit_compiler_block commit (item 3) | §4.1 "pffind.c's riding rows"; §12 unit A |
| FI-16 | NOTED: the merge is gated, not step (1) (item 4) | §2.3 build order; §12 unit B0 |
| R-3 item 5 | order: rev 3; then the list lane and the build side by side, `kit_compiler_block` first; then r448; builder blind to the draw | §12 (the build plan), §3.2 "One draw only" |
| R-3 item 6 | r448 is asked for the owner's comment, the S6075 check on OUR text (hard gate), the S-row anchors in pffind.c | §6.2 (hard gate), §12 unit R |

**By-id completeness check.** `fixind_rev2.md` lists 16 findings, FI-1 to FI-16. Rows above: FI-1, FI-2, FI-3, FI-4, FI-5,
FI-6, FI-7, FI-8, FI-9, FI-10, FI-11, FI-12, FI-13, FI-14, FI-15, FI-16 (16 of 16); Q6 with FI-4. Addendum 1's six blockers
(FI-1 to FI-6) are rows 1 to 6. R-3 items 1 to 6: items 1 to 4 through their FI rows, items 5 and 6 as their own rows.
Nothing is open: R-3 rules that no further design round follows, and §10 asks nothing.

## 12. The build plan (R-3 item 5; two lanes are briefed from this section alone)

**Order.** Rev 3 is committed (this lane). Then two lanes run SIDE BY SIDE: BUILD (units B0, A, B on `lane/memfn-r69`,
`kit_compiler_block` FIRST) and LIST (unit L on its own branch `lane/memfn-r69list`). Then unit P (the compile-only
pre-runs) and unit T (the timing) at BUILD's frozen tip with LIST's frozen files; then unit R, code round r448, on the
result, and the landing merge. D249's build go is R-3's ("Write rev 3, then BUILD (D249's go)"), quoted in each brief.

**Standing for both lanes.** The root scope mandate; BOILERPLATE.md; no PCRE2 source; gcc 15.2 on the Linux box decides
every verdict, Mac legs are DIRECTIONAL. D80: a caller-observable change carries its `docs/spec/` hunk in the same change.
D207: a kit byte move lands with its pins in the same commit. Row ids S5990 to S5999, S6017 and S6075 are re-checked free on
main by grep at the re-base (R-1 Q1).

**The blinding (R-1 Q4, R-2 item 6, R-3 item 5).** FROZEN TEXT = BUILD's tip sha at which N's artifacts are final (unit B DONE),
sent to main in BUILD's handback and recorded by main in the rulings file. Until main records it: BUILD does not read, fetch or
check out `lane/memfn-r69list`, `docs/dev/lanes/r69list_evidence/`, `r69time_rule.md` or LIST's report, and its brief says so;
LIST's branch is not merged into `lane/memfn-r69`. LIST builds nothing of R-69 and reads no time, instruction or jump count of
R-69's text (rule D2). After both are frozen, main merges LIST's branch into `lane/memfn-r69` for units P and T.

### Unit B0 (BUILD): R-67 re-based onto main
- **Files:** R-67's 34 commits from `lane/memfn-r67` (09465a29e design + rows; code 40810e1a3), re-based onto main; the merge
  commit 30e718ac6 drops. Conflicts resolved toward main (U3 is on main; R-72 is on main).
- **Checks:** `make`, `make strict` at the tip. Only the merge is gated (FI-16): `compiler_agnostic_check.py` (c) SITES may be
  red here (R-72's `#define PF_WALK_ROT_IF` is not in its list) until unit A. The ids S5990 to S5999, S6017 grepped: none on
  main.
- **Planted rows:** none new. **abi:** none. **Spec:** none yet (R-67's hunks land re-worded in unit B).
- **DONE WHEN:** the tip builds on the Mac (`CC=gcc-16`) and Linux, and the report names the tip sha and any conflict resolved.

### Unit A (BUILD): the `kit_compiler_block` commit, with its byte-identity proof (§4.1)
- **Files:** `memfn/src/kit_kb.c` (the writer, §4.1's signature and contract), `memfn/src/kit.h` (its declaration beside
  `kit_out`), `memfn/src/pffind.c` (`pf_walk_define` builds both arms into a buffer, one call; `PF_WALK_ROT_IF` deleted),
  `memfn/src/window_find.c` (`wf_loop_define` one call with `g` and `o`; `gnuc_if[]` deleted), `tests/memfn/
  compiler_agnostic_check.py` ((c) SITES names `kit_compiler_block` and `MF_NEEDS`; the READERS clause; (d)'s witnesses carry
  their form, a PFWALK witness added; its in-script controls), S5990's row file (re-anchored on the writer's condition string,
  §6.4), `memfn/src/CLAUDE.md` if a file's role line moves, `docs/dev/lanes/<build lane>_evidence/cblock_identity.txt`.
- **Checks and witnesses:** the proof of §4.1: legs 1 (R-72's 684 x {default, `--memfn=walk-rotated`, `--memfn=no-walk-rotated`}),
  2 (the 606 x {default, `--memfn=no-walk-loop`}) and 3 (the 606 at the vector level), 3,870 pairs, rc, stderr, `.c`, `.h`
  byte-equal with no normalisation; per-macro block counts NEW equal to BASE, floors above zero; the one-byte CONTROL red on
  exactly the rows BASE counts; `scripts/emit_sweep.py --ref-bin BASE --bin NEW`: 0 movers. `compiler_agnostic_check.py` green
  with its three in-script controls red. pffind.c's riding rows (FI-15): every row whose file names `pffind.c`, anchors 1 of 1
  (`python3 scripts/m6read_check_sab_anchors.py`) and `REACH_ONLY=1` at the commit. `tests/codegen/run_landmark_walk.sh` §5
  green (Linux; the Mac runs no tests/codegen script, K287).
- **Planted rows:** S5990 (`walk_loop_condition_takes_clang`, re-anchored; SAB_SUITES the shape check and landwalk, REACH one
  line each: WL at `\d{8}`, PFWALK at an R-72 witness), run once (`PCREC_BOXLOCK=0 bash tests/mech/run_sabotage_matrix.sh
  S5990`); `bash tests/ci/cloud_population.sh` and `python3 scripts/check_sab_reach_arms.py --selftest`.
- **abi:** NONE (no emitted byte moves; the proof is the evidence). **Spec:** none (no caller observes the writer).
- **DONE WHEN:** its own commit, the commit message saying "no emitted byte moves; R-72's owed-timing clause (pffind.c,
  'BEFORE ANY CHANGE ... ITS `#if`') is not triggered", `cblock_identity.txt` committed with command, counts and control, and
  every check above green.

### Unit B (BUILD): the mend, its checks, rows, spec and evidence
- **Files:** `memfn/src/window_find.c` (`wf_loop_define`: LIM from `w->off[w->stop_ix]` under `if (d > 0)`; the stop path's
  `if (!(%s)) break; ` over `bound.p` before the WT use, §2.3; the owner's comment §6.1 above those lines; `wl_bits` and its
  mask writer deleted, §3.1; the PLACE CLAUSE's vector-level WL by `kit_compiler_block` with `gnu_arm` NULL, §2.3),
  `memfn/src/options.def` (the one `walk-loop` row, §5.1), `tests/memfn/wrap_shape_check.py` (§6.2), `tests/memfn/timing/
  r67_census.py` (p94 deleted), `tests/axes/memfn_arm.py` and `tests/memfn/run_simd_floor.sh` (comments, §3.1), the rows
  S6075 (new), S5992 (re-aimed), S5994 and S5998 (not carried), `tests/ci/cloud_mech_shards.tsv` (regenerated, §6.4), the
  spec files of §5.2, `docs/spec/abi_changelog.md`, every abi reader found by grep (§5.3), `docs/dev/lanes/r69why_report.md`
  and `r69why_evidence/` (from `origin/lane/memfn-r69why` a0458d586; they land with R-69, §6.1), the listing's reader ported
  to x86 as `docs/dev/lanes/<build lane>_evidence/stoppath.py` (from `r69d3_evidence/stoppath3.py`, with an x86 planted pair),
  and `objcheck_cmd.sh` there (§4.2).
- **Checks and witnesses:** the SHAPE CHECK ON OUR TEXT IS A HARD GATE (R-3 item 6): `wrap_shape_check.py`'s walk-loop form green
  on its eight witnesses (R-67's six and the two of §6.2, each with its declared class) and the covered corpus rows (floors
  re-pinned), its four controls red, each naming its class; S6075 DETECTED by it. `make test` (async, Linux) green;
  `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` (a form fires in new places) with moved witnesses re-aimed;
  `python3 scripts/m6read_check_sab_anchors.py`; the registry floor check at 27; `make test-codegen`, registry, codegen and
  rxtsource suites (the abi row); `make test-memfn-stamps` and the simdfloor target; `python3 -I scripts/summary_lint.py
  --drift`; the bit-test grep of §3.1 at the tip (each remaining hit listed). The listing reader's selftest: its arm64 and x86
  planted pairs 2 of 2 each, and the Mac -O2 row of §4.3's table reproduced.
- **Planted rows and ids:** S6075 `walk-loop-bound-folded` (§6.3: two edits, SAB_BEFORE/AFTER the LIM line,
  SAB_BEFORE2/AFTER2 the stop path's `kb_printf` as one multi-line literal over format and arguments; SAB_SUITES the shape check;
  SAB_EXPECT DETECTED; SAB_REACH_EXPECT both edits' lines at `\d{8}` and `[a-z][QXZ][a-z][a-z]`; SAB_REACH_POP on the
  WITNESSES line); S5992 re-aimed (§6.4); S5991, S5993, S5995, S5996, S5997, S5999, S6017 kept, anchors 1 of 1 and REACH at the
  tip; S5994, S5998 not carried. Each added or moved row run once; `cloud_population.sh`, `check_sab_reach_arms.py
  --selftest`, and the row file names grepped across the tree (boilerplate). More than three rows go to ONE cloud `mechrows`
  run at the tip sha.
- **abi:** AN EVENT (§5.3: the landing adds macros WT and WL). The number is main's at landing (124 at this base; 125 is
  reserved for main's unit C). BUILD asks main for it and writes it only once main names it in the rulings file; BUILD never
  picks a number. Its readers are found by grep at the tip (§5.3: the `.abi` stamp, test expectations, every spec sentence,
  `abi_changelog.md`, the identity gate's (B) pin) and moved in the same commit as the bytes.
- **Spec hunk:** §5.2 in full: tuning.md's new section after §2.66 (the next free number), §2.43¶3c, §2.66¶2's shared sentence
  (with test-spec-history run, FI-13), registry.md §6¶8a/¶8b (floor 27), cli.md §2.4¶1 and §2.16¶1, match_api.md §6¶17, the
  stamp table, §6.3.10¶15, limits.md §8.3¶1, abi_changelog.md.
- **DONE WHEN:** every check above green on Linux at one tip sha; the sha sent to main as the FROZEN TEXT (the blinding,
  above); the report lists what is owed to units P and T. Nothing in unit B reads a time.

### Unit L (LIST, beside BUILD): the draw, the rule, the texts and the reader, frozen
- **Files (all under `docs/dev/lanes/`):** `r69list_evidence/fresh69.py` (§3.2: fresh3.py with exactly §3.2's hunks: pins with
  `r447='c03b369ac'` and `r69design=` rev 3's sha, seeds 69/69, the sha256 order key, the three exclusion lists, the columns
  `d w bits`, the extended plants), `fresh69.tsv`, `texts69.py` and `texts69.sha256` (§7 D7), `verdict69.py` (§7 D11),
  `r69time_rule.md` (Appendix A with D1 to D12 and no other edit), `r69list_report.md`.
- **Checks and witnesses:** fresh69.py's scratch-path counts printed first, the draw STOPS on a missing or empty one (§3.2);
  `check` PASS: every list has entries, 0 overlaps, `plants: N lists have a loop text, N planted patterns caught` with N >= 10,
  and the three fresh3.tsv plants caught by pattern, loop text and stop set; a row whose `d` or `w` reads `-` is counted;
  `diff fresh3.py fresh69.py` shows exactly §3.2's hunks; `diff r67time_rule.md r69time_rule.md` shows exactly D1 to D12;
  texts69's 4 KB block check against R-67's, u2time's and loopwhy's texts printed; `verdict69.py --selftest` 9 of 9 plus one
  case per D8 class.
- **Planted rows:** none (the planted-known controls are the draw's own, above). **abi:** none. **Spec:** none.
- **The freeze:** the rule, fresh69.tsv, texts69.py and verdict69.py committed and their sha256 in the report BEFORE any cycle is
  read; nothing is changed after. LIST sends main the commit sha and the four sha256 values; it does not send the list to BUILD.
- **DONE WHEN:** the commit holds the files above, the check and selftest outputs are in the report, and main has the sha.

### Unit P (after B and L are frozen): the compile-only pre-runs (no time is read)
- **Files:** `docs/dev/lanes/<run lane>_evidence/`: the object check's output (§4.2), the stop-path listing (§4.3) over the draw's
  WL rows and the 606, the x86 jump listing (§4.4) over the draw and covchoice's C67 losers.
- **Checks:** the rule's "Before the timing" (D6): O holds one byte walk loop; N holds `_WL(` at `c` rows and O's machine code at
  `table` and `five`; clang -O2 and -O3 object equality (§4.2). A row failing these is a finding to main before the run, the
  list unchanged. The two listings block nothing: MERGED and UNREAD counted and named.
- **abi / spec:** none. **DONE WHEN:** the three outputs are committed at BUILD's frozen sha.

### Unit T: the timing (`r69time_rule.md`, frozen)
- 190 rows (or the draw's printed count) x O, N, O2 x 16 rounds, about 9,120 programs, about six minutes of a quiet window on the
  Linux box (§7 "Window"); `verdict69.py TIMES.out fresh69.tsv`; a VOID repeats unchanged, a FAILS is never re-run; every cell
  over 1.10 goes to main with D233's four parts. The result file is what §6.1's comment cites (`r69time_result/README.md`).
- **DONE WHEN:** the verdict line and the result file are committed. HOLDS: unit R, then the landing. FAILS: §8.

### Unit R: code round r448, then the landing
- The pcrec-critic code round on the result, asked for (R-3 item 6): the owner's comment (§6.1), the check that reds on S6075
  (§6.2, the hard gate on OUR text), and the S-row anchors in pffind.c (unit A's FI-15 rows).
- The landing merge carries units A and B (A's commit kept as its own commit, byte-neutral), the r69why report and evidence,
  LIST's files and the timing result; main gives the abi number and runs the full gate.

## Appendix A. R-67's timing rule, verbatim (`docs/dev/lanes/r67time_rule.md` at main c51bc6c0a)

````text
# r67time: the reading rule for the kit's one-loop text (R-67; FROZEN before any pattern of the list was timed)

**AMENDED by main, 2026-12-30 about 11:30, before any time was read on any arm (the kit's review r425, LOOP-7):** R-67 leaves the
table walks as they are (today's table loop already takes one jump a byte), so the `table` stratum is no longer judged. It stays in
the list as a second null beside `five`: N's text for its rows equals O's, and a row that moved is a finding to main before the run.
Only stratum `c` decides. Where the page below says otherwise about `table`, this paragraph wins. The list file is unchanged.

Written 2026-12-30 by lane r67list, which did not build the loop. SEEN before it: loopwhy's results (a hand-made form on other
patterns) and the kit design's static counts (`docs/design/memfn/walk_loop.md` rev 1 on `lane/memfn-r67`). NOT seen: any time or
any instruction or jump count of the kit's text, or of any arm on any pattern below. The model is `loopwhy_rule.md` part 2,
second rule. A failed mark is a verdict.

## Under test
The default text of the kit's R-67 branch, compiled by gcc: the window search's byte walk as one loop.
**gcc 15.2 -O2 on the Linux dev box decides.** clang must have machine code equal to today's and is not timed.

## Population (frozen)
`r67list_evidence/fresh3.tsv`, 190 patterns, columns `id src cmps pattern_esc args stratum freq share`. `args` is `-` (default
flags) or `--no-captures`; each row is built `pcrec -p rx --features all ARGS`.

| stratum | patterns | judged |
|---|---:|---|
| `c1` `c2` `c3` `c4` (1 to 4 written compares) | 30 each, 120 | together, as `c` |
| `table` (6 or more written compares; the walk reads a table) | 60 | never (AMENDED): its text should not move |
| `five` | 10 | never; their text should not move (a second null) |

Classes were read from the emitted text of the pcrec of commit `dec1063a3`. A row whose class differs in the build timed stays,
is judged in the stratum listed, and is named. **No pattern leaves the list and no cell is excluded after any time is read.**

## Arms
- **O**: today's loop: pcrec built from the merge base of the kit's branch with main (main without the branch).
- **N**: the kit's branch, its default.
- **O2**: O built again. The null.

O and N differ only by R-67's commits (R-68's limits are not in N).

## Before the timing (no time is read)
For every row: O's artifact holds one byte walk loop; N's holds `_WL(` (`c`) or compiles to O's machine code (`table`, `five`);
clang -O2 and -O3 give equal object code for O and N. A row that fails is a finding to main before the run; the list does not change.

## Placements, rounds, figure (loopwhy's)
Four code placements each (16-byte steps), 16 rounds (four a placement), one process on one core, the first arm rotating
(`loopwhy_evidence/ptime.py`). A cell is (pattern, text, arm). Its figure: for each placement the lowest of its rounds, then the
mean of the four.

## Texts
- **Natural** (`prose log source records`, plus `short`): `r67list_evidence/texts3.py REPO DIR` at the pinned commit; its hashes are
  `texts3.sha256`. New stretches, neither u2time's nor loopwhy's.
- **Made** (`none late dense near freq`): the timing bundle's own maker, `u2time_bundle.py` `made()` (`lane/u2time-x86`, git blob
  `782e6176f1fd`), from O's walk (the `--memfn=no-walk-vector` spelling). A text a pattern cannot have is missing and is not replaced;
  the verdict prints the cell count of each text.
- `late` is one match behind 4 KB of non-matching text; `dense` is matches one after another.

## Null
Per judged stratum: the 95th percentile over its cells of how far O2 is from O. Over 3 %: that stratum is VOID and the whole run is
repeated unchanged. VOID is not FAILS. A FAILS is never re-run.

**An undecided cell** is one whose null pair is apart by more than 3 % (|log(O2/O)| > log 1.03). The label changes no mark: the cell
is counted like any other, and the listing and a total say how many there are.

## Marks (word for word loopwhy's; stratum `c`)
1. mean over patterns, N against O: no text above 1.00;
2. natural texts together at most 0.92, `none` at most 0.90;
3. natural cells above 1.10 of O: at most 2 %; made cells above 1.10: at most 5 %.

Natural = `prose log source records`; made = `none late dense near freq`; `short` is reported (median cycles a call), never judged.
All marks hold, or the stratum FAILS. No exception is picked from the run.

## Reported, never judged
**Main ruled (2026-12-30, before any time was read): every loopwhy text stays judged, `dense` and `late` included; none is report-only.**
Reported beside the verdict: the `five` stratum, short calls, undecided cells.

**Every cell over 1.10** is listed with its cycles for 4 KB before (O) and after (N), O2's figure, the range of the O and O2
placements, and `UNDECIDED` where it applies; each stratum also prints its mean cycles for 4 KB per text, O, N, O2. A loss goes to
the owner only with its exact cause read from the emitted code (D233).

## What the outcomes do
`c` HOLDS: the kit's row as designed, 1 to 4 compares. `c` FAILS: no row; today's loop stays.

Different matches between arms fail it, whatever the times. The `cover` cells are the switch's own run and rule,
not R-67's.

## The program that reads it
`r67list_evidence/verdict3.py TIMES.out fresh3.tsv` (`--selftest`: 9 of 9). Its input is `ptime.py`'s line format with arms
`O N O2`. Its last line is `VERDICT c=..`. If it and this page disagree, this page wins and the difference goes to main.
````
