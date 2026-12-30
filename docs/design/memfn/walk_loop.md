# The window search's loop as ONE loop for gcc, both forms in the text, chosen by `#if` (R-67)

**Status: PROPOSED rev 2.2** (rev 2.2: §2.2's start clamped at a RAISE site, R-12 / r426 LOOP-1, by lane r67loop1,
2026-12-30; rev 2.1: §2.5's candidacy and its negated count, R-9/RECHECK-1/RECHECK-3, by the build
lane r67u1, 2026-12-30; rev 2 by lane r67rev2, 2026-12-30, off main a8c7020f0; rev 1 by lane r67design off 129b49c1d). Design
only; the code is a later unit. Go: D249 (`byte-loop-gcc: yes`, the owner's build go). Request: R-67
(`memfn/docs/requests.md`, binding) and main's answers to rev 1's questions (same file, "R-67: main's answers"). Review:
r425 (one critic, `docs/dev/reviews/2026-12-30-r425-memfn-walkloop-design.md` on lane/memfn-r64), ruled REVISE.
Evidence: `docs/dev/lanes/r67rev2_evidence/` (rev 2's, all re-run) and `docs/dev/lanes/r67design_evidence/` (rev 1's,
kept). Numbers are the Mac's, gcc-16 16.2 arm64 and Apple clang 21: static counts only, never times. Reads with: D240
add. 1-3, `walk_vector.md` rev 4.1 §0 and §0.5 (U3, built, not on main), `docs/dev/lanes/loopwhy_rule.md`, and main's
reading rule `docs/dev/lanes/r67time_rule.md` on lane/r67list (c36d60faf, AMENDED before any time was read).

## REVISION 2 (r425, as ruled by the kit manager 2026-12-30 ~11:45, and main's R-4)

| r425 | what rev 2 does | where |
|---|---|---|
| LOOP-7 | B-walk-table sites are OUT: they keep today's text (today's table loop already takes one jump a byte, 9 of 9; 207 of 605 sites) | §3 |
| LOOP-12 | the 3-4 compare sites gcc may fold to a bit test (91 sites, decidable from the set) get a gcc-arm stop the kit spells as ONE branch-free bit test: 0 of 91 keep a forward jump (gcc-16 -O2/-O3), against 8 with the compare chain | §2.5 |
| LOOP-3 | P runs over the candidate (`P = S + C`), the stop is read at `P[d]`, the limit is today's bound; d < 0 is not covered (today's text) | §2.2, §3 |
| LOOP-4, LOOP-9 | the WL pair gets a PLACE clause in a general form, both ways, and leg (d) takes the general form (no `#define`/`#undef` in any body); in-script controls named | §4 |
| LOOP-1, LOOP-8 | the answer leg runs on the two-sided guard-page driver with planted matches and near misses, and floors matches a row | §6, §9 |
| LOOP-5 | U1b goes away: the guard class is 14 covered sites (22 in rev 1, 8 of them table sites), reported apart, never a branch inside R-67's run | §2.3, §8 |
| LOOP-6 | one verdict procedure, main's amended rule: stratum `c` judged whole, the table and five rows two nulls; 01:15 | §8 |
| LOOP-10 | the `cover` cells hold no walk (0 of 12): R-67's done-when is part 2 on main's frozen list ALONE (R-4) | §8.2, §11, §12 |
| LOOP-2 | the size figures and the handle count corrected | §0, §7 |
| LOOP-11 | the forced arms are the text edit of R-67's own condition line, never `-U` | §6 |
| (D252, main's R-D252/R-D252b) | compliance stated item by item; the check, its controls and S5999 in U1's done-when | §10a, §11 |

## 0. The design in one page

- **The text.** Where the walk macro `<UP>_MF<h>_WV` stands today (U2'), the kit writes two more file-scope macros: the
  window's TEST `<UP>_MF<h>_WT(S, N, C)`, and the whole LOOP `<UP>_MF<h>_WL(S, N, C, F)`, defined twice, by an `#if`
  whose one condition is `defined(__GNUC__) && !defined(__clang__)`. The gcc arm is one loop: a pointer P runs over the
  candidate, "not a stop" is hinted usual and goes round, a stop sets C and asks the test. The other arm is today's
  loop, token for token. The statement names `<UP>_MF<h>_WL(..)` in place of its `for (;;) { .. }`.
- **Clang (and any compiler that is not gcc) is unmoved by construction:** it preprocesses the `#else` arm, which is
  today's tokens; the census proves tokens and machine code at -O2 and -O3 (§5).
- **Where:** every E-find site the walk slot `walk-fn` wraps whose walk tests 1 to 4 written compares with d >= 0:
  365 of the 605 population sites (274 with the compare chain, 91 with the kit's bit test, §2.5). The 207 table walks
  and the 33 five-compare walks keep today's text, byte for byte (§3).
- **With U3:** U3 lands after. Under a vector level its bracket B writes one more `#undef`/`#define` pair, of WL,
  DIRECTLY after the site's WV pair, whose `#define` line is OFF's `#else`-arm line byte for byte, so both compilers
  take today's two-step loop around the vector walk; and only where OFF holds that site's WL (§4).
- **Cost:** +614 to +724 bytes an artifact (median 655), not growing with the window; no abi step (D207).
- **Done when:** answers, clang's code and gcc's movers as R-67 says, and stratum `c` of main's frozen list HOLDS under
  `r67time_rule.md` (§8). The `cover` cells are the fixed-place switch's, not R-67's (R-4).

## 1. Goals, priority order, non-goals

1. **gcc: about one taken jump a byte** on text without a match and on near misses, at every covered site; judged by
   main's frozen rule on stratum `c` (§8). Benefits: every gcc caller. Static form (the Mac, every covered site): no
   forward conditional jump inside the byte loop (§2.5).
2. **clang and every other compiler: the machine code of today**, equal at -O2 and -O3 over the census (§5).
3. **Answers equal** in every arm: each form by its own compiler and each forced under the other (§6).
4. **Bounded size:** the bytes added do not grow with the window (§7; D240 add. 2's cap edge).
5. **U3 still composes,** with its place checked by text, independent of the compiler (§4).
Conflicts: 3 over all; then 2 over 1 (a gcc gain never buys a clang move); then 4 over the choice of spelling (§2.3).
**Non-goals** (R-67 NOT ASKED): anything for clang; any SIMD level (U3's); any other loop (the table walk, E-stmt walks,
the two-byte hop, B-pair, B-memchr, B-fn); the table floor of 6 (R-62; [TABLE-FLOOR]); five-compare walks (§2.5's
last paragraph); a public flag.

## 2. The text (R-67 item 1)

### 2.1 As emitted (prototype `r67rev2_evidence/emit/`)

`\b(\d{4})\b`, `--no-captures`, prefix `rx` (d = 0, w = 3). At file scope, in E-find's define, directly after the
walk macro's line (which does not change):

    #define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) while (rx_mf1_c < rx_mf1_n && !(((rx_mf1_s[rx_mf1_c] >= 48 && rx_mf1_s[rx_mf1_c] <= 57)))) rx_mf1_c++; 
    #define RX_MF1_WT(rx_mf1_s, rx_mf1_n, rx_mf1_c) ((rx_mf1_c < 1 || (rx_mf1_s[rx_mf1_c - 1] <= 47 || ...)) && ... && (rx_mf1_c + 4 >= rx_mf1_n || ...))
    #if defined(__GNUC__) && !defined(__clang__)
    #define RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) { const unsigned char *rx_mf1_p = rx_mf1_s + rx_mf1_c, *rx_mf1_l = rx_mf1_s + (rx_mf1_n > 3 ? rx_mf1_n - 3 : 0); for (; rx_mf1_p < rx_mf1_l; rx_mf1_p++) { if (__builtin_expect(!(((*rx_mf1_p >= 48 && *rx_mf1_p <= 57))), 1)) continue; rx_mf1_c = (size_t)(rx_mf1_p - rx_mf1_s); if RX_MF1_WT(rx_mf1_s, rx_mf1_n, rx_mf1_c) { rx_mf1_f = 1; break; } } } 
    #else
    #define RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) for (;;) { RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) if (!(rx_mf1_c + 3 < rx_mf1_n)) break; if RX_MF1_WT(rx_mf1_s, rx_mf1_n, rx_mf1_c) { rx_mf1_f = 1; break; } rx_mf1_c++; } 
    #endif

and in the statement, in place of today's `for (;;) { RX_MF1_WV(..) if (!(..)) break; if (..) { rx_mf1_f = 1; break; } rx_mf1_c++; } `:

    ... size_t rx_mf1_c = rx_mf1_lo; int rx_mf1_f = 0; RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) rx_mf1_f ? rx_mf1_c : (subject_length); })

At a stop with an offset (`[a-z]{2}[A-Z]`, d = 2, w = 2) the gcc arm reads the stop at `P[2]`:
`.. *rx_mf1_l = rx_mf1_s + (rx_mf1_n > 2 ? rx_mf1_n - 2 : 0); .. if (__builtin_expect(!(((rx_mf1_p[2] >= 65 && rx_mf1_p[2] <= 90))), 1)) continue; ..`.
At a bit-test site (`(?:[.!?])`, §2.5) the stop is
`if (__builtin_expect(!(((0x40002001ull >> ((unsigned)(*rx_mf1_p - 33) & 63u)) & ((unsigned)(*rx_mf1_p - 33) <= 30u))), 1)) continue;`.

- **The `#if`** stands at file scope, in the DEFINE sink's text, ahead of the matcher function, as U2's macro line does
  (walk_vector.md §0.1 "Home"). It is never inside a function body: the USE sink writes mid-line in the statement,
  where no directive can stand, and C18's leg (d) reds a directive in a body (§4). D155 add. 1 ("A function that does
  work never contains `#if`") holds; the emitted file already carries file-scope `#if` lines of pcrec's own
  (`#if __has_attribute(noclone)`).
- **The name it defines** is `<UP>_MF<h>_WL` (both arms define it, with the same parameter list). `<UP>_MF<h>_WT` is
  defined unconditionally, once. Neither is a stamp (walk_vector.md §0.1: function-like, no pcrec macro is named
  `<UP>_MF<digits>`).
- **The condition** is R-67's, whole: clang defines `__GNUC__` too, so `!defined(__clang__)` excludes it; a compiler that
  defines neither (or both) gets the `#else` arm, today's loop. A compiler that claims `__GNUC__` without being clang
  (a classic Intel compiler) takes the gcc arm; its answers are the same (§6), its speed is not judged here. r425
  drill 1 held this at 8 compiler/std cells.

### 2.2 What each arm leaves (the contract is today's; r425 LOOP-3)

Today: C advances to the least candidate at or past C whose stop holds and whose window test holds, F = 1; else F = 0
and C is not read (the statement's value is the miss). The bound is `C + w < N` (w >= 0, the window's last offset);
the stop is the byte at `C + d`, with 0 <= d <= w (the stop is a core position).

The gcc arm: `P = S + C` (P runs over the CANDIDATE, not the stop), `L = S + (N > w ? N - w : 0)`, so `P < L` is
`C + w < N`, today's bound, written once for every d. At each P the stop is read at `P[d]` (written `*P` at d = 0). A
byte that is not a stop goes round under the hint; at a stop `C = P - S` and the test is asked; a pass sets F = 1 and
leaves; the end leaves F = 0. So F, and C where F = 1, are today's.

**No pointer outside the object is formed** (rev 2.2, R-12, review r426 LOOP-1; lane r67loop1). The start LO is at
most N (E-find returns before the search when the start is past the subject: `if (search_from > subject_length)
return -1;`), but C at the use is not always LO: at a RAISE site (a core offset clo < 0, e.g. a leading `\b`) the
statement writes `if (C < |clo|) C = |clo|;` (or `F + |clo|` under an expression floor) before the use, and with
N < |clo| (N = 0 at `\b[\xc7-\xff][A-Z]`) C exceeds N there. Rev 2 said "C <= N at entry, so `S + C` is at most
`S + N`": false at those sites, where `S + C` is a pointer past one past the end (C11 6.5.6p8; no byte is read, since
`P < L` fails at once, and no answer moves, but the pointer is formed). So the start is a pointer known in range,
written wherever C can exceed N: at a site where RAISE writes, `P = S + (C < N ? C : N)` (then P >= L, and the arm
leaves with F = 0, today's answer); everywhere else, where C <= N holds (C = LO), `P = S + C`, unclamped, so those
sites' bytes do not move. The fact is the one RAISE itself reads (`wf_raises`, window_find.c: a core offset below the
candidate), never a site or pattern list; the `#else` arm (today's loop) forms no pointer and is unchanged. L lies in
[S, S + N]; P stops at L; `P[d]` is read only when `P < L`, that is at `C + d <= C + w < N`, the byte today's walk reads
at that candidate. At d > 0 rev 1 started P at `S + C + d` and its limit at `S + N - w + d`, past the end at `lo = N`
(c0084): gone. **d < 0** is not covered (§3): no population site has it (596 at d = 0, 7 at 1, 2 at 2), rev 1's
formula for it did not keep today's bound (r425's d = -2, w = 3, N = 4 witness), and at d < 0 the stop of the first
candidates lies below S, where `P[d]` would read what today's walk never reads. Such a site keeps today's text whole; a
measured need brings it back as its own item (D77). RAISE is written before the use, as before.

Static cost of the new start (gcc-16 -O2/-O3 arm64, `fold_rev2d/` against rev 1's `fold_rev1d/`): the hot loop has the
same instruction count at all 7 d != 0 rows tried (8 = 8), so `P[d]` costs only the load's addressing immediate.

### 2.3 Why this spelling (call it Qs), not loopwhy's arm Q, measured (rev 1, held by r425)

loopwhy's arm Q, the form R-67's figures were taken on, rewrites the window test over the pointer (`p[-1]`,
`(size_t)(e - p) <= 4`). Qs keeps the test as the kit writes it today, over C, in its own macro WT, which both arms name.

| measured on the Mac (gcc-16 -O2 arm64 unless named; rev 1's evidence) | Q | Qs (proposed) |
|---|---|---|
| bytes added, `(?:[aeiou0-9_][A-Z]){1000}\s` at `--window-search-width=4095` (`cap.txt`) | 257,048 | 679 |
| gcc-16 `-Wall -Wextra -Werror` (the harness's own GENCFLAGS) | red on 59 of 61 (an unused end pointer) | clean |
| taken branches a byte in the hot loop | 1 | 1 |
| `\b(\d{4})\b` hot loop, by hand from objdump: today 12 instructions, 3 taken jumps a byte | 8, 1 | 9, 1 |

- **Size decides it.** Q writes the test twice; at a wide window that is a quarter-megabyte (D240 add. 2's case, made
  wide). Qs's cost is a constant (§7).
- **One text of the test.** The kit renders the test once, by today's writers; Q needs a pointer mode in every writer
  that reads C (loads, both edge guards, the vector span's call, an expression floor), a second text that can drift.
- **The price, named (D233):** where the window test reads C itself (a left guard `C < k`, a right guard
  `C + k >= N`), gcc keeps C as a second counter beside P, one add a byte (`c0005` in rev 1: `mov x2, x0` /
  `add x0, x2, #1`). On x86 that can be loopwhy's "fifth step" (1.56 cycles a byte, report §Cause 3). The class, counted
  by `census2.py` over the covered sites: **14 sites** (10 with a left guard, 7 with a right, 3 with both); rev 1's 22
  (r425 LOOP-5 (a)) held 8 table sites, now out. In main's frozen list it is 34 of the 120 judged `c` rows (14 left,
  23 right, 3 both; read from the emitted text, no count or time of any arm).
- **U1b goes away (LOOP-5).** Rev 1 let part 1 build a guard mode before part 2. That trigger compared the wrong pair
  (Qs against O, where the price is Qs against Q), had no floor, and changed N between the two parts of a frozen run.
  Rev 2 ships ONE spelling: the guard class is in `c` as main's list draws it and is judged with it; part 1 reports it
  apart (§8.1), never as a branch. If `c` FAILS and the cause read from the code (D233) is this counter, a guard mode is
  its own item with that measurement as its trigger (D77). S5998 and S5999 are spent on other rows (§9).

### 2.4 Hygiene (walk_vector.md §0.2's rule, extended)

Every argument is a plain name, the site's own (`<H>s`, `<H>n`, `<H>c`, `<H>f`): the identity substitution, as WV's.
The gcc arm declares `<H>p` and `<H>l` in a block of its own; no E-find name uses `_p` or `_l` (`wf_rc_init`'s list), so
`-Wshadow` is clean (§5: 0 warnings over 365 rows). WT's body is the test writer's output whole, outer parentheses
included, so the use is `if <UP>_MF<h>_WT(..) {` and expands to today's `if (..) {`. Free names inside WT (an
expression floor `<H>fl`, a vector span's `<H>vs<j>`, run-compare words) resolve at the use, where today's statement
declares them. WT's body holds no newline and no `#` (the kit fails the define otherwise, as for WV).

### 2.5 The bit-test sites (r425 LOOP-12): the kit spells the stop

**The finding.** With the stop written as today's compare chain, gcc-16 folds three or four compares into one bit test
(its switch lowering) and, at some sites, lays the range check out as a FORWARD jump on the not-a-stop path: two taken
jumps a byte, where today takes one. Static scan (`fold2.py`, the r425 critic's flag: a forward conditional branch
inside the smallest byte-loading loop, its target inside the loop), every 3-5 compare walk of the population written
with the chain (`fold0/`):

| cell | 3-4 compares flagged (of 149) | which | today flagged |
|---|---|---|---|
| gcc-16 -O2 arm64 | 8 | `n0569` `(?:[.!?])`, `c0011`, `c0017`, `c0032`, `c0180`, `c0234`, `c0254`, `c0368` | 2 (none of the 8) |
| gcc-16 -O3 arm64 | 8 | the same | 1 |
| clang -target x86_64 `-U__clang__` -O2 (a SHAPE proxy, §2.5 last item) | 11 | the 8 and `c0078`, `c0198`, `c0199` | 7 |

**Why the set alone cannot pick the 8.** `n0529` `([.!?])\s` has `n0569`'s set (33, 46, 63) and is NOT flagged: the
layout depends on the window test around it. So a predicate that keeps today's text at the 8 would have to read gcc's
layout. A predicate over the SET can only name the CANDIDATES, and that is 91 of the 149 covered 3-4 compare sites
(43 of 78 at 3, 48 of 71 at 4), 26 of main's 60 `c3`/`c4` rows: keeping today's text there would put 26 of the 120
judged rows at about 1.00 by construction.

**The form (decided).** At a BIT-TEST CANDIDATE the gcc arm writes the stop as ONE branch-free bit test the kit spells,
so the fold has nothing to fold:

    if (__builtin_expect(!(((MASK >> ((unsigned)(B - LO) & 63u)) & ((unsigned)(B - LO) <= SPANu))), 1)) continue;

B the stop byte (`*P` or `P[d]`), LO the least member, SPAN the largest member minus LO (<= 63), MASK bit i set iff
LO + i is a member; where the members span more than 64 values but the non-members do not (one-sided compares, 7 of 91:
`c0029`, `c0034`, `c0156`, `c0157`, `c0264`, `c0309`, `c0347`; rev 2 said 3, RECHECK-3), the same test over the
non-members, negated. **A bit-test candidate** (REV 2.1, 2026-12-30, R-9 from the re-check's RECHECK-1) is a walk whose
written compares are 3 or more (`kit_set_cmps`) and whose MEMBERS, or else whose NON-MEMBERS, lie in one 64-value span
(max - min <= 63): the plan's set decides it, never the text. Rev 2 said "whose compared constants lie in one span",
which is WRONG: a set mixing one-sided and equality compares passes it and fails this (`[\xbe\xc3\xc8-\xff]` compares
190, 195, 200, but its members span 190..255 and its non-members 0..199; a writer of rev 2's words wraps `& 63u` and
misses byte 255, a wrong answer). The population result is unchanged (91 candidates, the same 91; the build lane's
census, r67u1). Such a set is a compare chain, and three of them are pinned answer tests
(`tests/memfn/walkloop_mixed.rxt`: `[\xbe\xc3\xc8-\xff]`, `[\x00-(<F]`, `(?i)[\x00-(<f]`, with subjects at bytes 0
and 255). The `#else` arm is unchanged (today's chain, through WV).

| the kit's bit test at the 91 candidates (`fold0bit/`, `foldv/`) | flagged | hot loop, static instructions (median) |
|---|---|---|
| gcc-16 -O2 arm64 | **0 of 91** | 10, against 8 for the chain and 8 today; +0 at 49 sites, +1 at 27, +2 at 7, +4 at 5 against the chain |
| gcc-16 -O3 arm64 | **0 of 91** | the same |
| clang x86 proxy | 0 of 91 | 11, against 9 for the chain and 7 today |

Read by hand at `n0569` (gcc-16 -O2): `add; cmp; b.eq exit; ldrb; sub; lsr; cmp; cset; tst; b.eq BACK`: one taken jump a
byte, two more instructions than today's `add; cmp; b.eq; ldrb; cmp; b.hi BACK; lsr; tbz BACK` (also one jump there:
today's two-step loop is only two jumps where the window fails). The price, named (D233): about two instructions a byte
at these sites on text without a stop, for one jump on every site of the class. Part 1 on main's box reports the class
apart (§8.1); `c` judges it as listed.

- **Why not keep today's text there:** it gives up 91 of 149 sites to save 8, and it puts a third of `c3`/`c4` at 1.00;
  the bit test keeps every candidate at one jump statically on both levels.
- **x86 gcc is unmeasured here** (no gcc on the Mac targets x86). The clang proxy compiles the same gcc arm with a
  different compiler and says only that the text has no shape that forces two jumps. **What the x86 census on main's
  box must check (§11 U2):** the same scan (a forward `j<cc>` inside the smallest byte-loading loop, target inside it)
  over every covered row at gcc 15.2 -O2 and -O3, bit-test and chain alike; expected 0; a flagged covered row is a
  STOP, listed to main with its pattern and loop before part 1.
- **Five compares stay out.** The bit test also reaches the 33 five-compare walks (0 of 33 flagged at gcc-16, -O2 and
  -O3; 4 flagged on the clang x86 proxy), but R-67's band is 1 to 4 (loopwhy's frozen second rule) and main's list
  holds them as a null. Recorded, not asked (D77): a later band change names this measurement.

## 3. Where it applies (R-67 item 3)

The new row `walk-loop` holds where ALL hold, over the plan (never the text): the slot `walk-fn` holds (E-find, a WALK
pick, no fused row, the stop reads no host table: SLOT-1); the search row is B-walk with `kit_set_cmps` 1 to 4 (never
B-walk-table); the stream row is the plain resume (`C++`, not S-shift); the bound is `C + w < N` with w >= 0 and the
stop's offset d >= 0; and `--memfn=no-walk-loop` is not given. A bit-test candidate (§2.5) takes the bit-test spelling.
Counted over u2time's population (606 rows, main 129b49c1d's code = a8c7020f0's, `stage1_rev2.out`):

| site shape | sites | R-67 | why |
|---|---|---|---|
| B-walk, 1 / 2 compares | 30 / 186 | one loop, the chain | the frozen rule's population (loopwhy_rule.md, second rule) |
| B-walk, 3 / 4 compares, not a candidate | 35 / 23 | one loop, the chain | |
| B-walk, 3 / 4 compares, bit-test candidate | 43 / 48 | one loop, the kit's bit test | §2.5 |
| B-walk, 5 compares | 33 | today's, byte for byte | the first rule FAILED there; R-67's band is 1-4 |
| B-walk-table (6 or more compares) | 207 | today's, byte for byte (LOOP-7) | today's table loop is already one taken jump a byte: a 6-instruction loop whose only taken branch on a non-stop byte is the `cbz` back edge (r425, 9 of 9, gcc-16 arm64); main measured `--memfn=no-window-skip` 4,130 against the one loop with the table 4,134 cycles for 4 KB (R-4) |
| no walk (`n0528`) | 1 | none | |
| stop offset d < 0 | 0 | today's | §2.2; declined by the predicate, counted by the census |
| D-hors (`\b(\w\w)\b`'s hop by a table) | not in the population | NOT covered | its resume is `C += sh[b]`; R-68's jump limit is its mend (R-4) |
| B-memchr, B-pair, B-fn (fused), E-stmt walks (`pf_walk`) | | not covered | no byte loop of this shape; E-stmt is R-67's NOT ASKED |
| bound `C <= N` (no core offset >= 0) | 0 | today's | no population; declined by the predicate, counted by the census |

**Static count, the whole row (`fold_all.out`, gcc-16 arm64, every rewritten row):** 0 rows flagged at gcc-16 -O2 and at -O3, and 0 on the clang x86 proxy, over all 365 (274 chain, 91 bit test); today's text flags 1 / 0 / 2 rows there. Every covered site is one taken jump a byte statically on arm64..

## 4. How it composes with the walk macro and with U3 (R-67 item 2; r425 LOOP-4, LOOP-9)

- **The extent.** D240 add. 1's macro WV names the walk alone. WL names the whole loop: walk, bound, test and resume.
  So the chosen-between text is the loop, and the test sits in a third name, WT. WV is unchanged and still named by
  the `#else` arm, so the walk macro's rule, its literal shape and its census (U2') are untouched below WL.
- **Order: R-67 lands first, then U3** (R-67: "it goes AHEAD of U3's landing"). U3 re-bases onto R-67 and re-pins.
- **What U3 writes, at a site where a level renders.** Bracket B today (§0.5): the selector `<H>wv`, then
  `#undef <UP>_MF<h>_WV` / `#define <UP>_MF<h>_WV(S, N, C) C = <H>wv(S, N, C);`. Under R-67 gcc's arm never names WV, so
  the vector walk would be dead text for gcc. Bracket B therefore adds a SECOND pair, `#undef <UP>_MF<h>_WL` then a byte
  copy of OFF's own `#else`-arm line for that name, and ONLY at a site whose OFF text defines that WL (a table or a
  five-compare walk under a level has no WL: no pair; r425 found U3 renders `[jkxzq][a-z]`). Both compilers then take
  today's two-step loop around the vector walk.
- **THE PLACE CLAUSE (general form; the order clause r424 C18-3 gives the WV pair, applied to every macro that names
  it).** Call a COMPILER BLOCK an OFF file-scope `#if defined(__GNUC__) && !defined(__clang__)` / `#define X(..) A` /
  `#else` / `#define X(..) B` / `#endif`. For each admitted WV pair of site `<UP>_MF<h>` in ON, NEED is every X of a
  compiler block whose B names `<UP>_MF<h>_WV(` and whose A does not, in OFF's order (today exactly that site's
  `_WL`). Then:
  1. the inserted records DIRECTLY after the WV pair (two consecutive inserted lines each, at their positions, never
     artifact-wide: r424 C18-5) are, for each X in NEED, `#undef X` and a byte copy of B, and nothing else between;
  2. EXCLUSIVITY: no other inserted `#undef`/`#define` of a `_MF<digits>_W<letter>` name exists. So the check REFUSES a
     pair that is not a byte copy of the SIMD-off text's own `#else` line for a `_WL` name that text defines (main's
     condition, R-2), a pair for a name OFF has no compiler block for, a pair anywhere but directly after its WV pair,
     a split pair, a second copy and an `#undef` alone;
  3. both ways: a WV pair whose NEED is not empty and whose WL pair is missing is red (rule 1 fails), and a WL pair at a
     site whose NEED is empty is red (rule 2).
  R-67's own `#if`/`#else`/`#endif` lines are OFF text, never inserted, so the lint does not see them.
- **Leg (d), the general form (LOOP-9).** U3's routing_shape.py defers "every `#define` in a body" until "a second
  macro family written by the kit"; WL and WT are that family. Leg (d) therefore takes the general rule: no `#define`
  or `#undef` of ANY name inside a function body. It reds nothing today (0 such lines over 605 R-67 texts and the U3 ON
  artifacts, r425), and D240 add. 3 asks for no narrowness.
- **In-script controls (prototype `u3place.py`, U3's REAL ON text from the r425 round's U3 tree at f3584b24e, 10
  patterns x armv8-a, x86-64-v3, x86-64; `u3place.out`).** The clean case is 0 issues at all 30 cells. Each control is
  RED: the pair after the use (end of file), the pair missing, one byte off, the gcc arm's line copied, `#undef` alone,
  the pair split by a line, the pair twice, the pair inside the selector's body (8 controls x 6 WL patterns); and a WL
  pair at a site OFF has no WL for (`\b\w\b`, `\w*\b\w` table walks, `[jkxzq][a-z]` five compares): 51 of 51 red, 0
  clean. Where it matters the gcc preprocessed statement shows what each control would cost: after the use, missing
  and `#undef` alone leave gcc calling `<H>wv` 0 times (the vector walk silently lost, r425's finding), and the lint
  reds them without any compiler. The real-text cells also hold: gcc-16 and clang preprocess the statement to the
  two-step loop calling `<H>wv` (1 / 1), none keeps the one loop, and answers equal main's default under both, on the
  guard-page driver. U3's build ships these as its lint's own self-test (the in-script controls) and its rows.
- Leg (b) (preprocessed diff, run with `$CC`): OFF's statement line expands to the one loop and ON's to the two-step
  loop, so add. 3's one-substitution test would fail; leg (b) reads OFF through its `#else` arms (OFF with each compiler
  block's `#if` line replaced by `#if 0`, a text edit counted per site), then applies add. 3's substitution unchanged
  (r425 drill 5: needed, 1 issue without it). Leg (c): unchanged.
- Spec hunks U3 re-words: tuning.md §2.43¶4's new sentence ("redefined after its function by one bracketed pair")
  becomes "one pair, and directly after it one pair for each loop macro that names it"; limits.md §8.3¶1 and
  match_api.md §6.3.10¶8 (¶9 as landed, r424 C18-7) count the second pair's bytes as guarded.
- Sabotage U3 adds (its own ids, from main): the WL pair after the use; the WL pair missing; the WL pair's `#define`
  one byte off; a WL pair at a no-WL site. Net: the text lint, independent of `$CC`; answers unchanged.
- **U3's x86 yardstick once R-67 is in.** D240 add. 3 compares the artifact at T with the walk rows against it without
  them, `--memfn=no-walk-vector`. After R-67 that deny also takes away WL (it empties the slot WL hangs on), so it would
  mix two causes on gcc. The yardstick becomes `--memfn=no-walk-vector-w16,no-walk-vector-w32,no-walk-vector-q16`
  (every level row denied, the slot kept; r425 drill 5: that spelling exists in U3's options.def and keeps the walk
  macro at all three targets): at T with gcc it is R-67's one loop, "the loop the default ships then" (R-67 FACT); with
  clang it is today's loop.

## 5. Clang unmoved: the census (R-67 item 4)

- **Tool:** `tests/memfn/timing/r67_census.py`, made from `u2p_census.py` (its readers, cuts and verdict line, through
  `u2time_lib.py`), with two arms and no FUNC control: OLD = `--memfn=no-walk-loop`, NEW = the default, one pcrec
  binary, the same basename per row (emit_sweep's `-o` trap), equal-length paths (Mach-O install names).
- **Today anchored at today's tree (the U2NOW lesson, walk_vector.md §0.4 erratum).** The census first requires OLD
  byte-identical to the BASE commit's default artifact, per row, the base built by `scripts/borrowtree --ref <base>
  --build`. A row whose OLD differs is a STOP (the deny no longer restores today), not an exclusion. A deny leaves no
  stamp, so the identity can hold and can fail (r425 §5 anchor).
- **The nulls:** every row whose NEW holds no `_WL(` (the table and five-compare walks, no walk) must have NEW
  byte-identical to OLD. A NEW that moved there is a STOP.
- **Proof 1, tokens:** `clang -E -P` of OLD and NEW, the same C token stream (Apple clang arm64 and `-target
  x86_64-apple-macos` on the Mac; clang 21.1.8 on the box). **Proof 2, machine code:** clang -O2 and -O3, objdump with
  addresses and branch-target offsets cut (u2p_census's cut): NEW equals OLD on every compared row. A mover is a STOP
  and goes to main with its pattern, cell and diff.
- **gcc's movers, LISTED** (R-67 "the movers on gcc listed"): gcc-16 -O2/-O3 on the Mac, gcc 15.2 -O2/-O3 on the box,
  every compared row with its id, compare band, class (chain or bit test), d and w in `movers.tsv`. Expected: every
  compared row moves. A covered row that does NOT move on gcc is listed as a finding (the hint or the loop lost).
- **Compared** iff NEW holds `_WL(`, OLD does not, the diff is the declared shape (§9's check), and both build.
  **Floor (K35):** the Mac 365 (the population's covered sites, `stage1_rev2.out`); the 240 not-covered rows (207
  table, 33 five) checked as nulls, n0528 listed; x86 365 plus the bench rows that hold `_WL(` (counted by the job
  before the census, `--floor` checked against that count, u2p_census's rule). Cells: (box, compiler, level), each
  judged alone.
- **Prototype, the WHOLE population (`stage2b_all.out`, the r425 job re-run in full under the Mac suite lock):**
  606 rows; the 241 not rewritten (207 table, 33 five, n0528) byte-identical
  to the default, 241 of 241; the 365 compared: clang tokens equal 365 of 365 on arm64 and on x86; clang machine code
  equal 365 of 365 in each of the four cells (arm64 and x86, -O2 and -O3); gcc-16 tokens differ 365 of 365 and machine
  code moved 365 of 365 at -O2 and at -O3 (`movers.tsv`: 274 chain, 91 bit test); gcc-16 `-Wall -Wextra -Wshadow`: 0
  warnings over both texts. 0 ATTN rows. The round's 61-row sample (rev 1) is superseded by this whole run..

## 6. Answers (R-67 item 5; r425 LOOP-1, LOOP-8, LOOP-11)

| arm | compiler | which loop | how it is asked | where |
|---|---|---|---|---|
| gcc's own | gcc | one loop | the default | `make test` on the box (the harness compiles with `$CC`) |
| clang's own | clang | today's | the default | the harness corpus with `CC=clang` on the box |
| today's under gcc | gcc | today's | `--memfn=no-walk-loop`, the deny row | `make test-axes` (the kit's denies are an axis kind, `memfn_arm.py`; the row is classified there in the same change, or the sweep reds) |
| one loop under clang | clang | one loop | the text edit `#if 1` of R-67's own condition line | the census's answer leg (below) |
| today's under gcc, by the text | gcc | today's | the text edit `#if 0` of that line | the census's answer leg |

- **The forced arms are a text edit, never `-U` (LOOP-11).** `clang -U__clang__` at an x86 vector level takes GCC
  pragmas and the AVX intrinsics fail; `gcc-16 -U__GNUC__` fails inside its own arm_neon.h. Editing only R-67's own
  condition line (a count per artifact the job prints) touches no other `#if`, at every target.
- **The answer leg can fail (LOOP-1, LOOP-8).** The census tool's answer leg runs find-all on the TWO-SIDED GUARD-PAGE
  driver (`gdriver.c`, the r425 critic's, 60 lines; shipped as a kit item by the build): the subject flush against a
  PROT_NONE page at its end, then at its start, then followed by poison bytes 0, 65, 97 and 255. A read past N faults
  or moves an answer; `make test`'s heap buffer could not (r425: the harness's `malloc(srclen)`). Subjects: the 404
  made ones and PLANTED ones: matches generated from the pattern and near misses (one byte changed), each at offset 0,
  in the middle and flush at N. **Floor:** today's arm finds at least one match a row; a row under it is a STOP (K35),
  never a pass. All five arms are compared with today's under gcc at every mode.
- **Prototype (`stage2b_all.out`):** 365 of 365 rows, all five arms equal at all six guard modes
  (end, start, poison 0/65/97/255); both forced arms took the other loop at 365 of 365. Planted subjects: matches made
  by the sre walk at 213 rows, UTF-8 plants at 40 `-e utf8` rows, the made subjects alone at 112 (a PCRE-only
  construct); the floor holds at every row (least 4 matches a row, median 7,740). The first run held 6 rows under the
  floor (`-e utf8` `\p{Block=..}` and `[\400-\777]`: sre cannot read them; `stage2b_all_run1.out`), a vacuous witness
  r425 LOOP-8's lesson names; the UTF-8 plants were added and the job re-run whole..

## 7. Size (R-67 item 6; D240 add. 2; r425 LOOP-2)

- **Bytes added an artifact (prefix `rx`, handle 1; `stage1_rev2.out`, only the covered sites rewritten, as the build
  does):** median 655, least 614, worst 724, over 365 sites; the chain sites 614 to 701 (median 637), the bit-test sites
  684 to 724 (median 695). It is the WT and WL heads, the `#if` lines, the gcc arm's loop and a copy of the STOP's test
  (the walk's, not the window's), so it grows with the stop's set only, never with the window (r425 drill 6: w 1..600
  gives 655..703). Read at the canonical two-byte prefix every size decision reads (limits.md §8.2¶1). The text names
  the handle 41 to 45 times (median 42; rev 1's "eight name uses" was walk_vector's closed form, copied), so a
  two-digit handle adds about 42 bytes; no artifact of the population or of r425's 30 hand patterns has a walk at
  handle 2 or more.
- **Near the cap.** At the default options no population artifact is near a cap (population maximum 24,085 bytes,
  r425). The add. 2 witness (`(?:[aeiou0-9_][A-Z]){1357}\s`, `--window-search-width=4095`) crosses already at main (it
  ships as the VM); R-67 moves the edge by about 680 bytes more. D240 add. 2 accepts that at the shipped limit
  (limits.md §8.4¶4a); a pattern that crosses with NO non-default option comes back to main. The census job lists every
  artifact whose engine, scan or size rung differs between the default and `--memfn=no-walk-loop` over the corpus at
  default options; expected 0, and r425 showed it cannot fail at default options, so it is a record, not a check.

## 8. Timing (R-67 item 7; r425 LOOP-5, LOOP-6, LOOP-10)

### 8.1 One rule, main's: `r67time_rule.md` as amended

The verdict is main's frozen reading rule, `docs/dev/lanes/r67time_rule.md` on lane/r67list at c36d60faf (sha256 of
the file `f6b062c1d6dfe6f5e006dfb887ee365fa240c50d7ea9ddd3ba28054a4eb431ab`, main's R-5; the list `fresh3.tsv` sha256
`55bfaab902cab0f95e6ba2d3843081f02abbe6f44b2234ef417f168ce2228a67`), written before any time was read and amended (the
table walks a null) before any time was read. Its placements are fixed by the rule (four, 16 rounds); the night job
is the build unit's, written by the kit (R-5). This
design adds no clause to it and takes none away. What it says, for this design's units:
- **Population:** `r67list_evidence/fresh3.tsv`, 190 patterns. Stratum `c` (c1..c4, 30 each, 120) is JUDGED, as ONE
  stratum; `table` (60) and `five` (10) are two NULLS: their text must not move (under rev 2 it is O's byte for byte,
  §3). One verdict: all of loopwhy's marks hold on `c`, word for word, or `c` FAILS; no stratum is narrowed after the
  data, no cell is excluded, and a FAILS is never re-run (LOOP-6).
- **Arms:** O (today, the merge base), N (the kit's branch, its default), O2 (O built again, the null). F is not an arm;
  mark 3 reads "N against O" where loopwhy's read F (the rule's own wording).
- **Rev 2 against the list, by class only** (read from the emitted text of a8c7020f0's pcrec with rev 2's predicate; no
  count or time of any arm was read on any list row): all 120 `c` rows hold `_WL(` (no row changes class); 26 of them
  (13 `c3`, 13 `c4`) take the bit-test spelling; 34 hold a guard (14 left, 23 right, 3 both); every `table` and `five`
  row keeps O's text.
- **Part 1** (exact counters: jumps taken and instructions a byte; by day on main's box, no quiet gate) reports the
  bit-test class (26) and the guard class (34) apart, beside the verdict, never judged alone. It decides nothing by
  itself (U1b is gone, §2.3).
- **Part 2** (cycles, quiet box, after 01:15, loopwhy's gate): the verdict. `c` HOLDS: the row as designed. `c` FAILS:
  no row; today's loop stays (the rule's "What the outcomes do").
- The list, the job and its key are main's (x86, its box); the Mac gives no gcc verdict.

### 8.2 The `cover` cells (LOOP-10)

At main (a8c7020f0, prefix `rx`, `--features all`), **0 of the 12 `cover` patterns emit a walk** (`cover.out`): a
capturing pattern takes no walk at main, and the walk is what R-67 rewrites. So no R-67 text runs in those cells, and
R-67's done-when cannot rest on them. Main ruled (R-4): R-67's DONE-WHEN is loopwhy part 2 on main's frozen list ALONE;
the cover cells belong to the fixed-place switch, its frozen 12-pattern rule and its own item. Rev 1's §8.2 (re-run
the switch on lane/capu4d4 with this branch merged) and §8.3 (the 2026-12-30 night's cover table) are withdrawn from
R-67's done-when; rev 1's `cover_cells.txt` stays as the record of why `\b(\w\w)\b` was the switch's loss (the hop,
3.72), which R-68's jump limit is main's mend for (R-4).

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
  Its class is CALLER-FACING (main, R-2: the loop can be slower on some input, D195's rule), named by what the caller
  sees (D174), with no flags-word bit. [KIT-DENY-CLASS]'s trigger fires: considered, not bundled. `walk-vector`'s deny
  still empties the slot, so it now also removes WT and WL: its caller line ("the build before's, byte for byte") means
  the build before U2'.
- **The shape check:** `tests/memfn/wrap_shape_check.py` gains the form `walk-loop`: per site the default-vs-deny diff
  is exactly the WT line, the five lines of the `#if` block in that order, and the use in place of the loop; undoing
  it (WT's body back for its use, the `#else` arm's body back for WL's use) gives the deny's text byte for byte; the
  gcc arm is the design's literal spelling (§2.1, §2.2) from the WV body's stop test and the bound, the bit test's
  MASK/LO/SPAN recomputed by the check from the WV body's own compares (never read from the kit); the band clause
  reds a WL use at a five-compare walk, a table walk or d < 0, and the bit-test clause reds a candidate written with
  the chain or a non-candidate written with the bit test. `walk-vector`'s arm then runs on `--memfn=no-walk-loop`
  against `--memfn=no-walk-vector`, its shape unchanged.
- **Spec hunks (D80), in the build's change:** `docs/spec/tuning.md` a new §2.66 "The window search's loop is one loop
  under gcc (the kit deny `--memfn=no-walk-loop`, no bit)" (the rule and the `#if`, the bit-test spelling, what it
  gains, where it can be slower, answer-identical, no stamp, no abi event, the size 614 to 724 bytes) and its contents
  line; `registry.md` §6, the `walk-loop` row (caller-facing) and the `memfn` section's floor; §2.43¶3c's list of
  scalar rows. No match_api.md or limits.md change (limits.md §8.4¶4a is general already).
- **Sabotage, from main's ids S5990-S5999** (the rev 2 table; the answer nets are the census's guard-page leg, whose
  catch on the prototype is in §6 and `stage2b_all.out`: S5992's plant caught at 365 of 365 rows (all by the `end` mode), S5993's at 9 of 9 d != 0 rows, S5994's at 91 of 91 (90 in the whole run plus `c0312` after the plant was aimed at a member's bit, `p94_c0312.out`)):

| id | plant | net (and why only it) |
|---|---|---|
| S5990 | the condition loses `&& !defined(__clang__)` | the clang census (tokens and code move) and the shape; answers unchanged |
| S5991 | the gcc arm drops `__builtin_expect` | the shape alone (answers and clang unchanged; the timing would see it) |
| S5992 | the gcc arm's limit one byte too far (`L + 1`) | the census's guard-page answer leg (the `end` mode faults or moves at every row) and the shape; `make test` only by heap luck (r425 LOOP-1) |
| S5993 | the stop read at `P[0]` in place of `P[d]` | the guard-page answer leg at the d != 0 rows (9) and the shape |
| S5994 | a bit-test stop's MASK with one member's bit cleared | the guard-page answer leg at the bit-test rows (91) and the shape's recomputed mask |
| S5995 | the predicate admits five compares | the shape's band clause |
| S5996 | the deny not read | the shape check's (a): a deny that moves no artifact that holds the call |
| S5997 | the `#if` block written through the USE sink | C18 leg (d) and the compile |
| S5998 | a bit-test candidate written with the compare chain | the shape's bit-test clause alone (answers and clang unchanged; §2.5's static scan would see it) |
| S5999 | a kit table row whose condition names a compiler (D252, §10a) | the compiler-agnostic check's table clause alone |

Rev 1's "the `#else` arm's test written inline in place of the WT use" (tokens and code equal, the shape alone) is
no longer a row: it is an in-script control of the shape check's "undoing gives the deny's text" clause. Each row is run once at the lane's sha (`run_sabotage_matrix.sh ID`); more than three go to one cloud `mechrows` run.

## 10. The standing questions

1. **Measurement regime:** RELEVANT. Every count here is the Mac's static code (gcc-16 arm64, Apple clang, the clang
   x86 proxy), a forecast only. The verdict's regime is main's rule: x86 Zen 4, gcc 15.2 -O2 deciding, throughput over
   4 KB texts of the five natural kinds and the made ones, the lowest of rounds a placement then the mean of four.
   Another regime could flip the bit-test choice (§2.5: two more instructions a byte against one jump) but not the
   clang half; part 1 reports that class apart so the cause of a loss is readable (D233).
2. **Independent control:** RELEVANT. Clang: OLD is the deny, itself proven byte-identical to the BASE build's default;
   the token proof is the preprocessor's. gcc: the movers are expected, so the control is the null pair O/O2 of part 2,
   the two null strata, the guard-page driver and the planted matches (made from the pattern by Python's sre parser,
   not by pcrec), with a floor of one match a row. The shape check's spelling and the bit test's mask come from this
   page and from the WV body's compares, not from the kit's writer. K35: the floors in §5 and §6, counted by the job.
   [MECH-REACH]: each answer plant is shown to reach (S5992 at every row, S5993 at the 9 d != 0 rows, S5994 at the 91).
3. **What moves when data is regenerated:** RELEVANT. No table or calibration is added; the compare band and the
   bit-test candidacy read the stop set (`kit_set_cmps` and its constants), which moves only with the stop set.
   Regenerating the population re-counts the floors.

## 10a. D252: the output does not depend on the compiler (main's R-D252 and R-D252b, the owner's standing rule)

The owner: "kit can output a macro set that works differently on different compilers but the output shouldn't depend
on the compiler"; sharpened: "It can still say `#if clang`. I just don't want kit using a compiler in its decision
tables". Compliance, item by item:
1. **No option, probe or environment read names a compiler.** HELD by design: the row `walk-loop` reads facts only
   (the slot, `kit_set_cmps`, the set's constants for the bit-test candidacy, the stream row, w, d, the deny); no
   option, probe or `getenv` is added (pcrec's `getenv` reads today are four trace switches, none a compiler). The
   bit-test choice is a FORM picked from the set; its reason is gcc's fold, but nothing in the row names gcc.
2. **Sizes, stamps, listings and refusals read the WHOLE text.** HELD: every size here is the whole artifact's bytes,
   all arms (§7, `stage1_rev2.out`: r.c minus a.c); the cap and rung readers read emitted bytes; the census's null and
   identity proofs compare whole files; U3's `RX_SIMD_GUARDED_BYTES` counts the WL pair's bytes (§4).
3. **Matches are equal under every arm.** §6: five arms, guard-page driver, planted matches.
4. **The `#if` is only in the WL macro** (R-D252b). The only compiler condition R-67 writes is WL's
   `#if defined(__GNUC__) && !defined(__clang__)`, in WL's define; WT and the statement hold none.
- **The check (lands with U1, R-67 is the first such row; R-68 reuses it):** `tests/memfn/compiler_agnostic_check.py`,
  in `make test`. (a) It reads every ROW of every kit table (`memfn/src/*.def` and the kit's static row arrays such as
  `ren_fn[]`, `ren_loop[]`), comments cut, and reds a compiler name (`gcc`, `clang`, `__GNUC__`, `__clang__`, `_MSC_VER`,
  `__INTEL_COMPILER`, `icc`, `msvc`, any case) in any field; free-text description fields are read too (today
  `targets.def`'s three descriptions say `(gcc -march=..)`: the check's first run lists them, and the build either
  re-words them or main declares that column; question `d252-desc` below). (b) It reds an option name, a probe or an
  environment read in `src/`, `cli/`, `lib/`, `memfn/src/` that names a compiler. (c) Emitted compiler conditions stand
  only inside a FORM's macro writer: the check lists every C string literal in the kit holding `__clang__`/`__GNUC__`
  with its function, against a committed list (today `targets.c`'s target-region text, and R-67's WL writer); a new
  site is red until listed. (d) Over the census population, every size figure pcrec reports for an artifact equals the
  whole text's; the figure readers are found by grep of the byte-count readers (limits.def caps, the size rung,
  `RX_SIMD_GUARDED_BYTES`).
  **In-script controls:** a plant table with a `gcc` field (red by a); a `getenv("CC")` read (red by b); a second
  string literal holding `__clang__` in an unlisted writer (red by c); a WL artifact with its gcc arm cut (its byte
  count must differ from the whole text's, so a reader of one arm cannot pass d).
  **Sabotage row S5999:** a kit table row whose condition carries one value per compiler (an `options.def` row whose
  admission names `__clang__`); net: the check's (a) alone.

## 11. The units (R-67 item 9)

- **U1 (kit; M): the text, the row and its checks.** `ren_loop[]` in `window_ren.c` (one row, `walk-loop`, walked
  by `kit_walk` after `ren_fn[]`; the plan gains `.loopslot`); the use in `wf_find_expr` and the define in
  `wf_find_define` (`window_find.c`: WT rendered by the check row's own test writer at DEFINE, as WV's find is, r415 F7;
  E-find's open reads no effect it has); the gcc arm's writer (the stop through `wf_member_of(rc, b, stop, "*<H>p")` or
  `"<H>p[d]"`, or the bit test from the plan's set: one small writer, MASK/LO/SPAN and the negated case); the deny row
  (caller-facing); the shape check; `r67_census.py` with the guard-page driver, the planted subjects and its floors; the
  D252 check `compiler_agnostic_check.py` with its in-script controls (§10a); the spec hunks; S5990-S5999.
  **Done when (Mac):** `make test` (CC=gcc-16) green, the D252 check in it and its controls red; the census's four clang cells PASS at the
  floor 365 with tokens equal and the 240 nulls identical; gcc-16's movers listed (365 expected); the five answer arms
  equal at every guard mode with the match floor; the static fold scan 0 flagged at gcc-16 -O2 and -O3; the sabotage
  rows red. One code critic (r426).
- **U2 (main's box): the verdict.** The census job at x86 (gcc 15.2 movers, clang 21 PASS, -O2 and -O3, bench rows,
  the x86 fold scan of §2.5: 0 flagged covered rows, else a STOP before part 1); `make test-axes`; the rule's "before the
  timing" checks on the frozen list; part 1 by day (the two classes reported apart); part 2 after 01:15. **Done when** =
  R-67's as main ruled (R-4): answers equal on both compilers, clang's machine code equal over the census at -O2 and
  -O3, gcc's movers listed, and stratum `c` HOLDS on main's frozen list under `r67time_rule.md`. Then fixed-place groups
  may be re-timed (D249's hold).
- U1b (rev 1's guard mode) is withdrawn (§2.3).

## 12. Questions

Answered since rev 1 (main, R-2 and R-4; the kit manager, R-1 and R-3):
1. `r67-cover-c15`: accepted, then found EMPTY (LOOP-10: no walk in any cover cell). Main ruled (R-4): R-67's done-when
   is part 2 on the frozen list alone; the cover cells are the switch's. Nothing for R-67 to recommend further.
2. `walk-loop-spelling`: Qs (R-1). U1b withdrawn (§2.3).
3. `walk-loop-tables`: REVERSED (R-3, R-4): table walks keep today's text.
4. `walk-loop-deny-class`: caller-facing, no flag bit (R-2).
5. `walk-loop-u3-pair`: accepted with main's condition (R-2); §4 gives the place clause and both directions, and its
   controls try non-copies, as the condition asks.

Open, new in rev 2 (each with a recommendation):
6. `walk-loop-bittest` (LOOP-12, §2.5): the kit spells the stop as a branch-free bit test at the 91 candidates.
   Recommend yes: it is the one spelling that keeps every candidate at one jump statically, and it keeps 26 of the
   judged rows from sitting at 1.00 by construction; its price (about two instructions a byte there) is named and part 1
   reports it apart. The alternative, today's text at the candidates, is one predicate clause and no writer.
7. `d252-desc` (§10a): `targets.def`'s three free-text descriptions name `gcc -march=..`. Recommend the build re-words
   them (`-march=x86-64`, the flag's own name) so the check reads every field with no declared column.

## 13. Evidence

Rev 2's, re-run in full (`docs/dev/lanes/r67rev2_evidence/`; the scripts are throwaway prototypes made BY TEXT from
main's own default artifacts at a8c7020f0's pcrec): `census2.py` (stage 1: classify, write the rev 2 text at the
covered sites; `stage1_rev2.out`), `stage2b.py` (the full census: nulls, tokens, machine code -O2/-O3 arm64 and x86,
gcc-16 movers, warnings, five answer arms on `gdriver.c` with planted subjects, the plants; `stage2b_all.out`,
`movers.tsv`; the first whole run `stage2b_all_run1.out`, which held 6 rows under the match floor; `p94_c0312.out`), `fold2.py` (the static fold scan; `fold0.out` the chain everywhere, `fold0bit.out` the bit test,
`fold_all.out` rev 2's text, `fold_d.out` the d != 0 rows rev 1 against rev 2), `u3place.py` (§4's clause and controls
on U3's real text; `u3place.out`), `cover.out` (§8.2), `fulljob.sh` (the r425 round's job, pointed here). Rev 1's
evidence stays in `docs/dev/lanes/r67design_evidence/`.
