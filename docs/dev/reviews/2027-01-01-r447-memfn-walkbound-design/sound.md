# CRITIC sound: r447 memfn-walkbound-design

## Findings

### SOUND-1 — §6.3's last sentence: cutting the bound alone is seen by ASan, NOT reliably by the answer tests (CONFIRMED, Mac DIRECTIONAL)
- Subject: §6.3 last parenthetical, "Cutting the bound alone would NOT be answer-identical at w > d: the test would read past the
  subject, which the answer tests and ASan see".
- Repro: mend artifacts of R-67 census rows (u2time_pop.tsv), gcc arm's `if (!(rx_mf1_c + W < rx_mf1_n)) break; ` cut by hand
  (`sound/h/mut.sh DIR cut`: one regex substitution on the first `#define RX_MF1_WL(` line, nothing else), built (a) gcc-16 -O2
  and (b) clang -O1 -fsanitize=address,undefined -U__clang__ (gcc arm under ASan), driver `sound/h/rxd.c` calling
  rx_search at EVERY start offset 0..N over exact-size malloc'd subjects, compared with the unmutated `#else` arm
  (gcc-16 -O2 -D__clang__).
- Observed, 5 rows with w > d: ASan heap-buffer-overflow in rx__search on 5 of 5 (c0406 d=1 w=3, n0548 d=1 w=2, c0085 d=0 w=3,
  c0086 d=0 w=7, c0082 d=0 w=15). Answers under plain gcc-16 -O2 differed on 1 of 5 only (c0406: 684 differing lines);
  on 4 of 5 the over-read variant's answers EQUAL the `#else` arm's over every start offset of ~580-950 subjects. At w = d
  (c0084 d=w=2, n0553 d=w=1) and w = 0 (c0000) the cut is harmless (no ASan report, answers equal), as the text predicts.
  Harness control: the same rows with the gcc arm's bound moved to `c + (W+1) < n` ("plusone") differ on 4 of 4 rows with w > 0.
- Expected by the text: "the answer tests ... see". They see it only when the byte past the subject happens to satisfy the
  test; an answer suite over NUL-terminated or padded buffers need never see it. What does see it reliably: ASan (`make asan`,
  opt-in) and §6.2's own in-script control ("the bound line cut").
- Severity: doc (the claim is the design's reason the cut-alone edit is not the feared one; the PROTECTION for it is the shape
  check, not the answer tests). Effort: one sentence ("which ASan and the shape check's bound-cut control see; the answer tests
  only by chance"). Blast radius: §6.3 and, if copied, the §6.1 comment/spec ¶3.

### SOUND-2 — §2.2/§2.3 give no LIM for d < 0; the literal §2.3 substitution would write a limit that misses every match there; unreachable today only by R-67's eligibility clause, which the design does not cite (CONFIRMED text / unreachable)
- Subject: §2.2 "LIM = `S + N` at d = 0, `S + (N > d ? N - d : 0)` at d > 0"; §2.3 "the LIM line reads the stop's offset
  `w->off[w->stop_ix]` where R-67's reads `w->chi`".
- Hand-execution, literally: R-67's line is `if (w->chi) kb_printf(&lim, "%s + (%s > %d ? %s - %d : 0)", ..)` (proto/r67
  memfn/src/window_find.c:349). Substituting `w->off[w->stop_ix]` for `w->chi` gives, at d = -1, `S + (N > -1 ? N - -1 : 0)`:
  N is size_t, -1 converts to SIZE_MAX, the condition is false, L = S, the loop never runs, F = 0 at every candidate: every
  match missed. Run: `size_t n = 5; (n > -1 ? n - -1 : 0)` prints 0 (gcc-16 -O2, `sound/t/neg.c`). The coordinator's prototype
  avoids it by writing `> 0` (d <= 0 -> `S + N`), which is NOT the text's literal form.
- Why it is unreachable today: R-67's loop_walk_holds (proto/r67 memfn/src/window_ren.c:519) requires
  `w->chi >= 0 && w->off[w->stop_ix] >= 0`, so no gcc arm is written at d < 0 (and hence none at an MLINE expression-floor site,
  whose stop is `{-1: \n}`, emit_dfa.c find_window; that site is also one byte: B-memchr, never B-walk). Probed: 16 lookbehind
  shapes, RAISE sites exist with d = 0 only (`(?<=[\s\S])[a-d]`, `(?s)(?<=.)[P-R]{2}[a-z]\b`, ...), none with the stop below 0.
- Severity: maintenance/doc (no answer today). Effort: one clause in §2.2 ("d >= 0: R-67's eligibility, window_ren.c
  loop_walk_holds; d < 0 keeps today's text") and §2.3 writing the test as `d > 0` (or naming the eligibility), so a later
  widening of the eligibility cannot inherit a silently-empty loop. Blast radius: §2.2, §2.3, the shape check's LIM rule (§6.2
  says "`<H>n` at d = 0 and `(<H>n > d ? ..)` else": "else" includes d < 0).

### SOUND-3 — §6.2's expected bound text `<H>c + w < <H>n` is not wf_bound's text at w = 0 (CONFIRMED text; cite CHECKS for the check itself)
- At w = 0 (280 of R-67's 365 `_WL(` rows: c0000 `[ab]|[cd]` etc.) BOUND is `rx_mf1_c < rx_mf1_n`, not `c + 0 < n` (grep of the mend
  artifact: `if (!(rx_mf1_c < rx_mf1_n)) break;` in both arms). §2.2 correctly says BOUND is "the text wf_bound already writes";
  §6.2's literal expected form does not hold there, and §0/§2.1's "exactly two spans differ" holds only where LIM moves (w > d):
  at w = 0 and w = d (283 of 365 rows) ONE span differs (the inserted test), consistent with the coordinator's census (356 `s + n`).
- Severity: doc (the witness list's rows all have w > 0, so no red today). Effort: write §6.2's form as "BOUND (wf_bound's text;
  `c < n` at w = 0)". Blast radius: §6.2; S6075's SAB_REACH text if reused at a w = 0 witness.

## PROBED-AND-HELD
- Matrix (stated before the runs): 606 mend pcrec compiles; per `_WL(` row 4 builds: gcc-16 -O2 (gcc arm), gcc-16 -O2
  -D__clang__ (`#else` arm, the reference), clang -O1 ASan+UBSan -U__clang__ (gcc arm), clang -O1 ASan+UBSan (`#else`). Arm
  selection checked by `-E`. Driver `sound/h/rxd.c`: rx_search at EVERY start offset 0..N, exact-size malloc'd subject (malloc(0)
  for the empty one). Oracle: libpcre2-8 (`sound/h/orc.c`), same start offsets. Totals: ~690 pcrec compiles, ~2,900 C compiles.
- Pass 1 (random subjects, length 0-9): 365 `_WL(` rows, 381,301 subjects, 2,419,204 rx_search calls per build: 0 arm
  differences, 0 ASan/UBSan reports; 16 oracle differences, all PCRE2 COMPILE failures of `\p{Block=..}` in the Mac's libpcre2
  (error 147), none an answer.
- Pass 2 (same 365 artifacts; alphabet from every pattern byte/UTF-8 char; matching strings built by PCRE2 PARTIAL_HARD
  extension, then each match with 0-2 fill bytes before, truncated by 1 and 2, one byte after, first byte cut; lengths to w + 4):
  551,927 subjects, 6,221,981 calls per build (G, E, A): 0 arm differences, 0 sanitizer reports, same 16 oracle compile fails.
  Edge coverage (pcre2 on the pass-2 subjects): 103,214 subjects with N <= w (N < w + 1), 24,957 with N = w + 1, 365 empty,
  541,972 start offsets = N, 401,979 (subject, start) answers whose match ENDS at N. Classes: d = 0 w = 0 280 (68 bit test),
  d = 0 w > 0 74 (23 bit test), d > 0 w > d 6 (d = 1 w = 2/3), w = d > 0 3, w up to 31.
- RAISE (none in the census): 22 hand rows (`(?<=[\s\S])[a-d]`, `(?s)(?<=.)[P-R]{2}[a-z]\b`, `(?s)(?<=.)[c-f]{3}[0-9]`, ...,
  each with and without --no-captures; START `S + (C < N ? C : N)` in all 22; d 0..3, w 0..3, bit test 2): 20,301 subjects,
  138,025 calls, 0 differences, 0 sanitizer reports, oracle equal. C > N at START (empty subject, C raised to 1) included.
- Expression floor: no gcc arm can exist (MLINE's `{-1: \n}` is one byte, B-memchr, and d < 0 fails loop_walk_holds). d < 0:
  unreachable (SOUND-2). Non-core positions at negative offsets: read only inside WT, whose text is the same in both arms.
- Hand-execution of §2.2 (d >= 0, w >= d; the stop is core, window_find.c header "the stop is a core position"; no census row
  with d > w): P < L <=> C + d < N (and L = S when N <= d: no iteration, as the walk's `C + d < N` fails); P[d] < S + N; C = P - S
  only grows; on a failed bound both arms break with F = 0; on P = L the `#else` walk ends at C + d >= N and its bound fails
  (C + w >= C + d >= N): F = 0. C differs on F = 0 exits (gcc: last stop or START; `#else`: >= N - d), harmless: every use site
  (365 of 365) reads `F ? C : (subject_length)`. HELD.
- "r69why's N.bnd byte for byte": mkvar.py `bnd` run on r69why's c/N (9 ids) vs mend's WL line for the same patterns: 9 of 9
  identical (g0023 with --no-captures, its NCAPS 1 form). HELD at d = 0 (N.bnd is d = 0 only by construction).
- "One writer, two readers": the prototype renders `bound` once (wf_bound) and prints it in both arms; HELD in the prototype.
- S6075's premise "R-67's first form ... answer-identical": r67 tree, all 82 census rows with w > d, gcc-16 gcc arm vs `#else`:
  92,939 subjects, 1,017,804 calls, 0 differences. HELD.
- §6.3 "cut alone not answer-identical": see SOUND-1 (ASan 7 of 7 w > d rows incl. c0083 bit test and c0042 w = 31; answers
  1 of 7). Harness control: bound +1 in the gcc arm differs on 4 of 4 w > 0 rows.
- Minimum witness length reached: N = 0 (empty subject) and N = 1 on every row; maximum ~40 bytes.

## End
CRITIC COMPLETE sound
