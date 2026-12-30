# VERIFY: memfn-walkloop-design (r425)

## Items

### V1 = LOOP-1 + LOOP-8 (answer-leg nets): HOLDS
- Own repro, not the critic's script: `verify/vdriver.c` (find-all; mode `g` = subject flush against a PROT_NONE page; mode `p B` = subject followed by a page of byte B) and `verify/v1.sh` (copies kit/pop_Qs rows; subjects from stage2.subjects seeded by the row id, as stage2 does; plant p92 = `+ 1` on the gcc arm's `*<H>l = EXPR` (1 line changed); plant pnf = the gcc arm's `{ <H>f = 1; break; }` -> `{ break; }`; gcc-16 -O2).
- Command: `verify/v1.sh c0005 c0084 c0043 c80443`. Output lines (matches, then hash):
  - `c0005 gccA | g=5122 6a6db6a95538b637 | p0=5122 ... | p255=5122 6a6db6a95538b637`
  - `c0005 p92 | g=RC138 | p0=5122 6a6db6a95538b637 | p48=5122 ... | p65=5122 ... | p97=5122 ... | p255=5122 6a6db6a95538b637`. At w = 0 the plant moves no answer under any poison byte tried (0, 48, 65, 97, 255). Only the guard-page run faults (RC138 = SIGBUS).
  - `c0084 gccA | g=1512 f81ca330225ef2d9 ...`; `c0084 p92 | g=RC138 | p0=1512 f81ca330225ef2d9 | p48=1512 ... | p65=1574 868d60bad5868061 | p97=1512 ... | p255=1512 ...`. The answer moves only when the byte past N is 'A' (65), as LOOP-1 says.
  - `c0043 gccA | g=0 b2f37ed062e928b1 | ...all 0`; `c0043 pnf | g=0 b2f37ed062e928b1 | ... all 0`, so the never-find plant passes. `c80443` is the same (gccA 0, pnf 0). Control: `c0005 pnf | g=0` against gccA's 5122 (the plant reds where the subjects hold matches).
  - Extra, not in the finding and not refuting it: at c0043 and c80443, p92 moves answers at poison 48 ('0') (`p48=17 ...`, `p48=11 ...`). So at a w > 0 row S5992 shows only when the byte past N completes a window.
- Harness: review tree `tests/harness/driver.c` lines 205-207: `size_t srclen = strlen(src);` ... `unsigned char *buf = malloc(srclen > 0 ? srclen : 1);`. The decoded length is <= srclen, because escapes shrink. HOLDS. The other path, `read_subject_file`, uses `cap = 4096; buf = malloc(cap)` with doubling, which is likewise not exact-size.

### V2 = LOOP-3 (the d < 0 limit and out-of-object pointers): HOLDS
- Reading of the design text (§2.2): P starts at `S + C + d`; `C = P - S - d`; "At d < 0 the limit is written `N > w - d ? N - (w - d) : 0`". I take that expression as L's whole offset from S. Its true branch, `N - w + d`, equals the general `L = S + (N - w) + d`, so this is the only reading consistent with "so no pointer below S is formed".
- Hand-execution as a 10-line model of the loop (`python3 -I -c ...`, today = `[C for C in lo..N if C + w < N]`; design = `P = lo + d; while P < L: test C = P - d; P++`). Output:
  - `N=4 w=3 d=-2 lo=0 today=[0] design=[0, 1] extra=[1]`: the given case. L = S + 0 (4 > 5 is false). P runs S-2 and S-1, so C = 1 is tested and C + w = 4 >= N. It ADMITS a C with C + w >= N.
  - My own case: `N=2 w=2 d=-1 lo=0 today=[] design=[0] extra=[0]`. Today tests no candidate; the design tests C = 0 (C + w = 2 = N).
  - Control: `N=10 w=3 d=-2 lo=0 today=[0..6] design=[0..6] extra=[]`. The bound is right when N - w + d >= 0, so the error is exactly the clamp, as LOOP-3 says ("whenever N - w + d < 0").
  - In every case the start `S + lo + d` = S-2 or S-1 is itself below S, so "no pointer below S is formed" fails for P even where the bound is right.
- No population site has d < 0: over kit/pop_Qs/stage1.json the site d values are `[(0, 596), (1, 7), (2, 2)]`; the rows with d != 0 are `c0084 c0406 n0535 n0548 n0549 n0550 n0551 n0552 n0553` (9, all positive). A grep of every r.c's `_p = ` start agrees: `596 _p = rx_mf1_s + rx_mf1_c`, `7 ... + 1`, `2 ... + 2`. HOLDS.
- c0084 (r.c line 66, quoted in V1's diff): `*rx_mf1_p = rx_mf1_s + rx_mf1_c + 2, *rx_mf1_l = rx_mf1_s + (rx_mf1_n > 2 ? rx_mf1_n - 2 : 0) + 2`. With C = lo = N this forms S + N + 2 > S + N. With N < 2, L = S + 2 > S + N. Both HOLD by reading. The ISO C UB is real in principle. I did not test whether gcc exploits it; the V1 runs at c0084 (find-all includes lo = N calls) moved no answer for gccR.

### V3 = LOOP-4 (no PLACE clause for the WL pair): HOLDS
- Reading: §4's EXCLUSIVITY sentence admits the WL pair "ONLY as `^#undef ..._WL$` followed by a line EQUAL to the line after the `#else` of OFF's WL block for that name, and only where the same artifact's inserted text also holds that site's admitted WV pair". It has no position clause. "after that pair" appears only in the sentence on what bracket B WRITES, not in the lint's rule.
- I checked the critic's `loop/lint67.py` (its `walk_pairs_amended` implements exactly that sentence on top of U3's own `simd_floor_check` legs) and ran a copy, with only its output dir mine: `python3 -I verify/v3/lint67v.py verify/v3/out '\b(\d{4})\b' --no-captures`. Lines:
  - `L0 2 issues ["guard lint: '#undef RX_MF1_WL' inserted", ...]` (unamended: reds), `L1 0 issues []` (amended, correct placement), `ron gcc-calls-wv 1 clang 1`, `ANS_gcc eq`, `ANS_clang eq`.
  - `NEAR wl_after_use: lint 0 []; b 1; gcc-ans eq; clang-ans eq; gcc-calls-wv 0`
  - `NEAR wl_before_bracket: lint 0 []; b 0; gcc-ans eq; clang-ans eq; gcc-calls-wv 1` (harmless, as the finding says).
- My own check of the after-use text (`verify/v3/out/n_wl_after_use_pp.c`, 397 lines): `#undef RX_MF1_WV` is at line 111, the statement's `RX_MF1_WL(..)` use at line 124 and `#undef RX_MF1_WL` at line 396 (after the use). Preprocessing it myself: `gcc-16: 0 wv calls`, `/usr/bin/clang: 1 wv calls`. The correct placement gives `gcc-16: 1`, `clang: 1`. gcc-16 does not call `<H>wv`: HOLDS.
- Leg (b) under a chosen CC, using my own `verify/v3/legb_v.py`, which calls U3's `F.pp_issues` on the files above (OFF with its `#if 0` edit, count 1):
  - `gcc-16 n_wl_after_use leg (b) issues: 1`
  - `/usr/bin/clang n_wl_after_use leg (b) issues: 0`
  - `gcc n_wl_after_use leg (b) issues: 0` (the Mac's bare gcc is Apple clang)
  - Control, correct placement: `gcc-16 b_armv8-a leg (b) issues: 0`, clang 0, gcc 0.
  So leg (b) passes under clang and is red under gcc-16. HOLDS.
- Five-compare site: `u3tree/build/pcrec -p rx --features all -fmemfn-simd --pattern '[jkxzq][a-z]'` (header `Pattern: [jkxzq][a-z]`) prints `grep -c '^#undef RX_MF1_WV'` = `1`, and line 106 is `#define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c);`. U3 does render a vector walk there: HOLDS. "R-67 writes no WL" holds for the DESIGN (§3: 5 compares keep today's text). Caveat, not refuting: the PROTOTYPE transform `census.r67(off, 'Qs')` DOES write WL at this pattern (`WL in text 3`) and at the 33 band-5 compare rows of kit/pop_Qs (e.g. c80448 r.c carries `_WL(`). So the prototype evidence does not model §3's band exclusion, and the bidirectional rule LOOP-4 asks for has no prototype witness.

### V4 = LOOP-7 + LOOP-12 (static machine code, gcc-16 -O2 arm64): LOOP-7 HOLDS; LOOP-12 PARTLY (n0569 holds; c0032 not on every letter)
- Tool: my own `verify/loops.py` prints the smallest back-edge loops that hold an `ldrb`, read from `objdump -d --no-show-raw-insn`. Rows were copied from kit/pop_Qs and compiled with `gcc-16 -O2 -w -c` (a.c = today, r.c = R-67).
- LOOP-7, table sites. I drew 8 at random with `random.seed(7)` from the 207 `form == 'tab'` rows (c0228 `\p{ID_Start}`, c0161 `\p{Upper}`, c0251, c0400, c0090, c0103, c0314, c0109) and added c0068. TODAY's walk loop at all 9 is the same 6 instructions, for example c0228:
  `d4 add x1,x1,#1 / d8 cmp x3,x1 / dc b.eq _rx__one_local+0x20 (exit, forward) / e0 ldrb w2,[x5,x1] / e4 ldrb w2,[x4,w2,sxtw] / e8 cbz w2, _rx__one_local+0x48 (= 0xd4, the back edge)`.
  On a no-match byte (table byte 0) the only taken branch is the `cbz` back: one taken jump a byte. c0068 today: `24 add / 28 cmp / 2c b.eq ltmp0+0x6c / 30 ldrb / 34 ldrb [x5,w4,sxtw] / 38 cbz w4, ltmp0+0x24`, the same. R-67 at the 8 drawn sites is the same 6-instruction cbz loop. At c0068 R-67's walk loop is 7 instructions: `17c add x4,x4,#1 / 180 add x2,x2,#1 / 184 cmp x5,x4 / 188 b.eq .. / 18c ldrb w0,[x4] / 190 ldrb w0,[x6,w0,sxtw] / 194 cbz w0, back`. That is the critic's second counter, still one taken jump. So the premise "today's table loop already takes one jump a byte" HOLDS at 9 of 9. (Static only; no timing.)
- LOOP-12, n0569 `(?:[.!?])` (today's WV tests `== 33 || == 46 || == 63`). `_rx__search` starts at 0x8c.
  - R-67: `ac ldrb w4,[x2] / b0 cmp w4,#0x3f / b4 b.hi _rx__search+0x34 (= 0xc0, FORWARD over lsr/tbnz) / b8 lsr x4,x6,x4 / bc tbnz w4,#0,+0x48 (stop, out) / c0 add / c4 cmp / c8 b.ne _rx__search+0x20 (back)`. Every byte above '?' takes `b.hi` forward and then `b.ne` back: two taken jumps on every letter.
  - Today: `18 add / 1c cmp / 20 b.eq ltmp0+0x54 / 24 ldrb / 28 cmp w4,#0x3f / 2c b.hi ltmp0+0x18 (back)`: one taken jump on every letter. HOLDS.
- LOOP-12, c0032 `[a-c-e]` (stops '-', a-c, e). R-67's loop: `ac ldrb / b0 sub w4,w4,#0x2d / b4 and #0xff / b8 cmp w4,#0x38 / bc b.hi 0xc8 (FORWARD to the add) / c0 asr x4,x6,x4 / c4 tbz w4,#0,0xdc (stop, out) / c8 add / cc cmp / d0 b.ne 0xac`, with `x6 = 0xfe8ffffffffffffe` (`mov x6,#-2; movk x6,#0xfe8f,lsl #48`).
  - The forward `b.hi` is taken only where `(c - 0x2d) & 0xff > 0x38`, i.e. c > 'e' or c < '-'. That covers lowercase f-z and the space (two taken jumps there).
  - Uppercase A-Z (0x41-0x5a gives 0x14-0x2d <= 0x38), the digits and 'd' do NOT take it. They fall to the bit test, whose bit is set (not a stop), so `tbz` falls through and only `b.ne` back is taken: one jump.
  - So at c0032 the sentence "a FORWARD taken branch on every letter" FAILS for uppercase. It holds for lowercase f-z, the bulk of prose. Today's loop at c0032 is `... cmp w4,#0x38 / b.hi back`: one jump for the same lowercase bytes. LOOP-12's conclusion, R-67 slower than today on prose at c0032, survives for lowercase text. The "every letter" wording is exact only at n0569.

### V5 = LOOP-10 (cover cells hold no walk): HOLDS at main; the capu4d4 consequence was not verified
- Review tree HEAD `129b49c1d` (`git rev-parse --short HEAD`). The 12 patterns are §8.3's. c21's `(?<nnn..>a)` was taken as `(?<nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn>a)` (32 n), from `capnight_evidence/manifest.tsv` at 129b49c1d.
- Command per pattern: `build/pcrec -p rx --features all -o verify/v5/cI.c --pattern P`, then `grep -c '#define RX_MF[0-9]*_WV('` and `grep -c '_WV('`. Output for all 12: `WV=0 WVuse=0` (for example `4 \b(\w\w)\b all: WV=0 WVuse=0`, `2 (\d{4})-(\d{2})-(\d{2}) all: WV=0 WVuse=0`). Each file's `Pattern:` header matches its input. At default options (no `--features all`), 7 of the 12 refuse (module required) and the other 5 have WV=0.
- Controls: `\b(\d{4})\b --features all --no-captures` gives 1 WV define, and `\b\d{4}\b --features all` gives 1. But `\b(\d{4})\b --features all` WITH captures gives 0. So at main a capturing pattern takes no walk at all, and the 0-of-12 count is a property of the capture route. Cell c19's `(ab)` artifact has a `memchr(subject + pos + 1, 98, ...)` scan, consistent with the critic's "libc memchr-class" reading of the ~110-cycle cells.
- Limit: the §8.2 re-run builds the `sp` (groups-on) arm on lane/capu4d4 merged with R-67. Whether THAT arm routes any cover cell through a B-walk is not answered by main's binary. I did not build capu4d4. LOOP-10's conclusion ("an empty set") is therefore verified for main's text only. The critic said the same ("not examined here").

### V6 = LOOP-5 + LOOP-6 (counts and reading): HOLDS
- Count over kit/pop_Qs/stage1.json (my own python, not hotg.py): the per-kind totals are `('rx_mfk_c < k', 17)` and `('rx_mfk_c + k >= rx_mfk_n', 10)`, i.e. 17 + 10 = 27. Distinct rows: `left 17 right 10 union 22 both 5`; distinct site entries: `guard sites 22 rows 22` (no row has more than one site). The class is 22 DISTINCT sites, not 27. §2.3 ("27 of 605 sites have such a guard") and §8.1 ("the 27 edge-guard sites' class") sum the two kinds over 5 doubly counted sites. HOLDS.
- loopwhy_rule.md (R/rulings/), part 1 mark 3, verbatim: "3. on `near`, Q's mean of jumps is at most O's and at most F's;". Part 2: "F is read by the same three marks beside it. Cells over 1.10 are listed with their cause." and "**If one mark fails the rule fails.** No exception is picked from this run." The second rule: "**Arms, texts, marks:** those of the first rule, part 1 and part 2 word for word, over this list."
- §8.1 says "its marks word for word" and then "F is not an arm". Mark 3 names F, so it cannot be applied word for word without F: the claim is inconsistent unless mark 3 is re-worded. HOLDS.
- §12 Q3: "judged as their own stratum in R-67's run; if that stratum fails, the row narrows to 1 to 4 compares". §8.1: "Stratified, reported per stratum and judged on the whole". These two sentences give different verdict procedures for one run: the whole can pass while the table stratum fails. Under loopwhy's "No exception is picked from this run", narrowing after the data is a picked exception unless it is frozen beforehand as the rule. HOLDS (reading). §8.1 also gives no consequence if the five-compare "second null" moves. Confirmed by reading.
- Small one: the §8.1 heading says "part 2 after 01:00", its body says "(cycles, quiet box, after 01:15)", and loopwhy_rule.md says "after 01:15". HOLDS.

### V7 = LOOP-2, LOOP-9, LOOP-11 (brief)
- **LOOP-2: HOLDS, with one wording correction.**
  - The handle is written about 43 times. Command: `grep -oiE 'mf1_' kit/pop_Qs/ID/{a,r}.c | wc -l`. Output: `c0003 a=41 r=84 diff=43`, `c0084 a=59 r=102 diff=43`, `n0569 a=29 r=72 diff=43`. That is about 43 handle uses added, not §7's 8.
  - Size over kit/pop_Qs/stage1.json (rlen - dlen): `n 605 max (722, ...)`; `covered n 572 median 636.0 min (614, 'c0013', '1', 'cmp') max (704, 'n0576', '4', 'cmp')`. The covered worst is 704: HOLDS.
  - Correction: 722 is reached at THREE sites, all band 5-8 compare walks (five-compare, outside the covered row): `('c80448', '5-8', 'cmp', 16), ('c80449', '5-8', 'cmp', 24), ('c80450', '5-8', 'cmp', 31)` (id, band, form, w). "722 is c80448" is one of three. The conclusion, that 722 is the excluded band's, stands.
- **LOOP-9: HOLDS (header text).** u3tree `tests/memfn/routing_shape.py` lines 31-33: "The clause names the walk names only; widening it to every `#define` in a body is a separate change (trigger: a second macro family written by the kit)." I did not re-run the 0-in-body count over the 605 r.c.
- **LOOP-11: HOLDS.**
  - U3 ON `\b(\d{4})\b` at `-fmemfn-simd=x86-64-v3` (`verify/v3/out/on_x8664v3.c`, header `Pattern: \b(\d{4})\b`, `#if defined(__clang__)` at lines 30 and 420): `/usr/bin/clang -target x86_64-apple-macos -O2 -c` gives `rc=0`. With `-U__clang__`: `error: always_inline function '_mm256_loadu_si256' requires target feature 'avx', but would be inlined into function 'rx_mf1_wv__w32' ...` and `error: AVX vector return of type '__m256i' ... without 'avx' enabled changes the ABI`, `rc=1`. This is U3's own text, without R-67.
  - U3 ON arm64 (`on_armv8a.c`, includes arm_neon.h): `gcc-16 -O2 -c` gives `rc=0`. With `-U__GNUC__`: `.../gcc/16.2.0/.../include/arm_neon.h:2597:10: error: lane index must be a constant immediate`, `rc=1`. Control: OFF (`off_armv8a.c`) with `-U__GNUC__` gives 0 errors. The failure is inside gcc's arm_neon.h, as the finding says. I did not trace which `__GNUC__` test in that header causes it.

### Coordinator's long job
- STATUS.txt at verify close: "full-population job: WAITING for the Mac suite lock (10:14)"; `kit/results/` empty. Nothing here rests on it.
- Budget used: about 130 compiler/pcrec invocations.

## End
VERIFY COMPLETE
