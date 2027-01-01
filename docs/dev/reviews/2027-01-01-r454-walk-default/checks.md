# findings: checks

## Findings

### checks-1. CONFIRMED, severity build, effort S to M: two standing suites are RED on the subject, because the block puts an `#if` inside a function that does work
- Where: memfn/src/pffind.c pf_walk_use (`PF_WALK_ROT_IF`), against tests/memfn/routing_shape.py ("no #if: no OTHER function body holds a conditional directive").
- Readers of that rule: tests/memfn/libc_census.py `one()` (`make test-memfn-stamps`) and tests/memfn/simd_floor_check.py `text_legs` leg (d) (`make test-memfn-simdfloor`). Both targets are in `make test`'s list (Makefile 485-496).
- Command: `bash tests/memfn/run_libc_census.sh --quick` in the SUBJECT tree. Observed rc=1, 38 passed, 2 failed (log R/checks/census_q.log):
  - `FAIL: default:b'\\p{L}+[.?!]': routing: ptrdiff_t holds a directive: #if defined(__GNUC__) && !defined(__clang__)`
  - the same for `(?:^|b)[a-c]+\d`.
  Expected: 0 failed. The full run holds this default stream too.
- Second reader: `routing_shape.check()` on the artifacts of those two patterns and `[a-z]+[A-Z]`: BASE clean in every arm; SUBJECT red at the default and at `-fmemfn-simd=x86-64-v3` (the ON text leg (d) reads); clean under `--memfn=walk-rotated` and `no-walk-rotated`. run_simd_floor.sh itself was NOT run; it covers every corpus pattern, so the same patterns are in it.
- Not only a stale test: D155 addendum 3 "What stands: NO `#if`/`#ifdef` in the code the kit emits into a function BODY". D252 (1) allows MACROS whose arms differ by compiler; its third part and D258 item 2 allow the `#if` in the form's own text. The commit cites D252 and D258, never D155, and leaves the checker as it was.
- Fix shapes: (a) a file-scope macro with two arms and one plain use in the body, as the window walk's `<UP>_MF<h>_WV` already does; this keeps D155 and routing_shape untouched, but the object identity with R-71's timed text must be shown again. (b) Main rules that D258 amends D155 add. 3 for this block, and routing_shape admits exactly this five-line block, with planted controls. I lean to (a).
- Side effect: 52 sabotage rows name the arm `memfnstamps` or `simdfloor`. With a red clean tree their DETECTED is no evidence. (Whether the matrix subtracts a clean baseline: not read.)

### checks-2. CONFIRMED, severity doc, effort S: the owner's note lacks two things the request lists
- memfn/src/pffind.c, the note over pf_walk_use. The request (R-69/R-70 "the loop's shape is protected once it passes") asks the comment to say that a new timing is owed before anyone changes the loop, and the LIMIT, that the check reads our text and not what a later compiler does with it.
- Neither is in the note, in run_landmark_walk.sh section 5 or in S6074 (grep for `owed`, `later compiler`, `our text`: 0 hits; then read).
- Present: do not edit it away, why, the evidence, the check and the row.
- No check holds the note itself; deleting the comment turns nothing red (by reading: no test greps it). Acceptable, but say so.

### checks-3. CONFIRMED, severity doc, effort S: row headers still describe R-71 (OFF by default) or an arm that has since moved
- S6032:6, S6034:6, S6073:3, S6076:5 say the lever is "OFF by default". It is ON; the default text also loses the loop under these plants (each has 4 red "default artifact" lines beside the 4 "forced" ones).
- S6073:5 "S68 plants the plain arm, which no hit-stream site takes": false now, the default's `#else` arm is that line. S68:57 says a hit-stream site writes `if (C) do lo++; while (C);` only: false too. S68 is red at all four walk witnesses.
- S6074's reason is "without the hint clang's call path moved past the walk". clang no longer compiles that arm by default. The live reason is gcc's (R-71 request, FACT 2: without the hint gcc 15.2 puts the loop behind `ret`). A reader could drop the hint as "only for clang".

### checks-4. CONFIRMED, severity maintenance, effort S: G2's WALKROT census claims more than it reads
- memfn/tests/g2/g2_gen.c, the `rot` / `blk` tests. For an unset site it asks only for the rotated line and the three directives somewhere in the text.
- By reading, it does not see: the `#else` arm empty, the arms swapped, a hint of 0. Its comment says "both behind the text's own `#if`, the rotated arm first"; the order and the plain line are not tested.
- run_landmark_walk.sh section 5 does see an empty `#else` and a hint of 0 (plants checks-d and checks-e, red) and compares the block line by line, so there is no hole in the suite. Add the plain line to `blk`, or narrow the comment.

### checks-5. CONFIRMED by reading, severity maintenance, effort S: `make test` in CI never compiles the default text's `#else` arm
- CI installs no clang (.github/workflows/ci.yml:24 "NOT built here"). G2 quick uses gcc for the answer run; only its ASan leg uses clang, where clang exists. The full G2 and CLANGGEN=1 are opt-in.
- The arm's TEXT is run by gcc through G2's denied sites and the `--memfn=no-walk-rotated` axis, so an answer error in the loop would be seen. What no suite sees is the preprocessor choosing it.
- A cheap check that needs no clang: `gcc -E -P -D__clang__` of the default equals that of the deny, and plain `gcc -E -P` of the default equals that of the force. I ran both on 3 patterns: equal.

## PROBED-AND-HELD

- SAB_REACH of S6030, S6031, S6032, S6033, S6034, S6073, S6074, S6076, run on the clean compiler and on each plant: prints on clean, silent on the plant, 8 of 8.
- Reds against headers: S6030 (pf lines), S6031 (vmhat lines), S6032, S6033, S6034, S6074, S6076 (walk lines) are red at landwalk in the lines their headers credit. S6030 also reds `memchr` and 4 walk lines.
- S6035, S6036, S6072 are 0 at landwalk, as their SAB_SUITES say. I built only the generators in each plant: S6035 fails `hit-stream-not-0-or-1` alone, S6036 fails `hit-stream-off-stmt` alone, S6072 fails the window range and frame cases while the windowless table stays green. On the clean tree the windowless cases pass; of the window cases I saw the frame refusal line only (my output was cut).
- S6073 puts one rx_next_pos into `residlmwalk` and moves no other fixture. S68 puts calls into residvmonly and other VM fixtures. I did not run run_codegen_tests.sh on either.
- Same evidence: S6032, S6034 and S6076 give the same 12 red lines, but each removes another link (stated, copied, translated). Keep all three.
- Arms: landwalk, g2gate and g2win run the named scripts (read in run_sabotage_matrix.sh).
- Own plants under section 5. RED: d (`#else` arm empty), e (hint 0), f (`!defined(__clang__)` dropped), g (`#if` inverted), h (the hit_stream test dropped, so the block goes to every site).
- GREEN, and inert: a (stream stated at MLINE), b (stream stated at the DFA hat only), 0 movers each on the 86 artifacts with a table walk out of 412 sampled; c (`end_back == 0` dropped), which no pcrec site can reach (the one stream site has end_back 0). G2 states the stream only where end_back is 0, so that clause has no witness.
- Not planted, seen by reading: arms swapped, `__GNUC__` dropped (section 5 compares whole lines in order).
- Compiler side: nothing protects the form from a later gcc. That is the LIMIT the request accepts; it is unsaid (checks-2). Today, 3 patterns: clang -O2 object of the default equals the deny's, gcc -O2 object of the default equals the force's.
- Owner's request: check yes, planted bug yes (S6074), notes in part (checks-2).
- Other readers: grep of tests, memfn/tests, scripts, examples, analyze, tools for `while`/`do`/position patterns, `#if` readers and function extractors. No other reader found that names the landmark loop, counts it twice or edits one arm: vmhat_checks SEEK_LINE reads attempt_position; section 3's sed edits `lmwalk_reach`, on witnesses whose landmark is the one byte `@`; d27.py's `#if` rule names CPU macros only; wrap_shape_check and u2time_lib read the window walk. enc_hot_loop.py compares byte and utf8 texts and was read in part, not run.
- Unchanged tests whose default artifact now runs the rotated loop under gcc: tests/shown/unicode_props.rxt (`\p{L}+[.?!]`), tests/shown/words.rxt (`(?:^|b)[a-c]+\d`), tests/shown/anchored_starts.rxt (`(?:^|,)[a-c]+\d`), tests/litscan/reqcube.rxt and needed_level.py (`(?i)sel(?:ab)*ect`), tests/landwalk/landwalk.rxt (`[0-9]*aa[bc]`), and the odd-id PF cell-3 sites of G2. one_pass_caret_cells.tsv and run_facts_checks.sh also hold `(?:^|b)[a-c]+\d`; their flags were not checked.
- Counts: 12 plants of 15. OVER THE CAP on compiles: the census run alone makes about 3 per sampled pattern (1,269 patterns), so roughly 3,800, plus about 800 of mine; it also used its default of up to 8 workers, over the limit of 4. No timings taken.

## End

CRITIC COMPLETE
