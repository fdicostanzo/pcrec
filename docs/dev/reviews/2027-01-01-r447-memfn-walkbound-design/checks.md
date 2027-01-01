# CRITIC checks: r447 memfn-walkbound-design

## Findings

### CHECKS-1 — §6.2 as written is a WEAKER check than R-67's walk-loop form it amends; three fear-class edits stay GREEN under it (CONFIRMED; design; effort small; blast: the check + S5991's reason; §6.2)
I implemented §6.2 from its text (`checks/shape62.py`: per witness (pattern, d, w), LIM substring `*<H>l = <H>s + LIM;`, then
`<H>c = (size_t)(<H>p - <H>s); if (!(<H>c + w < <H>n)) break; if <UP>_MF<h>_WT(`, the same bound in `#else`, window-LIM red at
w > d, block at file scope) over 8 witnesses (d=0 chain w=2 `\b[P-R]{2}[a-z]\b`; bit test d=0 w=2 c0083; bit test d=1 w=3
`[a-z][QXZ][a-z][a-z]`; chain d=1 w=2 `[aeiou][0-9][0-9]`; RAISE d=0 w=1 `\b[\xc7-\xff][A-Z]`; w=d=3 `\d\d\d[#@!]`; w=d=2
c0084; w=d=0 c0000). mend: 8/8 GREEN; r67 (S6075's form): 8/8 RED. The four in-script controls: RED on every witness where
they can bite. But hand mutations of the mend's EMITTED gcc-arm line that the owner's comment says owe a timing stay GREEN
under §6.2's text (on W1 and W3 alike):
- F1 the fold moved into the loop head, test kept: `for (; rx_mf1_p + (w-d) < rx_mf1_l; ...)` -> GREEN (LIM substring intact);
- F5 L lowered in the for-init (`for (rx_mf1_l -= ...; ...`) -> GREEN;
- F2 `__builtin_expect(.., 1)` dropped -> GREEN (§6.2 names no hint clause; the §6.1 comment says the hint owes a timing).
R-67's EXISTING check (`git show 09465a29e:tests/memfn/wrap_shape_check.py`, wl_gcc_arm/wl_shape) already pins the WHOLE gcc-arm
line as one literal (START, LIM, for head, hint, stop, `C =`, WT) and undoes the block to the deny byte for byte, over every
corpus mover (FLOORS 214/104) plus WITNESSES. The MINIMAL mend of it is two spans in wl_gcc_arm: `lim` from d (WV_WALK already
parses d) instead of w, and `if (!({bnd})) break; ` before WT with bnd the `#else` arm's w (WL_ELSE already parses it). I
applied exactly that (`checks/r67mended.py`): mend 8/8 GREEN, r67 8/8 RED; F1, F2, F3, F4, F5, F6 and all four controls RED
on W1/W3; over the 365 `_WL(` rows of the 606-row population (mend) the mended literal is GREEN 365/365.
Fix: §6.2 should say "wl_gcc_arm's literal changes in two spans (LIM from d, the stop path's bound from `#else`'s w); every
other clause, the corpus floors and the undo stand; the witness list gains d > 0 with w > d and w = d > 0 rows" — rather than
re-specifying a witness-only substring rule. As written, a builder who implements §6.2's words as the walk-loop form's new
gcc-arm clause replaces a full-line literal with two substrings.

### CHECKS-2 — §6.2's `$CC -E -P` leg: comparable only with `-D__clang__` on BOTH sides, and it adds nothing R-67's undo does not already pin (CONFIRMED, Mac; doc/maintenance; effort trivial; §6.2 last sentence, §4.2 "Text")
The sentence "`$CC -E -P` of the default equals the deny's with `-D__clang__`" reads as the flag on the default only. On the 8
witnesses (mend default vs `--memfn=no-walk-loop`, `--emit-main`): gcc-16 `-E -P -D__clang__` default vs gcc-16 `-E -P` deny:
2 lines differ on 8/8 — the SDK's stdio.h `__sputc` line (`inline __attribute__ ((__always_inline__))` vs `extern __inline
__attribute__((__gnu_inline__)) ...`): `-D__clang__` re-routes SYSTEM headers, not only WL. With `-D__clang__` on both sides: 0
lines, 8/8; clang -E -P both sides: 0, 8/8. glibc's sys/cdefs.h also branches on __clang__ (SUSPECTED same on Linux). So the
text must say "both sides preprocessed with the same flags, `-D__clang__` on both" (or compare only the matcher's statement).
The deny carrying no WL macro is NOT a problem after -E (macros vanish; 0-line diffs above). But the leg checks only the
`#else` arm, which R-67's wl_shape already holds byte for byte without a compiler (the undo: cut the block, put the `#else`
body with WT's body back, require the deny's text). It cannot see S6075 (the plant touches only the gcc arm) and it puts a C
preprocessor into a make-test python check. Either drop it from §6.2 (cite the undo) or state what it adds.

### CHECKS-3 — S6075's REACH asserts ONE of its two edits, and the only R-67 witness that holds its string is a w = d site where the LIM edit moves nothing (CONFIRMED; maintenance/design; effort trivial; §6.3, §9 Q2)
mech's REACH (run_sabotage_matrix.sh header at c51bc6c0a; tests/mech/sabotages/CLAUDE.md "ASSERT WHAT MOVES ... assert BOTH
sides") is the text each witness produces AT THE SABOTAGED SITE, one expect line per moving thing. S6075 edits two sites
(LIM's printf, the stop path's printf); its REACH names only the second's output (`if (!(rx_mf1_c + 2 < rx_mf1_n)) break; if
RX_MF1_WT(`). Of R-67's six walk-loop WITNESSES (09465a29e wrap_shape_check.py) under mend, the only one holding that string is
`[a-z]{2}[A-Z]` (d = 2 = w): there mend's and r67's LIM are the same text (`rx_mf1_s + (rx_mf1_n > 2 ? rx_mf1_n - 2 : 0)`), so
edit 1 is a no-op at the witness the REACH would most naturally name. `\d{8}` (d = 0, w = 7) is the R-67 witness where both
edits move: mend `*rx_mf1_l = rx_mf1_s + rx_mf1_n; for` + `if (!(rx_mf1_c + 7 < rx_mf1_n)) break; if RX_MF1_WT(`, r67
`rx_mf1_s + (rx_mf1_n > 7 ? rx_mf1_n - 7 : 0)` and no test. Edit 1 also has a d > 0 branch (the ternary) that only a d > 0,
w > d witness reaches (`[a-z][QXZ][a-z][a-z]`: `*rx_mf1_l = rx_mf1_s + (rx_mf1_n > 1 ? rx_mf1_n - 1 : 0); for`, bound `c + 3`).
Fix: SAB_REACH_EXPECT = both lines at a d = 0, w > 0 witness (and the d > 0 LIM line at a d > 0, w > d witness), plus a
SAB_REACH_POP on the check's own WITNESSES line (probe and floor expire separately, same CLAUDE.md).
Also: the stop path's printf is a TWO-LINE call; "the stop path's `if (!(%s)) break; ` is cut" names only the format span. Cut
alone, `bound.p` stays in the argument list and shifts every later `%s` (the WT name is printed as `rx_mf1_c + 2 < rx_mf1_n`):
the generated C no longer compiles and every suite reds for the WRONG reason. SAB_BEFORE2/AFTER2 must span both lines (replace.py
takes a raw multi-line literal). I applied both edits, so spelled, to the prototype's window_find.c: the result differs from
R-67's 40810e1a3 only in the PROTOTYPE comment and the oom line's `bound.oom || !bound.p ||` — its emitted text is R-67's, so
"R-67's first form exactly" holds for the artifact (kit/emit r67 IS that form).

### CHECKS-4 — Two of R-67's rows break under the design and §6/§10 Q1 lists neither: S5992 goes UNREACHED on the mend, S5990's anchor is the line §4.1 deletes (CONFIRMED; maintenance; effort small; §4.1, §6, §10 Q1)
I read each row at 09465a29e (fields parsed, rows not executed), counted its SAB_BEFORE in proto/{r67,mend}/.../SAB_FILE and ran
its SAB_REACH with PCREC = each prototype binary: every BEFORE occurs exactly SAB_COUNT (1) times in both trees (11/11), every
REACH passes on r67 (11/11), and on mend 10/11: **S5992 `no-wl-limit` (UNREACHED)** — its probe greps `*rx_mf1_l = rx_mf1_s +
(rx_mf1_n > 7 ? rx_mf1_n - 7 : 0); for` on `\d{8}`, the window-bound LIM the mend removes (mend: `rx_mf1_s + rx_mf1_n`). The
plant itself keeps its reason under the mend (L + 1: at d = 0 P = S + N reads `*P` = S[N], at d > 0 `P[d]` = S[N]; the stop-path
bound then breaks before WT, so only the stop byte is read past the end — still a guard-page fault, still off the literal); only
the REACH must be re-aimed (`*rx_mf1_l = rx_mf1_s + rx_mf1_n; for`). **S5990**: SAB_BEFORE is `static const char gnuc_if[] =
"#if ...";` in wf_loop_define — §4.1 says "R-67's local gnuc_if[] goes" into one kit.h constant shared with pffind.c's
PF_WALK_ROT_IF. replace.py then refuses (anchor count 0). Re-anchored on the shared constant, S5990's one plant flips R-72's
landmark-walk `#if` too (S6033 anchors elsewhere, on walk-rotated's option read, so no row collides): the row becomes a two-site
plant whose SAB_SUITES/REACH should name both forms (simdfloor and landwalk), or the constant is planted per reader. S5999 (a
compiler test in loop_walk_holds) is untouched by the mend. S6017 holds: anchor 1/1, REACH passes on mend, and its plant stays
answer-identical and shape-only (at N = 0 < |clo| = 1: mend START = S + 1 > L = S, no iteration — same as r67's L = S).

### CHECKS-5 — T is a second constant the design does not place: at the build's interim default T = 4 the shape check's bit-test literal, two of its WITNESSES and the REACH of S5994/S5998 all go red/UNREACHED; `walk-loop-bits` and T get no planted row (CONFIRMED by reading + population count; design/maintenance; effort small; §3.2, §3.4 "Main's guess, 4, is the build's default until the reading", §6, §7.4)
R-67's wl_gcc_arm (09465a29e) spells a bit test at EVERY candidate with n >= 3 written compares ("THE BIT-TEST CLAUSE is the
literal itself"). §3.2 makes the default write it only from T compares, T = 4 until draw A is read. Then: (i) every 3-compare
candidate mover is a chain in the default artifact and the literal reds it — over the 606-row population (mend), 43 of the 91
bit-test sites are 3-compare (48 are 4-compare); (ii) R-67's witnesses `(?:[.!?])` (3 compares: `== 33 || == 46 || == 63`) and
`[^ac]` (3: `<= 96 || == 98 || >= 100`) lose their bit test, so their substrings `(0x40002001ull >> ` / `!((0x5ull >> ` red;
(iii) S5994 and S5998 REACH exactly `(?:[.!?])`'s `0x40002001ull >> ` in the DEFAULT artifact: UNREACHED at T = 4, and S5998's
plant (`1 ||`: always the chain) is then equivalent to the default at every 3-compare site. §3.2 handles only T = none (the
rows go). The check, "written from the design, never read off the kit", needs its OWN T (a written constant beside
WALK_LOOP_CMPS) that §7.4's "the lane sets it" must move in the same commit, and S5994/S5998's witness must be a k >= T
candidate (or the REACH pass `--memfn=walk-loop-bits`). Also: the new pair row's deny/force and T itself are answer-identical
levers whose only detector is this check, yet no row plants them (cf. S5996 "deny unread" for walk-loop): e.g. T off by one,
or `no-walk-loop-bits` unread — name them in §6 or say why not.

### CHECKS-6 — §4.3's fold census, as whole-object equality with the S6075 text, has no input that turns it red; its natural control (w = d) is excluded, and at w = d > 0 gcc does NOT drop the test (CONFIRMED DIRECTIONAL gcc-16 16.2 arm64 -O2/-O3; Linux SUSPECTED; design; effort small; §4.3, §2.2 "At w = d")
§4.3 reds a row only when NEW's gcc object EQUALS the S6075 text's. I compiled mend vs r67 (= S6075's artifact) for 8 witnesses
at -O2 and -O3 (32 compiles): the .o differs on 8/8 at both levels, INCLUDING w = d = 0 (`[ab]|[cd]`, c0000's class, 280 of
the 365 population sites), where the stop-path test `c < n` is logically dead under `P < S + N`: there gcc-16 does drop it in
`rx__search` (that function's asm is identical to r67's), yet the object differs in the statement's other inlined copies
(rx__one_local, rx_next_n, rx_next, rx_search, rx_search_in, main). And a hand text whose test is dead by its own LIM (W1
`\b[P-R]{2}[a-z]\b` with LIM at the window bound and the test KEPT, my F3) is 6 asm lines from mend and 31 from r67: gcc-16 keeps
the dead compare. So whole-object equality is a sufficient-only signal for a fold that gcc never produces in one piece; a
partial fold (dropped in one inlined copy, a different layout) reads DIFFERS = pass. I found no input that makes it red.
Fix: count per function what r69d's own probe counted (`probe.txt`: compares against `n` in the stop path of `rx__search`,
and each inlined copy), red when the stop path holds none at a w > d row; and use the w = d = 0 rows as the planted-known
positive control (they MUST read "folded" in rx__search), so the census shows it can say red.
Separately, §2.2's "At w = d the window's bound is the walk's: gcc drops the test" is false at w = d > 0 on gcc-16: W7
`[aeiou0-9_]{2}[A-Z]` (c0084, d = w = 2) keeps `add x2, x6, x4; cmp x1, x2; bls` after the stop's compare in rx__search (r67:
absent), W6 `\d\d\d[#@!]` (d = w = 3) likewise — the LIM's `(N > d ? N - d : 0)` clamp hides the implication. Those rows (3
of 365 in the population: (1,1) ×1, (2,2) ×2) pay the stop-path compare, are outside the census ("only rows with w > d") and
are never reported apart in §7. Either include w = d > 0 in the census and §7's "reported apart", or correct §2.2's claim.

### CHECKS-7 — §6.2's rule text: three precision gaps a literal builder trips on (CONFIRMED; doc; effort trivial; §6.2)
(a) The bound template `if (!(<H>c + w < <H>n)) break;` at w = 0 is `rx_mf1_c < rx_mf1_n` (wf_bound writes no `+ 0`); w = 0 is
the population's commonest class (280 of 365 sites). (b) "Red when LIM is the window's bound" and the control "LIM written
with w" cannot bite at w = d (the two LIMs are the same text): my control on W6 `\d\d\d[#@!]` (d = w = 3) stays GREEN, so each
in-script control must name a w > d witness or it is a control that cannot fail. (c) The witness tuple's d is the KIT's stop
choice, not a fact of the pattern: `[aeiou][0-9][0-9]` walks at d = 1 (the vowel set, 5 compares, is out of the band), where a
reader of the pattern alone writes d = 0. "(pattern, flags, d, w) written from this design, never read off the kit" invites
false reds on any stop-choice change; R-67's form reads d from the walk macro's body and w from the `#else` bound (the other
arm of the same artifact), which is the independence it needs — say so, or make a stale d report "witness lost its class"
apart from "bound folded".

## PROBED-AND-HELD
Matrix (stated after the fact, within budget): about 680 pcrec compiles (606 population rows on mend once; 8 witnesses x
{mend, r67} x {default, deny}; 11 REACH probes x 2 trees; about 30 single probes) and about 170 C compiles/preprocesses
(gcc-16 -S/-c at -O2/-O3, clang -c at -O2/-O3, 32 `-E -P`). Shortest witness: `[ab]|[cd]` (w = d = 0); the population reached:
the 365 `_WL(` sites of u2time_pop.tsv.
- §6.2 as I implemented it from its text: mend GREEN 8/8 witnesses, r67 (S6075's form) RED 8/8; the four in-script controls
  RED on 30/31 (witness, control) cells where they can bite (the 31st, "LIM with w" at w = d, is CHECKS-7(b)).
- Fear-class edits RED under §6.2-as-text: LIM at the window bound with the test KEPT (W1, W3); the test moved after WT (W1,
  W3, W6, W8); the bound rewritten as `__builtin_expect(.., 0)` (4/4). GREEN under it: CHECKS-1 (F1, F2, F5).
- R-67's wl_shape with its literal mended in two spans: mend GREEN 8/8, r67 RED 8/8, every control and F1..F6 RED (34/35
  cells; the 35th is the w = d no-op); population 365/365 GREEN.
- `-E -P`: clang and gcc-16-both-`-D__clang__` default == deny, 8/8 (0 lines).
- The stop-path printf the plant cuts and the LIM printf: after S6075's two edits the prototype source equals R-67's but a
  comment and the oom line; the emitted artifact is kit/emit r67's.
- R-67's rows S5990..S5999, S6017: SAB_BEFORE count 1 in both trees (11/11); REACH on r67 11/11; on mend 10/11 (S5992 is
  CHECKS-4); S6017 still shape-only and answer-identical under the mend by hand-execution at N = 0; S5992's plant still reads
  S[N] under the mend (reason kept); S5993 (reads P[0] at d = 2) still answer-visible.
- §4.2's clang leg CAN go red: clang -O2/-O3 .o of the default == deny (W1, W3: 4/4 EQ), and the S5990 form (`#if
  defined(__GNUC__)`) DIFFERS 4/4; S6075's artifact == default under clang 4/4 (the plant is clang-invisible, as claimed).
- Id space: S5990..S5999, S6017, S6075 are free on main c51bc6c0a (tests/mech/sabotages lists S6000, S6011..S6089 with gaps
  at those ids). cloud_mech_check.sh FAILs a sabotage in no shard (DROPPED): the landing must regenerate
  tests/ci/cloud_mech_shards.tsv (`make cloud-reweight KIND=mech`, as r67loop1 did for S6017) rather than merge the lane's copy.

## End
CRITIC COMPLETE checks
