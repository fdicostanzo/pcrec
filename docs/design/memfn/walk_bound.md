# The window search's one loop for gcc, with its stop-path bound kept (R-69, the mend of R-67)

**Status: PROPOSED rev 2** (lane r69d2, 2027-01-01, off main c51bc6c0a, abi 124; rev 1 f1de0fd1f by lane r69d). Design
only: no kit source changed, no kit built, nothing timed. Rev 2 answers main's critic round r447
(`docs/dev/reviews/2027-01-01-r447-memfn-walkbound-design.md`) by its dispositions as ruled in `docs/dev/lanes/r69d_rulings.md`
R-2 (and R-1 as R-2 amends it); §11 maps every finding to its answer. Request: R-69 (`memfn/docs/requests.md`, its three
sections, binding). Cause: lane r69why (`docs/dev/lanes/r69why_report.md`, `r69why_evidence/` on `origin/lane/memfn-r69why`
a0458d586; both LAND WITH R-69, §6.1). Base design: R-67's `docs/design/memfn/walk_loop.md` rev 2.2 on `lane/memfn-r67`
(09465a29e; code 40810e1a3), which this note AMENDS and does not restate. Rulings: D249 (the build go), D252 (one text, no
compiler in a table), D155 addendum 1 (no `#if` in a function that does work; review r454 F1), D207, D233, D77, D258. Marks:
READ (from a text or machine code), MEASURED (a figure someone's run recorded), DIRECTIONAL (a Mac hand probe, gcc-16 16.2
arm64; never a verdict), PROPOSED. Rev 2's own probes: `docs/dev/lanes/r69d2_evidence/` (DIRECTIONAL, run on r447's prototype
binaries `proto/mend` = rev 1 §2.3 on 40810e1a3, and `proto/r67` = R-67 as built = S6075's planted form; no kit was built).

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
- **The stop-path bound census (§4.3).** Counts the bound's compare and branch ON THE STOP PATH, per function and per inlined
  copy, from the listing; the w = d = 0 rows are its positive control (it must read "merged" there), and it reads red on
  S6075's object. Prototype here: on gcc-16 arm64 -O2 it reads the bound KEPT on 80 of the 82 w > d rows (2 UNREAD, 0 merged),
  MERGED on 252 of the 280 w = d = 0 rows, and S6075's object red on 80 of 82. The x86 jump scan is a LISTING, not a gate (§4.4).
- **Rows, abi, spec (§5).** One row, `walk-loop` (deny): the `memfn` floor 26 -> 27. The landing adds macros WT and WL: an abi
  event (it reverses R-67's "abi: none", by r454's ruling for R-72); the number is main's at landing (125 is unit C's).
- **Protection (§6).** The owner's comment at the writer; R-67's shape-check literal mended in two spans; S6075 planting R-67's
  fold with both edits asserted; R-67's riding rows re-aimed; one owed-timing sentence shared with R-72's form.
- **Timing (§7).** R-67's rule VERBATIM (Appendix A) plus a diff list; "Different matches between arms fail it, whatever the
  times" kept; arms O, N, O2 on the one draw; about 9,120 programs, about six minutes.
- **If it fails (§8).** The figures go back with D233's causes; the text stays on the lane; main takes an off-by-default form
  to the owner.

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
  C67 losers (compile only) is owed with the census; their timing is §7's (they are not in the draw: seen patterns).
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
  re-derives the limit on some rows (checked by §4.3's census).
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
  (r447 F1). What gcc does with it (DIRECTIONAL, gcc-16 arm64 -O2, `r69d2_evidence/stoppath_mend_O2.txt`, the census of §4.3):
  - w = d = 0 (280 of 365 covered rows): the bound `c < n` is implied by `P < S + N` only for a pointer that started inside the
    subject; gcc MERGES it into a compare the loop already has on 252 rows (no branch of its own on the stop path; r447 V-A:
    `beq` becomes `bls` in rx_search, one `csel` more in rx_next), KEEPS a compare and branch of its own on 10 (c0004 c0040
    c0069 c0070 c0124 c0127 c80436 c80468 c80469 c80490: e.g. c0127 `(*UCP)\b\d` keeps `cmp x1, x2; bls` before the TEST's
    first load, gcc carrying C in a register of its own), and 18 are UNREAD by the prototype.
  - **w = d > 0, the class reported apart (3 of 365: c0084 `[aeiou0-9_]{2}[A-Z]` and n0535, d = w = 2; n0553, d = w = 1):**
    the LIM clamp `(N > d ? N - d : 0)` hides the implication from gcc, so the stop path gains add, cmp and a branch on 3 of
    3 (READ: c0084 `add x2, x6, x4; cmp x1, x2; bls`; census KEPT 3 of 3). This is the mend's full stop-path price at rows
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
- In the tree, the build's order: (1) R-67's 34 commits re-based onto main (one is a merge, 30e718ac6, which a rebase drops);
  (2) the `kit_compiler_block` commit (§4.1) with its proof; (3) the mend, its checks, rows, spec and evidence (one commit
  or a run of WIP commits squashed at merge: a byte move lands with its pins, D207). U3 being on main, the WL pair of R-67 §4's
  PLACE CLAUSE (one `#undef`/`#define` of WL at a vector level, a byte copy of the `#else` line) is the build's to write, with
  simdfloor's check, as R-67 §4 specifies; it too goes through `kit_compiler_block`'s `#else` arm text, never a second copy.

### 2.4 Considered and not taken
- **The stop-path bound over the pointer** (`P < B`, B = `S + N - w` precomputed): might save arm64's second induction
  variable, but it is not the program r69why checked, and the verdict is x86. Untimed; D77.
- **`__builtin_expect` moves**: refuted as the cause (r69why P1, P2).
- **No test at w == d**: see §2.2 (R-2 item 2).

## 3. The bit test leaves R-69; the one draw

### 3.1 Deleted (R-2 item 1, main's ruling: T = none, not by a draw)
R-69's build does NOT carry, from R-67's branch: `wl_bits` and its mask writer (the stop set is the compare chain at every
covered site, as `wl_stop` writes it below three compares today); the bit-test clause of the shape check's literal (§6.2);
the rows S5994 (`walk_loop_bit_mask_member_lost`) and S5998 (`walk_loop_candidate_as_chain`); R-67's spec sentences on the bit
test (§5.2). No row `walk-loop-bits`, no threshold T, no calibration draw, no second population. Main's reasons (R-2 item 1):
it loses at three compares; at four the reading is 0.870 against 0.915 for compares, a lead of about 5 % that does not pay for
a second row, a calibration draw, a two-population job and a landing that differs by outcome (D77); PR4 expected no more than
"roughly even" at four. The figures and the idea: `memfn/docs/ideas.md`, "2027-01-01 — the window search's one loop: the stop
set as one bit test at four compares", trigger "a measured loss at a four-compare site". Sites that were bit-test candidates
(91 of the 365 covered census rows: 43 at three compares, 48 at four) are chain sites; §7 reports them apart.

### 3.2 The one draw (F17; the list lane writes it, builds nothing, times nothing)
The list lane commits `docs/dev/lanes/r69list_evidence/fresh69.py` = r67list's `fresh3.py` (committed on main) with ONLY the
changes below, and its report shows `diff fresh3.py fresh69.py` with exactly these hunks. Every input is written here:
- **Pins.** `REFS['main']` = the main commit the rule is written at (the list lane names its sha in the rule's first line);
  `REFS` gains `r67design='09465a29e'` (R-67's branch, design + rows), `r69design=` the commit of this rev 2, and
  `r69why='a0458d586'`. `REPO`, `PCREC` (pcrec built at `REFS['main']`, default flags), `TMP` as fresh3's (env, the list lane's
  scratch). `shares()` reads `SAMPLE_REF` at `REFS['main']`.
- **Candidate space.** `classes(seed=69)` (fresh3: 67) and the shape sampler `random.Random(69)` (fresh3: 3); `PLAIN`,
  `GROUPED`, the corpus candidates (every `pattern ` line of `tests/**/*.rxt` at `REFS['main']`, sorted by path) and
  `classify()` unchanged. classify reads the walk from main's text (`_WV(` in the default artifact; the loop of
  `--memfn=no-walk-vector`), which main has (U2); it does NOT read WL (main has none: r447 RULES-11 Q4). Candidacy for R-67's
  former bit-test class, reported apart only, is computed from the stop set by the definition written here: the stop set's
  written compares are 3 or 4 AND its members or its non-members lie within one 64-value span (R-67's `wl_bits` test, read as
  a definition and never from a kit text); the reader counts them per stratum.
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
  `r447` = every string of the r447 review file and its critic texts at `REFS['main']` (as fresh3's `design` list reads a
  markdown file), and `r69design` = the strings of this note, `r69why_report.md` and `r69why_evidence/cause.md` at their refs.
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
  committed and their sha256 recorded BEFORE any cycle is read (R-1 Q4 as amended by R-2 item 6: the list lane may start once
  rev 2 is checked).

## 4. D252: one text; clang's machine code today's

### 4.1 One compiler-block writer, `kit_compiler_block`, in its own commit before the build (F20, F27 (1), F19; R-2 item 7)
The artifact is one text for every compiler; the `#if defined(__GNUC__) && !defined(__clang__)` line stands at file scope in a
macro's define only (D155 add. 1, r454 F1); no row, option, condition or limit of the kit or pcrec names a compiler (D252
ruling 3). Two forms write such a block today (R-72's PFWALK, `pf_walk_define` in memfn/src/pffind.c, condition
`PF_WALK_ROT_IF`; R-67's WL, `wf_loop_define`, condition `gnuc_if[]`). They get ONE writer (memfn/src/kit_kb.c, declared in
kit.h beside `kit_out`):

    /* One arm's body of a compiler block: everything after `#define NAME(PARAMS) `, its newline included. */
    typedef int (*kit_arm_fn)(void *ctx, int gnu, mf_sink *o);
    /* THE ONE COMPILER BLOCK (D252 ruling 1, D155 add. 1, r454 F1): writes, and nothing else,
     *   #if defined(__GNUC__) && !defined(__clang__)\n#define NAME(PARAMS) <arm(ctx, 1)>#else\n#define NAME(PARAMS) <arm(ctx, 0)>#endif\n
     * The condition is this function's own static string, the only compiler test in kit text but targets.c's MF_NEEDS. */
    int kit_compiler_block(mf_sink *o, const char *name, const char *params, kit_arm_fn arm, void *ctx);

- PFWALK: name `<UP>_MF<h>_PFWALK`, params `S, N, LO, T`, arm = `pf_walk_loop`'s macro branch with `rot = gnu` (the branch stops
  printing `#define ... ` itself). WL: name `rc->WL`, params `S, N, C, F` over the site's names, arm 1 the gcc text `g`, arm 0
  the `#else` text `o`. `PF_WALK_ROT_IF` and `gnuc_if[]` go. The PLACE CLAUSE's vector-level WL pair and D252's processor-arm
  observation are later callers or a second condition argument, not a second mechanism.
- **The commit moves no emitted byte, and that is its proof** (designed here, run by the build): BASE = pcrec at the commit's
  parent (the re-based R-67 tip), NEW = pcrec at the commit, one box, one build of each (the Mac or Linux: the bytes pcrec
  writes do not depend on the compiler that will read them). Leg 1: R-72's 684 timed rows (`docs/dev/lanes/r71_evidence/
  time/pop.tsv`, each with its own encoding and flags columns) x {default, `--memfn=walk-rotated`, `--memfn=no-walk-rotated`}
  = 2,052 emits a binary. Leg 2: R-67's census (`tests/memfn/timing/u2time_pop.tsv`, 606 rows, its `args` column) x {default,
  `--memfn=no-walk-loop`} = 1,212 emits. Each pair: rc equal, stderr equal, `.c` and `.h` byte-equal with NO normalisation
  (the commit is not an abi event). Printed per leg and arm: compared, equal, differ, and the rows whose text holds the
  condition line (expected: leg 1 default 684, forced 0, denied 0; leg 2 default 365, deny 0; a count off its expectation is a
  population that no longer reaches the writer, K35, and FAILS). PASS = differ 0 over 3,264 pairs and every count as expected.
  CONTROL (must be red): the same run with NEW built from the commit plus a one-byte plant in the writer's condition string
  (`scripts/borrowtree --patch`) differs on exactly the condition-holding rows (684 + 365) and on no other. Plus
  `scripts/emit_sweep.py --ref-bin BASE --bin NEW` over its pinned streams: 0 movers ([BSWEEP]). The record (command, counts,
  control) is committed as `docs/dev/lanes/<build lane>_evidence/cblock_identity.txt` and the commit message says:
  "no emitted byte moves; R-72's owed-timing clause (pffind.c, 'BEFORE ANY CHANGE ... ITS `#if`') is not triggered".
- **D252's check follows from it (F19).** R-67's `tests/memfn/compiler_agnostic_check.py` (lands with R-69) clause (c) SITES
  names `kit_compiler_block` (kit_kb.c) and targets.c's `MF_NEEDS`; a new READERS clause lists every call of
  `kit_compiler_block` by (file, enclosing function), found by grep of the writer's name, and requires each to be a FORM WRITER
  in the check's own declared list {`wf_loop_define`, `pf_walk_define`}; a call anywhere else (a row array, a decision or
  options file, any other function) is red. Clause (d) ("sizes read the whole text") gains a PFWALK witness (an R-72 row of
  run_landmark_walk.sh) beside its WL witnesses. In-script controls, each red: a synthetic source calling the writer from a row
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

### 4.3 The stop-path bound census (F2; compile only, BEFORE any time is read; gcc 15.2 -O2 and -O3 on Linux decides)
Rev 1's census compared NEW's object with S6075's, whose texts differ also in LIM, so it could not go red (r447 F2: 82 of 82
differ). Rev 2 counts the PROPERTY itself, on a pair of texts that differ ONLY in it (r447 lesson 2):
- **Texts, per covered row:** SUBJ (the artifact as emitted, default); CUT (SUBJ with the gcc arm's `if (!(BOUND)) break; ` cut,
  nothing else: LIM, START, the hint and WT stay); MARK (CUT with `__asm__ volatile ("WLCOPY"); ` in the cut's place). Each is
  compiled `gcc OPT -S` (never assembled: the marker is a listing token).
- **Copies:** per function F of MARK's listing, copies(F) = markers in F (a function that inlines WL k times holds k).
- **Byte loops and stop paths (the reading):** a byte loop is a byte load and, within 8 instructions, a conditional branch that
  jumps back (the stop path starts at its fallthrough) or jumps forward while a branch within 11 instructions jumps back (the
  stop path starts at its target). Its SIGNATURE is the compares between the load and that branch, each reduced to its
  immediates, with the branch's condition (pointer steps scheduled into it, register choice and the `ands`/`tst` spelling move
  with register pressure alone). Its stop path runs, in listing order, up to the first load or unconditional jump; `sb` counts
  its conditional branches (x86: `j<cc>`, not `jmp`; arm64: `b.<cc>`, `cbz`, `cbnz`, `tbz`, `tbnz`).
- **The count:** in F, the WL signatures are those of MARK's byte loops whose stop path holds the marker. SUBJ's and CUT's
  loops of those signatures are paired in listing order; a pair KEEPS the bound iff SUBJ's `sb` exceeds CUT's. F keeps it iff
  at least copies(F) pairs do. A row is KEPT iff every F with copies keeps it, MERGED iff one does not, UNREAD where no loop
  holds the marker or the pair counts differ (UNREAD is never a pass: it is counted and listed).
- **Red:** a w > d row that reads MERGED (gcc folded or merged the window's bound at some copy: PR2's risk). Each red row is a
  finding to main before the run (R-67's rule: "the list does not change"), with its listing lines. UNREAD rows are listed
  apart with their count; main decides whether an UNREAD w > d row blocks the run.
- **Positive control (must read "merged"):** the w = d = 0 rows. Their bound is implied by the loop's own limit for a pointer
  that started inside the subject, and gcc merges it on most; the census prints their MERGED count, and the control is red
  when it is 0 (a counter that cannot say "merged" proves nothing at w > d). **Red on S6075's object:** the census run with
  SUBJ = S6075's artifact (R-67's form: LIM at the window, no test; CUT = SUBJ, the marker where R-67's text has its WT use)
  must read MERGED on every w > d row it reads, and this run is part of the census's output.
- **Reported apart:** the w = d > 0 rows (expected KEPT: §2.2), the w = d = 0 rows' KEPT list, and per-stratum counts.
- **Prototype (this lane; `r69d2_evidence/stoppath.py`, arm64 listings, gcc-16 16.2, on r447's prototype binaries; DIRECTIONAL):**

  | subject, level | w > d (82) | w = d > 0 (3) | w = d = 0 (280) |
  |---|---|---|---|
  | mend, -O2 | KEPT 80, UNREAD 2 (n0536, n0539) | KEPT 3 | MERGED 252, KEPT 10, UNREAD 18 |
  | mend, -O3 | KEPT 62, UNREAD 20 | KEPT 3 | MERGED 245, KEPT 9, UNREAD 26 |
  | S6075, -O2 | MERGED 80, UNREAD 2 (red on 80 of 82) | MERGED 3 | MERGED 262, UNREAD 18 |
  | S6075, -O3 | MERGED 80, UNREAD 2 (red on 80 of 82) | MERGED 3 | MERGED 258, UNREAD 22 |

  What it shows on the Mac: the counter can say "merged" (252 of the control), reads red on S6075's object, and reads the
  bound kept on every w > d row it reads at -O2; a whole-function count is NOT enough (the first prototype,
  `stopbound.py`, read c80410's rx_next_n "merged" because gcc rebuilt the match loop after the cut; the structural reading
  reads it kept). What only Linux x86 can show: gcc 15.2's own layout (the verdict's compiler), the x86 reading of the same
  rules (movzbl/movzx loads, `j<cc>`), and the UNREAD shapes of x86 listings. The builder ports `stoppath.py` to x86 (the
  reading's rules are written above for both) and first reproduces the arm64 table on the Mac as its self-test.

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
- `tuning.md` §2.66 (R-72's): ¶2's owed-timing sentence becomes the shared one (§6.6). No byte of R-72's form moves.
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
     * to 1.27 times today's cycles on natural text (R-67's night,
     * docs/dev/lanes/r67time_result/cells.tsv); this form has today's (R-69's
     * timing, docs/dev/lanes/r69time_result/README.md). BEFORE ANY CHANGE TO
     * ITS LOOPS, THEIR BOUNDS, THE HINT, THE #if OR THE MACRO, A NEW TIMING IS
     * OWED (R-69's rule, on the box it was taken on). THE LIMIT of the checks
     * that hold it (tests/memfn/wrap_shape_check.py's walk-loop form, the
     * census of walk_bound.md §4.3 at the landing, planted row S6075): they
     * read OUR TEXT, not what a later compiler does with it; a gcc that folds
     * the test itself turns nothing red. */
The r69why report and its evidence directory LAND WITH R-69 (r454 F9's precedent: R-72 landed r70why's and r71c's), so every
path above is on main at landing; the timing lane names its result file, and the comment cites that file (not the rule).
The kit's spec section and the check's header carry the same LIMIT sentence.

### 6.2 The shape check: R-67's walk-loop form, its literal mended in two spans (F4, F5, F9)
In `tests/memfn/wrap_shape_check.py` (R-67's walk-loop form at 09465a29e, run by run_simd_floor.sh), `wl_gcc_arm`'s literal
changes in exactly two spans, and every other clause stands (the whole-line literal with START, the for head, the hint, the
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
predictor: §4.3's census is a one-time reading at the landing, not a standing check, and a later compiler owes a timing.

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
clause included, **with exactly the edits D1 to D11 below and no other**. The list lane's report prints
`diff r67time_rule.md r69time_rule.md`, and its hunks must be these. Kept, word for word among the rest: "Different matches
between arms fail it, whatever the times."; "No pattern leaves the list and no cell is excluded after any time is read.";
"A text a pattern cannot have is missing and is not replaced"; "All marks hold, or the stratum FAILS. No exception is picked
from the run."; "If it and this page disagree, this page wins and the difference goes to main."; the null and VOID clause;
"O's artifact holds one byte walk loop".
- **D1 title:** "# r69time: the reading rule for the window search's one loop with its stop-path bound (R-69; FROZEN before any
  pattern of the list was timed)".
- **D2 authorship:** "Written 2026-12-30 by lane r67list, which did not build the loop. SEEN before it: ..." becomes written
  by R-69's list lane (its date), which did not build the loop; SEEN: R-67's timing result (`r67time_result/`), r69why's report
  and evidence, walk_bound.md rev 2, review r447; NOT seen: any time or instruction or jump count of R-69's text on any pattern
  of the list. The AMENDED paragraph stays verbatim and in force (the table walks are a null, `c` alone decides).
- **D3 under test:** "The default text of the kit's R-67 branch" -> "of the kit's R-69 branch (`lane/memfn-r69`: R-67 re-based,
  `kit_compiler_block`, the mend)"; "the window search's byte walk as one loop" gains "with its stop-path bound".
- **D4 population:** `r67list_evidence/fresh3.tsv` -> `r69list_evidence/fresh69.tsv` (walk_bound.md rev 2 §3.2), same columns
  and strata table; "commit `dec1063a3`" -> the rule's main commit. A short stratum (§3.2) is named with its count.
- **D5 arms:** "O and N differ only by R-67's commits (R-68's limits are not in N)" -> "O and N differ only by the lane's
  commits: R-67's re-based, `kit_compiler_block` and R-69's". O is main at the merge base of `lane/memfn-r69` with main. ONE N
  arm (the lane's default): no T, no per-T arms (F12 (a), F14).
- **D6 before the timing:** after "clang -O2 and -O3 give equal object code for O and N." add: "Compile only, also: the object
  check (walk_bound.md rev 2 §4.2) and the stop-path bound census (§4.3) run, and the x86 listing (§4.4) is printed." The
  rule's own "A row that fails is a finding to main before the run; the list does not change." governs both (rev 1's "the run
  does not start until main rules" is withdrawn, F12 (b)).
- **D7 texts:** `r67list_evidence/texts3.py` -> `r69list_evidence/texts69.py` = texts3.py with `at` moved to the NEXT stretch
  (prose, source, log at 262144; records at 1862144; same PIN `dec1063a3`, same N 262144; `short` built the same way from
  them), hashes in `texts69.sha256`; "New stretches, neither u2time's nor loopwhy's" gains "nor R-67's"; the list lane checks
  that no 4 KB block of them equals a block of R-67's, u2time's or loopwhy's texts and prints the check.
- **D8 reported:** the Reported paragraph gains: "The w = d > 0 rows, the w > d rows (d = 0 and d > 0 apart), and R-67's former
  bit-test class (three or four compares within one 64-value span, by walk_bound.md rev 2 §3.2's definition) are each reported
  apart with their counts, never judged apart." (F1, F12 (c)).
- **D9 D233:** "A loss goes to the owner only with its exact cause read from the emitted code (D233)." gains: "Every cell over
  1.10, under HOLDS or FAILS, goes to main with D233's four parts: the emitted loop or instructions that cost more, the row that
  chose them, a check that changes one thing and moves the figure, and whether the same loss exists today on another route."
  (F25; rev 1's "where it is new" is withdrawn).
- **D10 outcomes:** "`c` HOLDS: the kit's row as designed, 1 to 4 compares." -> "`c` HOLDS: R-69 lands (walk_bound.md rev 2
  §5, §6 in the landing merge; code critic round r448)." "`c` FAILS: no row; today's loop stays." gains "(walk_bound.md rev 2
  §8)". "not R-67's" -> "not R-69's" in the `cover` sentence.
- **D11 the reader:** `r67list_evidence/verdict3.py TIMES.out fresh3.tsv` -> `r69list_evidence/verdict69.py TIMES.out
  fresh69.tsv` = verdict3.py with D8's report-apart lines added (their class from fresh69.tsv's columns and the stop set, never
  from a time); `--selftest` 9 of 9 plus one case per D8 class, printed.
Everything else, the marks and their numbers included, is R-67's: R-67's mark 1 reads every text, made ones included, and
mark 3 bounds made cells at 5 % (this answers F16's concern about rev 1's T marks, which are gone).
- **VOID (F15):** one population, one null: VOID means the same list, texts and arms run again unchanged (the rule's own "the
  whole run is repeated unchanged"); a FAILS is never re-run. Nothing is re-read between runs (no T).
- **Window (F13):** 190 rows x 3 arms (O, N, O2) x 16 rounds = 9,120 programs; R-67's night MEASURED 9,120 programs in 332 s
  (36 ms a program, `r67time_result` README): about six minutes of a quiet window on the Linux box.

## 8. If the mend fails
The figures go back to main: the verdict, every cell over 1.10 with D233's four parts (its cause read from the emitted code, the
row that chose it, a check that changes one thing and moves the figure, the same loss on another route today), and the §4.3
census and §4.4 listing beside them. Nothing lands; the text stays on lane/memfn-r69 (as R-67's on its lane), and the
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
   base; the census compares two texts that differ only in the bound, with a positive control that must read "merged" and a
   planted-form run that must read red; the byte-identity proof of §4.1 has a planted one-byte control; the draw excludes
   everything timed before, with planted-known controls on every named list; the list lane builds nothing and times nothing.
   Population counted by the rule and the reader (stratum sizes, class counts, K35). S6075's REACH asserts both of its edits.
3. **What moves on regeneration: NOT RELEVANT.** No table, data file or measured constant: the bit-test threshold is gone
   (§3.1). The `memfn` floor (27) is a literal the registry check holds.

## 10. Questions for main
Rev 1's Q1 (S6075, the R-67 ids) and Q3 (the shared `#if` constant in its own commit) are RULED (R-1 Q1; R-1 Q3 as refined by
R-2 item 7); Q2 (the 0.97 margin) has no subject (R-2 item 1); Q4 is RULED (R-1 Q4 as amended by R-2 item 6). New:
- Q6: an UNREAD w > d row of the census (§4.3; 2 of 82 at -O2 and 20 of 82 at -O3 on the Mac prototype): does it block the
  run until read by hand, or is it listed and the run goes ahead? The design lists it and asks main before the run.

## 11. Changes from rev 1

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
