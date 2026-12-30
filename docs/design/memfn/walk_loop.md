# The window search's loop as ONE loop for gcc, both forms in the text, chosen by `#if` (R-67)

**Status: PROPOSED rev 1** (lane r67design, 2026-12-30, off main 129b49c1d). Design only; the code is a later unit. Go: D249
(`byte-loop-gcc: yes`, the owner's build go). Request: R-67 (`memfn/docs/requests.md`, binding). Evidence:
`docs/dev/lanes/r67design_evidence/` (prototypes made by text from main's own default artifacts; their numbers are
the Mac's, gcc-16 16.2 arm64 and Apple clang 21, counts only, never times). Reads with: D240 add. 1-3,
`walk_vector.md` rev 4.1 §0 (the walk macro, U2', on main) and §0.5 (U3's redefinition, built, not on main),
`docs/dev/lanes/loopwhy_report.md` and `loopwhy_rule.md`.

## 0. The design in one page

- **The text.** Where the walk macro `<UP>_MF<h>_WV` stands today (U2'), the kit writes two more file-scope macros: the
  window's TEST `<UP>_MF<h>_WT(S, N, C)`, and the whole LOOP `<UP>_MF<h>_WL(S, N, C, F)`, defined twice, by an `#if`
  whose one condition is `defined(__GNUC__) && !defined(__clang__)`. The gcc arm is one loop: a pointer runs over the
  stop's position, "not a stop" is hinted usual and goes round, a stop sets C and asks the test. The other arm is
  today's loop, token for token. The statement names `<UP>_MF<h>_WL(..)` in place of its `for (;;) { .. }`.
- **Clang (and any compiler that is not gcc) is unmoved by construction:** it preprocesses the `#else` arm, which is
  today's tokens; the census proves tokens and machine code at -O2 and -O3 (§5).
- **Where:** every E-find site the walk slot `walk-fn` wraps whose walk tests 1 to 4 compares, or reads B-walk-table's
  table; 572 of the 605 population sites. Five compares keep today's text (the frozen rule, gcc's bit-test fold). The
  hop by a table (`\b(\w\w)\b`, D-hors) is NOT covered (§3).
- **With U3:** U3 lands after. Under a vector level its bracket B writes one more `#undef`/`#define` pair, of WL, whose
  `#define` line is OFF's `#else`-arm line byte for byte, so both compilers take today's two-step loop around the vector
  walk. C18 admits that second pair; U3's yardstick denies the three level rows, not `walk-vector` (§4).
- **Cost:** +614 to +722 bytes an artifact (median 636), not growing with the window; no abi step (D207).
- **The finding that changes R-67's done-when (§8.3):** the `cover` cells fail on ONE pattern, `\b(\w\w)\b`
  (3.72 of today; the other 11 at 0.94 to 1.01), which R-67's loop does not run. Question `r67-cover-c15` to main.

## 1. Goals, priority order, non-goals

1. **gcc: about one taken jump a byte** on text without a match and on near misses, at every covered site (the frozen
   rule's marks, loopwhy_rule.md part 1 and 2, on patterns never used before; §8). Benefits: every gcc caller.
2. **clang and every other compiler: the machine code of today**, equal at -O2 and -O3 over the census (§5).
3. **Answers equal** in every arm: each form by its own compiler and each forced under the other (§6).
4. **Bounded size:** the bytes added do not grow with the window (§7; D240 add. 2's cap edge).
5. **U3 still composes,** narrowly (§4).
Conflicts: 3 over all; then 2 over 1 (a gcc gain never buys a clang move); then 4 over the choice of spelling (§2.3).
**Non-goals** (R-67 NOT ASKED): anything for clang; any SIMD level (U3's); any other loop (E-stmt walks, D-hors's
hop, B-pair, B-memchr, B-fn); the table floor of 6 (R-62; [TABLE-FLOOR]); a public flag.

## 2. The text (R-67 item 1)

### 2.1 As emitted, at `\b(\d{4})\b`, `--no-captures`, prefix `rx` (prototype `emit/d4_qs.c`)

At file scope, in E-find's define, directly after the walk macro's line (which does not change):

    #define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) while (rx_mf1_c < rx_mf1_n && !(((rx_mf1_s[rx_mf1_c] >= 48 && rx_mf1_s[rx_mf1_c] <= 57)))) rx_mf1_c++; 
    #define RX_MF1_WT(rx_mf1_s, rx_mf1_n, rx_mf1_c) ((rx_mf1_c < 1 || (rx_mf1_s[rx_mf1_c - 1] <= 47 || ...)) && ... && (rx_mf1_c + 4 >= rx_mf1_n || ...))
    #if defined(__GNUC__) && !defined(__clang__)
    #define RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) { const unsigned char *rx_mf1_p = rx_mf1_s + rx_mf1_c, *rx_mf1_l = rx_mf1_s + (rx_mf1_n > 3 ? rx_mf1_n - 3 : 0); for (; rx_mf1_p < rx_mf1_l; rx_mf1_p++) { if (__builtin_expect(!(((*rx_mf1_p >= 48 && *rx_mf1_p <= 57))), 1)) continue; rx_mf1_c = (size_t)(rx_mf1_p - rx_mf1_s); if RX_MF1_WT(rx_mf1_s, rx_mf1_n, rx_mf1_c) { rx_mf1_f = 1; break; } } } 
    #else
    #define RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) for (;;) { RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) if (!(rx_mf1_c + 3 < rx_mf1_n)) break; if RX_MF1_WT(rx_mf1_s, rx_mf1_n, rx_mf1_c) { rx_mf1_f = 1; break; } rx_mf1_c++; } 
    #endif

and in the statement, in place of today's `for (;;) { RX_MF1_WV(..) if (!(..)) break; if (..) { rx_mf1_f = 1; break; } rx_mf1_c++; } `:

    ... size_t rx_mf1_c = rx_mf1_lo; int rx_mf1_f = 0; RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) rx_mf1_f ? rx_mf1_c : (subject_length); })

- **The `#if`** stands at file scope, in the DEFINE sink's text, ahead of the matcher function, as U2's macro line does
  (walk_vector.md §0.1 "Home"). It is never inside a function body: the USE sink writes mid-line in the statement,
  where no directive can stand, and C18's leg (d) (`routing_shape.py`'s COND, over every body) reds a conditional
  directive in a body. D155 add. 1 ("A function that does work never contains `#if`") holds; the emitted file already
  carries file-scope `#if` lines of pcrec's own (`#if __has_attribute(noclone)`).
- **The name it defines** is `<UP>_MF<h>_WL` (both arms define it, with the same parameter list). `<UP>_MF<h>_WT` is
  defined unconditionally, once. Neither is a stamp (walk_vector.md §0.1: function-like, no pcrec macro is named
  `<UP>_MF<digits>`).
- **The condition** is R-67's, whole: clang defines `__GNUC__` too, so `!defined(__clang__)` excludes it; a compiler that
  defines neither (or both) gets the `#else` arm, today's loop. A compiler that claims `__GNUC__` without being clang
  (a classic Intel compiler) takes the gcc arm; its answers are the same (§6), its speed is not judged here.

### 2.2 What each arm leaves (the contract is today's)

Today: C advances to the least candidate at or past C whose stop holds and whose window test holds, F = 1; else F = 0
and C is not read (the statement's value is the miss). The gcc arm: P runs from S + C + d (d the stop's offset) to the
last place a candidate's stop can sit, L = S + (N - w) + d where `C + w < N` is today's bound (written `N > w ? N - w : 0`;
d <= w because the stop is a core position). A byte that is not a stop goes round under the hint; at a stop,
C = P - S - d and the test is asked; a pass sets F = 1 and leaves; the end leaves F = 0. So F, and C where F = 1, are
today's. At d < 0 the limit is written `N > w - d ? N - (w - d) : 0` so no pointer below S is formed (9 of 605 sites have
d != 0, all positive). RAISE is written before the use, as before.

### 2.3 Why this spelling (call it Qs), not loopwhy's arm Q, measured

loopwhy's arm Q, the form R-67's figures were taken on, rewrites the window test over the pointer (`p[-1]`,
`(size_t)(e - p) <= 4`). Qs keeps the test as the kit writes it today, over C, in its own macro WT, which both arms name.

| measured on the Mac (gcc-16 -O2 arm64 unless named) | Q | Qs (proposed) |
|---|---|---|
| bytes added, 605 population sites: median / worst (`stage1.txt`) | 548 / 2,526 | 636 / 722 |
| bytes added, `(?:[aeiou0-9_][A-Z]){1000}\s` at `--window-search-width=4095` (`cap.txt`) | 257,048 | 679 |
| gcc-16 `-Wall -Wextra -Werror` (the harness's own GENCFLAGS, `-O1 -std=gnu11 -Wall -Wextra -Werror`) | red on 59 of 61 (an unused end pointer) | clean, 61 of 61 |
| hot loop, every 5th site (121): smallest back loop holding the byte load (`hot.txt`) | | equal to Q on 118; +1 or +2 instructions on 3 |
| taken branches a byte in that loop (both) | 1 | 1 |
| `\b(\d{4})\b` hot loop, by hand from objdump: today 12 instructions, 3 taken jumps a byte | 8, 1 | 9, 1 |

- **Size decides it.** Q writes the test twice; at a wide window that is a quarter-megabyte (the example would cross the
  500,000-byte code cap and ship as the VM: D240 add. 2's case, made wide). Qs's cost is a constant (§7).
- **One text of the test.** The kit renders the test once, by today's writers; Q needs a pointer mode in every writer
  that reads C (loads, both edge guards, the vector span's call, an expression floor), a second text that can drift.
- **The price, named (D233):** at the 3 sites the hot loop grows, the test reads C itself (`\b\w\b`'s left guard
  `C < 1`; `(?m)\s$`'s right guard `C + 1 >= N`; `\b(\d{4})\b`), and gcc keeps C as a second counter beside P, one
  add a byte (`c0005`: `mov x2, x0` / `add x0, x2, #1` in the loop). On x86 that can be loopwhy's "fifth step" (1.56
  cycles a byte, report §Cause 3). 27 of 605 sites have such a guard. **Fallback, U1b (only if §8's part 1 shows it on
  x86):** those sites alone write the two guards over the pointer (`(size_t)(P - S) < k`, `(size_t)(E - P) <= k`), a
  mode of the two guard writers only. Question `walk-loop-spelling`.

### 2.4 Hygiene (walk_vector.md §0.2's rule, extended)

Every argument is a plain name, the site's own (`<H>s`, `<H>n`, `<H>c`, `<H>f`): the identity substitution, as WV's.
The gcc arm declares `<H>p` and `<H>l` in a block of its own; no E-find name uses `_p` or `_l` (`wf_rc_init`'s list), so
`-Wshadow` is clean (61 of 61). WT's body is the test writer's output whole, outer parentheses included, so the use is
`if <UP>_MF<h>_WT(..) {` and expands to today's `if (..) {`. Free names inside WT (an expression floor `<H>fl`, a vector
span's `<H>vs<j>`, run-compare words) resolve at the use, where today's statement declares them. WT's body holds no
newline and no `#` (the kit fails the define otherwise, as for WV).

## 3. Where it applies (R-67 item 3)

The new row `walk-loop` holds where ALL hold, over the plan (never the text): the slot `walk-fn` holds (E-find, a WALK
pick, no fused row, the stop reads no host table: SLOT-1); the search row is B-walk with `kit_set_cmps` 1 to 4, or
B-walk-table; the stream row is the plain resume (`C++`, not S-shift); the bound is `C + w < N` with w >= 0; and
`--memfn=no-walk-loop` is not given. Counted over u2time's population (606 rows, main 129b49c1d, `stage1.txt`):

| site shape | sites | R-67 | why |
|---|---|---|---|
| B-walk, 1 / 2 / 3 / 4 compares | 30 / 186 / 78 / 71 | one loop | the frozen rule's population (loopwhy_rule.md, second rule): 120 of 120 at one jump |
| B-walk, 5 compares | 33 | today's | the first rule FAILED there: gcc folds five compares into one bit test and drops the hint (`[jkxzq]`) |
| B-walk-table (6 or more compares) | 207 | one loop, `<H>st[*<H>p]` | the cure's own form ("one loop, table test", 4,038 to 4,133 cycles for 4 KB where today is 4,038 to 4,175); judged in R-67's own run (§8), never assumed from loopwhy |
| no walk (`n0528`) | 1 | none | |
| D-hors (`\b(\w\w)\b`'s hop by a table) | not in the population | NOT covered | its resume is `C += sh[b]`, not one byte; the one loop is a one-byte walk. The cure put one step in place of the hop: 12,326 cycles against today's 5,521 and groups-on's 20,480, so the hop is part of the loss, not all of it (D249: told to him as not solved). Its own item. |
| B-memchr, B-pair, B-fn (fused), E-stmt walks (`pf_walk`) | | not covered | no byte loop of this shape; E-stmt is R-67's NOT ASKED |
| bound `C <= N` (no core offset >= 0) | 0 | today's | no population; declined by the predicate, counted by the census |

## 4. How it composes with the walk macro and with U3 (R-67 item 2)

- **The extent.** D240 add. 1's macro WV names the walk alone. WL names the whole loop: walk, bound, test and resume.
  So the chosen-between text is the loop, and the test sits in a third name, WT. WV is unchanged and still named by
  the `#else` arm, so the walk macro's rule, its literal shape and its census (U2') are untouched below WL.
- **Order: R-67 lands first, then U3** (R-67: "it goes AHEAD of U3's landing"). U3's text was built against main
  without WL; it re-bases onto R-67 and re-pins.
- **What U3 writes, at a site where a level renders.** Bracket B today (§0.5): the selector `<H>wv`, then
  `#undef <UP>_MF<h>_WV` / `#define <UP>_MF<h>_WV(S, N, C) C = <H>wv(S, N, C);`. Under R-67 gcc's arm never names WV,
  so the vector walk would be dead text for gcc. Bracket B therefore adds, after that pair, a SECOND pair:
  `#undef <UP>_MF<h>_WL` then OFF's own `#else`-arm line, `#define <UP>_MF<h>_WL(S, N, C, F) for (;;) { <UP>_MF<h>_WV(..) .. }`,
  byte for byte. Both compilers then take today's two-step loop around the vector walk. Prototyped
  (`u3comp.txt`): 61 of 61 artifacts, gcc-16 and clang both preprocess to the loop calling `<H>wv`, no one loop left,
  `-Wall -Wextra -Werror` clean, answers equal to main's default. Choice of shape: (P2) the copy of OFF's line, rather
  than a third arm or a new flag macro: the lint compares two existing lines, and it adds no new directive kind.
- **What C18's lint and legs see (U3 re-words and re-pins, by the order above):**
  - EXCLUSIVITY: the WL pair is admitted ONLY as `^#undef (?P<n>[A-Z_][A-Z0-9_]*_MF[0-9]+_WL)$` followed by a line
    EQUAL to the line after the `#else` of OFF's WL block for that name, and only where the same artifact's inserted
    text also holds that site's admitted WV pair. R-67's own `#if`/`#else`/`#endif` lines are OFF text, never inserted,
    so the lint does not see them.
  - Leg (b) (preprocessed diff, run with `$CC`, gcc on the box): OFF's statement line expands to the one loop and ON's
    to the two-step loop, so add. 3's one-substitution test would fail. Leg (b) reads OFF through its `#else` arms
    (OFF with each WL block's `#if defined(__GNUC__) && !defined(__clang__)` line replaced by `#if 0`, a text edit
    counted per site), then applies add. 3's substitution unchanged.
  - Leg (c): unchanged (the WV selector is still wholly inserted).
  - Leg (d): its amended clause names `_MF[0-9]+_W[VLT]\b` in place of `_WV\b`; its COND check already reds an `#if`
    in a body. This is narrower than "any `#define` in a body", as add. 3 asked.
  - Spec hunks U3 re-words: tuning.md §2.43¶4's new sentence ("redefined after its function by one bracketed pair")
    becomes two pairs; limits.md §8.3¶1 and match_api.md §6.3.10¶8 count the second pair's bytes as guarded.
  - Sabotage U3 adds (its own ids, from main): the WL pair's `#define` differing from OFF's `#else` line by one byte; the
    WL pair without the WV pair; both red by the lint, answers unchanged.
- **U3's x86 yardstick once R-67 is in.** D240 add. 3 compares the artifact at T with the walk rows against it without
  them, `--memfn=no-walk-vector`. After R-67 that deny also takes away WL (§9: it empties the slot WL hangs on), so
  it would mix two causes on gcc. The yardstick becomes `--memfn=no-walk-vector-w16,no-walk-vector-w32,no-walk-vector-q16`
  (every level row denied, the slot kept): at T with gcc it is R-67's one loop, "the loop the default ships then"
  (R-67 FACT); with clang it is today's loop, as before. U3's rule names this spelling before its data is seen.

## 5. Clang unmoved: the census (R-67 item 4)

- **Tool:** `tests/memfn/timing/r67_census.py`, made from `u2p_census.py` (its readers, cuts and verdict line, through
  `u2time_lib.py`), with two arms and no FUNC control: OLD = `--memfn=no-walk-loop`, NEW = the default, one pcrec
  binary, the same basename per row (emit_sweep's `-o` trap), equal-length paths (Mach-O install names).
- **Today anchored at today's tree (the U2NOW lesson, walk_vector.md §0.4 erratum).** OLD is not a reading from another
  build: the census first requires OLD byte-identical to the BASE commit's default artifact, per row, the base built by
  `scripts/borrowtree --ref <base> --build`. A row whose OLD differs is a STOP (the deny no longer restores today), not
  an exclusion; so the reference can neither drift nor go vacuous.
- **Proof 1, tokens:** `clang -E -P` of OLD and NEW, the same C token stream (Apple clang arm64 and `-target
  x86_64-apple-macos` on the Mac; clang 21.1.8 on the box). **Proof 2, machine code:** clang -O2 and -O3, objdump with
  addresses and branch-target offsets cut (u2p_census's cut): NEW equals OLD on every compared row. A mover is a STOP
  and goes to main with its pattern, cell and diff.
- **gcc's movers, LISTED** (R-67 "the movers on gcc listed"): gcc-16 -O2/-O3 on the Mac, gcc 15.2 -O2/-O3 on the box,
  every compared row with its id, site shape and compare band in `movers.tsv`. Expected: every compared row moves
  (prototype: 61 of 61 at both levels). A covered row that does NOT move on gcc is listed as a finding (the hint or the
  loop lost), not passed.
- **Compared** iff NEW holds `_WL(`, OLD does not, the diff is the declared shape (§9's check), and both build.
  **Floor (K35):** the Mac 572 (the population's covered sites, `stage1.txt`; the 33 five-compare rows and n0528 are
  listed with their reason); x86 572 plus the bench rows that hold `_WL(` (counted by the job before the census, and
  `--floor` checked against that count, u2p_census's rule). Cells: (box, compiler, level), each judged alone.
- **Prototype (every 10th site, 61 rows, `stage2_Qs.txt`):** tokens equal 61 of 61 on both clang targets; machine code
  equal at clang -O2 and -O3, arm64 and x86, 61 of 61 in each of the four cells; gcc-16 moved 61 of 61 at -O2 and -O3.

## 6. Answers (R-67 item 5)

| arm | compiler | which loop | how it is asked | where |
|---|---|---|---|---|
| gcc's own | gcc | one loop | the default | `make test` on the box (the harness compiles with `$CC`) |
| clang's own | clang | today's | the default | the harness corpus with `CC=clang` on the box |
| today's under gcc | gcc | today's | `--memfn=no-walk-loop`, the test-only deny row | `make test-axes` (the kit's denies are an axis kind, `memfn_arm.py`; the row is classified there in the same change, or the sweep reds) |
| one loop under clang | clang | one loop | `GENCFLAGS=-U__clang__` over the harness (test side, no product flag) | the harness corpus with `CC=clang GENCFLAGS='-O1 -std=gnu11 -Wall -Wextra -Werror -U__clang__'` |

The census tool adds an answer leg over its population with made subjects (find-all, 404 subjects a row), all four
arms against gcc's OLD. Prototype (`stage2_Qs.txt`): 61 of 61 rows, all five arms equal (gcc-16 -U__GNUC__ also,
beside the deny); both forced arms checked to have taken the other loop (the one loop's limit name in the
preprocessed text, or its absence). `-U__clang__` with Apple clang's headers and `-Wall -Wextra -Werror` is clean;
with clang on glibc's headers it is the build's first check (a red there moves that arm to the `#if 1` text edit,
counted per site).

## 7. Size (R-67 item 6; D240 add. 2)

- **Bytes added an artifact (Qs, prefix `rx`, handle 1; `stage1.txt`):** median 636, least 614, worst 722, over 605
  sites (the prototype rewrote the 33 five-compare sites too; the build does not). It is the four heads, the `#if`
  lines, the gcc arm's loop and a copy of the STOP's test (the walk's, not the window's), so it grows with the stop's
  set only: 722 at the widest stop, 679 at a window of 2,000 positions. Read at the canonical two-byte prefix every size
  decision reads (limits.md §8.2¶1); two-digit handles add the extra digits of each of the eight name uses.
- **Near the cap.** At the default options no population artifact is near a cap. The add. 2 witness
  (`(?:[aeiou0-9_][A-Z]){1357}\s`, `--window-search-width=4095`) crosses already at main (it ships as the VM);
  R-67 moves the edge by about 680 bytes more. D240 add. 2 accepts that at the shipped limit (limits.md §8.4¶4a); a
  pattern that crosses with NO non-default option comes back to main. The census job checks that, over the corpus
  at default options: every artifact whose engine, scan or size rung differs between the default and
  `--memfn=no-walk-loop` is listed, and the expected count is 0.

## 8. Timing (R-67 item 7)

### 8.1 Part 1 first, any time; part 2 after 01:00

The rule is loopwhy_rule.md's SECOND rule, its marks word for word: part 1 (exact counters, jumps taken and
instructions a byte; may run in the day on main's box, no quiet gate) and part 2 (cycles, quiet box, after 01:15).
Arms: O = `--memfn=no-walk-loop` (today), N = O built again (the null), Q = the default (R-67's own text, the kit's
build, never a hand edit); F is not an arm. Four code placements each, as loopwhy's.
- **Population, unseen:** at least 120 patterns, FROZEN in a committed list before any is run, in none of loopwhy's
  fresh/fresh2, u2time's, loopmend's, findwhy's, capnight's or the bench's lists, nor any loop text seen there; drawn
  from the corpus first, then made like fresh2. Stratified, reported per stratum and judged on the whole: 1 to 4
  compares (at least 80) and B-walk-table (at least 40); 10 five-compare patterns reported beside it as a second null
  (their text does not move). Texts: new stretches of the five natural kinds and the bundle's made ones.
- **Part 1 also decides U1b (§2.3):** the 27 edge-guard sites' class in the population is reported apart; if their
  mean instructions a byte under Q exceed O's on `none`, U1b is built before part 2 and part 1 is run again.
- The list, the job and its key are main's (x86, its box); the Mac gives no gcc verdict.

### 8.2 The `cover` cells, on lane/capu4d4

Main merges lane/memfn-r67 into lane/capu4d4 and re-runs the switch's section 6 (`capnight_evidence/night.py`) with
the `sp` arm built from the merged tree, the same 12 cells, texts and layouts as 2026-12-30.

### 8.3 What the 2026-12-30 night already says about those cells (`cover_cells.txt`)

`pass1.tsv.gz`, regime N (no match), cycles, groups-on against today, the 12 `cover` cells:

| cell | ratio | cell | ratio | cell | ratio |
|---|---|---|---|---|---|
| `(?'n'a)` | 0.979 | `(\d{4})-(\d{2})-(\d{2})` | 1.009 | `(a){2,2}c` | 1.003 |
| **`\b(\w\w)\b`** | **3.722** | `((?!a)z)` | 0.959 | `((?<!a)z)` | 0.958 |
| `(\bcat\b)+` | 0.944 | `(ab)` | 0.966 | `(a)(b)` | 0.975 |
| `(?<nnn..>a)` | 0.982 | `a(\Qb+c\E)d` | 0.976 | `(a)(?:b)(c)` | 0.990 |

The row's mean, 1.091 (geometric), is this one pattern: without it 0.976. R-67's loop does not run there (§3: the
hop). So no R-67 text can make `cover` N pass; it can only keep the other eleven where they are. Main's question
`r67-cover-c15` (§12). The guards are a separate row: `\b(\d{4})\b` (g64) is the loop's (cure 12,033 to 4,032);
`([^a-z ])` (g63, 4 compares) and `([aeiou])[bcdfg][hjklm]..` (g58, g59) lose to the compares, not the loop (cure:
8,031 and 8,215 with the one loop, 4,038 and 4,127 with a table), which is [TABLE-FLOOR]'s question (R-67 FACT).

## 9. Pins (R-67 item 8)

- **abi: none** (D207). The change is search-program text: no entry, symbol, `rx_info` member or stamp moves (WL and WT
  are no stamps), and the `#if` block is the program's, as U2's macro was (r415 F8: U2' was no abi step).
- **(B): re-pinned** to the landing's last `src`/`memfn` commit at the same abi, where the call-free corpus moves.
  Every other pin the bytes move is re-pinned in the same commit (Q36): rxt pins, size rungs, codegen expectations;
  readers found by grep of `_WV`, `#if`, `#else` and `#endif` over `tests/` and `scripts/` (first list:
  `run_facts_checks.sh`'s [facts-decisions] exemption extends from `_WV` to `_WL`/`_WT`, walk_vector.md §0.7 item 12;
  `enc_hot_loop.py`, `run_partlayout.py`, `captures/split_check.py`, `code_undef_live`'s population 0; `u2p_census.py`
  runs NEW with `--memfn=no-walk-loop` from here on).
- **The row:** `MF_OPT("walk-loop", MF_OPT_DENY, MF_B_ANY, MF_L_SCALAR, ..)` in `memfn/src/options.def`, the change's
  OFF arm (D144 item 4); denied, the artifact's bytes are the build before's (U2''s), at every setting and target.
  Its class is R-67's "test-only"; D195's rule gives a caller-facing deny to a mechanism that can be slower, and part 2
  allows cells over 1.10 (question `walk-loop-deny-class`). [KIT-DENY-CLASS]'s trigger fires: considered, not bundled.
  `walk-vector`'s deny still empties the slot, so it now also removes WT and WL: its caller line ("the build before's,
  byte for byte") means the build before U2'.
- **The shape check:** `tests/memfn/wrap_shape_check.py` gains the form `walk-loop`: per site the default-vs-deny diff
  is exactly the WT line, the five lines of the `#if` block in that order, and the use in place of the loop; undoing
  it (WT's body back for its use, the `#else` arm's body back for WL's use) gives the deny's text byte for byte; the
  gcc arm is the design's literal spelling from the WV body's stop test and the bound; a WL use at a five-compare walk
  is red. `walk-vector`'s arm then runs on `--memfn=no-walk-loop` against `--memfn=no-walk-vector`, its shape unchanged.
- **Spec hunks (D80), in the build's change:** `docs/spec/tuning.md` a new §2.66 "The window search's loop is one loop
  under gcc (the kit deny `--memfn=no-walk-loop`, no bit)" (the rule and the `#if`, what it gains, where it can be
  slower, answer-identical, no stamp, no abi event) and its contents line; `registry.md` §6, the `walk-loop` row and the
  `memfn` section's floor; §2.43¶3c's list of scalar rows. No match_api.md or limits.md change (limits.md §8.4¶4a is
  general already).
- **Sabotage, from main's ids S5990-S5999:**

| id | plant | net (and why only it) |
|---|---|---|
| S5990 | the condition loses `&& !defined(__clang__)` | the clang census (machine code moves) and the shape; answers unchanged |
| S5991 | the gcc arm drops `__builtin_expect` | the shape alone (answers and clang unchanged; the timing would see it) |
| S5992 | the gcc arm's limit one byte too far (`N - w + 1`) | gcc answers (`make test`; a window read past N) |
| S5993 | `C = P - S` with no `- d` | gcc answers at d != 0 sites (9 in the population; one corpus witness named) |
| S5994 | the `#else` arm's test written inline in place of the WT use | the shape alone (tokens and code equal) |
| S5995 | the predicate admits five compares | the shape's band clause |
| S5996 | the deny not read | the shape check's (a): a deny that moves no artifact that holds the call |
| S5997 | the `#if` block written through the USE sink | C18 leg (d) and the compile |

Each row is run once at the lane's sha (`run_sabotage_matrix.sh ID`); more than three go to one cloud `mechrows` run.
S5998 and S5999 stay free (U1b's guard mode, if built).

## 10. The standing questions

1. **Measurement regime:** RELEVANT. Every count here is the Mac's static code (gcc-16 arm64, Apple clang), a forecast
   only. The verdict's regime is loopwhy's: x86 Zen 4, gcc 15.2 -O2 deciding, throughput over 4 KB texts of the
   five natural kinds and the made ones, the lowest of rounds a placement then the mean of four placements. -O3 is read
   beside (loopwhy: it reads like -O2). Another regime could flip the spelling (§2.3's fallback) but not the clang half.
2. **Independent control:** RELEVANT. Clang: OLD is the deny, itself proven byte-identical to the BASE build's default
   (no shared source with NEW's writer); the token proof is the preprocessor's, not the kit's. gcc: the movers are
   expected, so the control is the null pair O/N of part 2 and the made texts' known matches. The shape check's spelling
   comes from this page, not the kit. K35: the floors in §5, counted by the job from the population before the census.
3. **What moves when data is regenerated:** RELEVANT. No table or calibration is added; the compare band (1 to 4,
   then 5) reads `kit_set_cmps`, which moves only with the stop set. Regenerating the population re-counts the floors.

## 11. The units (R-67 item 9)

- **U1 (kit; S to M): the text, the row and its checks.** `ren_loop[]` in `window_ren.c` (one row, `walk-loop`, walked
  by `kit_walk` after `ren_fn[]`; the plan gains `.loopslot`); the use in `wf_find_expr` and the define in
  `wf_find_define` (`window_find.c`: WT rendered by the check row's own test writer at DEFINE, as WV's find is, r415 F7;
  E-find's open reads no effect it has, since `s = 1` always and the floor is read from the plan, and the census's token
  proof holds it); the gcc arm's writer (the stop through `wf_member_of(rc, b, stop, "*<H>p")`, or `<H>st[*<H>p]`); the
  deny row; the shape check; `r67_census.py`; the spec hunks; S5990-S5997. **Done when (Mac):** `make test`
  (CC=gcc-16) green; the census's four clang cells PASS at the floor with tokens equal; gcc-16's movers listed;
  the four answer arms equal; the sabotage rows red. One code critic.
- **U2 (main's box): the verdict.** The census job at x86 (gcc 15.2 movers, clang 21 PASS, -O2 and -O3, bench rows);
  `make test-axes`; part 1 on the frozen unseen list (day), U1b if it fires; part 2 after 01:00; then the `cover`
  cells on lane/capu4d4 with this branch merged. **Done when** = R-67's: answers equal on both compilers, clang's
  machine code equal over the census at -O2 and -O3, gcc's movers listed, part 2 HOLDS on the unseen list, and the
  `cover` row as main rules on `r67-cover-c15`. Then fixed-place groups may be re-timed (D249's hold).

## 12. Open questions (each with a slug and a recommendation)

1. `r67-cover-c15`: the `cover` N row fails on `\b(\w\w)\b` alone (3.72; the hop, not this loop). Recommend: R-67's
   done-when reads "the cover cells R-67's loop runs in are no slower than today and the row's mean without c15 holds";
   c15 goes to its own item with the guards' table question, and the switch's landing waits for both.
2. `walk-loop-spelling`: Qs (proposed) or loopwhy's Q. Recommend Qs, with U1b triggered only by part 1 on x86.
3. `walk-loop-tables`: include B-walk-table sites (207 of 605) though loopwhy judged compares only. Recommend yes, judged
   as their own stratum in R-67's run; if that stratum fails, the row narrows to 1 to 4 compares.
4. `walk-loop-deny-class`: R-67's "test-only" against D195's rule for a mechanism that can be slower. Recommend
   caller-facing like `byte-table` (no flags-word bit either way; only the row's class sentence differs).
5. `walk-loop-u3-pair`: the second C18 pair (WL, a copy of OFF's `#else` line) widens D240 add. 3 by one shape.
   Recommend accept: it is tied to the name and to an existing line, and no other way keeps the vector walk on gcc.

## 13. Evidence (`docs/dev/lanes/r67design_evidence/`)

`census.py` (stage 1: main's default per population row, the R-67 text made by text, forms Q, Qi, Qs), `stage2.py`
(tokens, machine code, warnings, five answer arms), `hot.py`/`hotcmp.py` (gcc-16's hot loop, static), `u3comp.py`
(U3's bracket B over the R-67 text), `driver.c` (find-all); outputs `stage1.txt`, `stage2_Qs.txt`, `stage2_Q.txt`,
`hot.txt`, `u3comp.txt`, `cap.txt`, `cover_cells.txt`, `d4_asm.txt`. Run at main 129b49c1d, `make -s -j8 CC=gcc-16`.
