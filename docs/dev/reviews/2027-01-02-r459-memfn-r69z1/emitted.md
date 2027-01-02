# Critic emitted, round memfn-r69z1

## Findings

### EMIT-1 The gcc arm does pointer arithmetic on the legal NULL subject (`NULL + 0`), which BASE's loop never did
SUSPECTED (no sanitizer here reports it: gcc 13..16 never check a zero offset on NULL, clang 21 stopped; a clang before 21 reports it only with the `#if` forced, and by itself takes the other arm). Input: any two-arm pattern, e.g. `(?<![a-c])\d`, `rx_search(NULL, 0, 0, NULL)`, legal by match_api.md [3.1¶8]. Seen: `*rx_mf1_p = rx_mf1_s + rx_mf1_c, *rx_mf1_l = rx_mf1_s + rx_mf1_n` is evaluated with s NULL and both offsets 0, undefined in C11/C17 (defined only from C2y on); BASE's loop reads `c < n` first and forms no pointer. Answers are right (0) on gcc-13/gcc/gcc-16/clang at -O1 with ASan+UBSan, both arms. K27 (docs/testing.md, the NULL-subject rider) treats exactly this class, "technical UB in emitted code", as a bug; its check compiles a memchr artifact only, so it cannot see this site.
Severity: answer (theoretical; no wrong answer seen). memfn/src/window_find.c wf_loop_define (START, LIM). Effort: small. Fix: state in tuning.md [2.67¶5] that a NULL subject of length 0 gives NULL + 0 and that gcc defines it in practice, or have the K27 rider also run one two-arm artifact; a guard in the loop would owe a timing and is not worth it.

### EMIT-2 Under gcc-16 the gcc arm's loop carries a second counter at the sites read, edge test or not: one more instruction a byte than BASE where no jump is saved
CONFIRMED (listing and instruction count, no timing). Input `(?<![a-c])\d`, default flags, `-std=gnu11 -O2`. gcc-16 SUBJECT's no-match loop: `add $1,%rax; add $1,%rdx; cmp; je; movzbl; sub; cmp; ja` = 8 instructions, one taken jump (P and C both counted); BASE's: `movzbl; sub; cmp; jbe; add; cmp; jne` = 7, one taken jump. gcc 15.2 keeps one counter here (7 and 7). Command: `bash emitted/lst.sh subject gcc-16 '(?<![a-c])\d'`.
Counted over a 31-pattern sample of the two-arm pool (`emitted/hotb.py`, shortest cycle through a byte load, `emitted/hotb.log`): gcc-16 has MORE instructions a byte than BASE at 23 (15 of them with no taken jump saved), the same at 8, fewer at 0; gcc 15.2 fewer at 11, same at 20; gcc-13 and gcc-14 fewer at 30 (one unread). Of the corpus's 7 two-arm byte patterns gcc-16 is one instruction worse at 5 (`(?<![a-c])\d`, `(?m).$`, `[A-C]*\b[a-c]`, `[a-z]*\b[0-9]`, `\b[A-Z]`), all with one taken jump before and after.
tuning.md [2.67¶3], last sentence, says gcc keeps the second counter "where the window's test reads the candidate's own offset (a test at the start or the end of the text)". Both halves are wrong on x86: the compiler the row was timed on (15.2) kept none at any site read, including such tests (`(?<![a-c])\d`, `(?m)\s$`, `\b[A-Z]\b`), and gcc-16 keeps one also where the test reads no offset (`(?<=[a-c])[A-Z]`, test `s[c - 1]` in a-c).
Severity: speed (by listing; whether it costs cycles is the timing's question, and no gcc-16 timing is cited in the row) and doc. memfn/src/window_find.c wf_loop_define, gcc arm; docs/spec/tuning.md [2.67¶3], [2.67¶4]. Effort: doc small; a cure owes a timing. Fix: correct ¶3 to what each gcc does, and say in ¶4 that the x86 verdict is gcc 15.2's alone, gcc-16 owed.

### EMIT-3 At class z the kept window-bound test is dead and adds about four instructions a stop that BASE's machine code does not have; the comment says the opposite
CONFIRMED (listing). The bound test survives: gcc 15.2 `(?<![a-c])\d`, stop path `mov %rdx,%rsi; sub %r8,%rsi; cmp %rdi,%rsi; jae`, before the window's test; also in `(?<=[a-c])[A-Z]`, `(?m)\s$`, `\b[A-Z]\b` and under gcc-16 (there `cmp; jae`, C being counted). BASE's listing of `(?<![a-c])\d` has none: from `jbe` it goes straight to the load of `s[c-1]`, gcc having threaded the walk's own bound through; the bound is compared once, at a match. At w = d = 0 `P < L` already proves `C < N`, so the new test can never fail.
window_find.c's "THE STOP PATH'S BOUND" comment justifies the test "as today's loop (the #else arm) does after its walk" and "this form has today's"; true of the text, and of w > d, whose text this change deleted, not of the machine code at the only class the row now holds. tuning.md [2.67¶2] repeats it.
Severity: doc / design (no speed claim: the class held its timing with the test in). Effort: small. Fix: say in the comment and ¶2 that at class z the test is redundant and is kept because this exact text is what was timed; do not remove it without a timing.

### EMIT-4 tuning.md [2.67¶3] gives no cost for a vector level, where the whole two-arm block is emitted and then replaced
CONFIRMED. Added source bytes over BASE, -p rx (`emitted/bytes.py`): default two-arm 651 to 713 (22 patterns), raised 686 to 748 (10), one-arm 197 (15); at `-fmemfn-simd=x86-64-v3` two-arm 895 to 957, raised 930 to 992, 244 more: the `#if` block with both arms, then `#undef` and a byte copy of the `#else` line. No compiler ever uses the first block's WL at a vector level. The size decisions leave the 244 out (limits.md [8.3¶1], which names the pair but no figure), so this is source length only, no rung moves.
Severity: size / doc. Effort: small. Severity is low. Fix: state the vector level's figure and the one-arm 197 in ¶3. (The shape itself follows the "ON text minus brackets is the OFF text" rule, so no change of form is proposed.)

### EMIT-5 tuning.md [2.67¶5] names a leading `\b` as the raised start; most leading `\b` sites have no raise
CONFIRMED. `\b\d`, `\b[A-Z]`, `\b[a-z]`, `\b[a-cx-z]` emit the plain START `s + c`, their test holding `c < 1 ||`; the clamp `c < n ? c : n` appears at `(?<=[a-c])\d`, `\B\d`, `\b\s`, `\b[\x80-\xff]`. Severity: doc. Effort: one phrase. Fix: use a lookbehind, `(?<=[a-c])\d`, as the example.

## PROBED-AND-HELD

- Reach, own pool 1 (600 emits: 24 contexts x 15 sets, plain / -i / utf8): 121 two-arm, 52 two-arm with a raised start, 0 one-arm, 427 no loop macro. (Answer runs: below.)

- ANSWERS: 0 mismatches and 0 sanitizer reports. 315 generated pattern+flag rows that reach the macro: 141 two-arm (121 + 8 + 12), 65 two-arm with a raised start (52 + 13), 109 one-arm (106 + 3); each in three arms (gcc asis, clang if1, gcc if0), against libpcre2 at every start under ASan+UBSan: 801,379 cells an arm (359,421 / 171,633 / 270,325), 2.40 million in all. Subject lengths 0 to 40, minimum 0, the empty subject in every pool. Flags reached: none, -i, -e utf8, --ucp, --no-captures, --engine=dfa, -fmemfn-simd=x86-64 and x86-64-v3. A few rows repeat a pattern under other flags.
- NOT REACHED by any pattern of mine: --engine=vm with or without -fprefilter (122 emits, 0 macros), compound artifacts (162 alternations with an anchored part: 15 rows hold a macro, none of them compound), run compares in the test (lookbehinds of two or more positions). So nothing is claimed of those.
- Class of the admission predicate: no site found that it admits and should not. F and C after the loop: C is read only where F = 1 (`f ? c : miss`), and the gcc arm sets C before the test; C stays at the start on a miss and is not read.
- Start past the end: `search_from > n` returns before the macro; the raise past a short subject (start = n, or n = 0) is clamped and answers 0, in the cells above.
- NULL subject with n = 0: `(?<![a-c])\d`, `(?<=[a-c])\d`, `\d`, BASE and SUBJECT, gcc-13/gcc/gcc-16/clang, arm asis and if1: 48 runs, all rc 0, no report (but see EMIT-1).
- Names: one translation unit holding four artifacts of one `.rxt` source with four targets (prefixes one, two, three, four; two-arm, raised, two-arm, one-arm): builds with gcc-13, gcc, gcc-16 and clang, no warning from the artifacts at -Wall -Wextra -Wshadow; 397,988 cells against a hand-written reference, 128,509 matches, 0 bad, subject length 0 to 8. The body's own names `<p>_mf<h>_p` and `_l` meet none of the four argument names.
- WARNINGS at -Wall -Wextra -Wshadow: 0 in BASE and SUBJECT, five compilers, 138 pattern rows (90 default, 24 at each x86 level). One two-arm pattern at -Wpedantic -Wconversion -Wsign-conversion -Wcast-qual -Wc++-compat and under gcc -fanalyzer: same as BASE.
- CLANG's machine code equals BASE's: 90 of 90 default rows, 24 of 24 at x86-64 (-march=x86-64), 24 of 24 at x86-64-v3 (-march=x86-64-v3).
- ONE-ARM machine code equals BASE's under all five compilers: 30 of 30 default, 8 of 8 at each level. At both x86 levels the two-arm and raised sites equal BASE's too, under every gcc (16 of 16 a level).
- SIZE, two-arm and raised, default, gcc -O2 (`size` text): -80 to +240 bytes an object; the macro is inlined into _match, _next, _next_n and _search, so the growth is a few small functions' (largest seen in one function: gcc-13 `\b[a-cx-z]\b`, _search 201 to 377). Compile time, one unrepeated run each: no large change, largest ratio 1.09 on the two-arm rows, 1.39 over all rows, where the text compiled gives the same code, so that is noise.
- armv8-a text read by eye (`(?<=[a-c])\d`): clamp present, `#undef` and the one-arm WL after the block, equal to the `#else` line. Not compiled: no cross compiler here.
- Listings read, loop body: as the comment says, one loop over P with one taken jump a byte, the stop path out of line (gcc 15.2: 4 patterns; gcc-16: 2).
- Budget: about 3,500 pcrec and 3,100 cc runs, over COMMON's 2,000 of each.

## End

CRITIC COMPLETE
