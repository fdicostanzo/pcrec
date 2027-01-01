# findings: rules

## Findings

### rules-1  CONFIRMED  doc  effort S  docs/spec/tuning.md:1357 (2.66 p2); also memfn/src/pffind.c ~320 ("the hint keeps the call path before the walk")
Spec: "R-70's form without the hint lost its timing (clang's call path before the walk grew; r70why_report.md); the hint on the guard gives clang its call path back ...".
R/kit/requests_R70_R72.md, R-71 FACT: "R-70's form failed its rule: 32 of 4,752 gcc cells lose, on 21 rows" and "gcc 15.2 puts that loop behind the function's ret; a walk of k bytes costs k+3 taken jumps against 2k". R-70's rule was gcc-only ("no cell loses ... on gcc; the clang losses listed"), so a clang cause cannot be why it failed.
Expected: the cause is gcc placing the loop out of line (loses on walks of 1-2 bytes); the hint puts it back inline. Also: in the default text clang never reads the hinted line, so "gives clang its call path back" says nothing about the default.

### rules-2  CONFIRMED  doc  effort S  docs/spec/tuning.md 2.66 p2; memfn/src/pffind.c:324-327
The spec and the kit comment cite docs/dev/lanes/r70why_report.md and r71c_report.md. Neither exists in c3218463c, 608bfd26b or main (`git cat-file -e`); they are only on origin/lane/memfn-r70why / -r71c. The timing figures (4,607 / 27 / 326 / 274) have their results only on lane/r71time-linux (r71_evidence/linux is not in the subject; only the frozen rule is). The comment D258(5) asks for points at evidence a reader of main cannot open.

### rules-3  CONFIRMED  doc  effort XS  memfn/NOTES.md:97 (MF_SITE_ABI 32 entry)
"R-71, lane r71: a PAIR row OFF by default, forced `--memfn=walk-rotated` ..." with no R-72 sentence. The row is ON by default (D258); the built --list-axes and options.def say so.

### rules-4  CONFIRMED  maintenance/doc  effort XS  tests/mech/sabotages
S6032:6, S6034:6, S6073:3, S6076:5 headers still say the walk is "R-71: OFF by default" (re the forced artifact / the lever). S68_residual_in_hot_loop.sh:61 says "S6032/S6033 plant other defects (the rotation dropped, the deny unread)"; S6033 was re-aimed by R-72 to "default loses its #if arms".

### rules-5  CONFIRMED  doc  effort XS  memfn/src/pffind.c:327, memfn/src/options.def:251
"clang loses (274 against 326 gains)" / "(R-71's timing: gcc gains, clang loses)". By the same numbers more clang cells gain (326) than lose (274). D258 point 4: "clang: 326 cells gain, 274 lose, medians 0.98 to 1.02" (a wash, no reason to switch). tuning 2.66 p2 words it correctly.

### rules-6  CONFIRMED  maintenance (ruled note incomplete)  effort XS  memfn/src/pffind.c pf_walk_use comment
requests R-69/R-70 "the loop's shape is protected" (D258(5) "His standing request ... applies now"): the comment must say a new timing is owed before anyone changes it, and "LIMIT, to be said in the comment: the check reads our text, not what a later compiler does with it"; "The same two for R-70's loop". Neither sentence is in the comment, in run_landmark_walk.sh section 5, in S6074 or in options.def (git grep -iE 'new timing|timing is owed|later compiler|reads our text' over those: 0 hits). "DONE WHEN: both are in the landing commit".

### rules-7  CONFIRMED  doc (trivial)  memfn/include/memfn.h:296
MF_SITE_ABI 32 history: "the rotated loop, deny `walk-rotated`"; the row is a pair (line 1046 says so).

## PROBED-AND-HELD
- D252: git grep __GNUC__/__clang__ over src cli lib memfn/src memfn/include: only pffind.c (the emitted #if) and targets.c (emitted, pre-existing). No row, condition, option or limit names a compiler. Held.
- D258 points 1-4 against tuning 2.66, registry row, pffind comment: numbers 4,607 / 5,902 / 27 / 326 / 274 match; form = R-71 hinted; #else = old loop. Held (but rules-5).
- D207 / no abi step. For a step: preprocessor lines are a new kind of emitted text, coding.md 3.1 (pre-D207 wording, stale) says any byte, earlier bumps added #if-bearing SIMD scaffolding. Against: D207 / match_api 6 p18 name declarations, comment blocks, layout, entries, stamps; this block replaces one statement inside a function body, adds no declaration, comment or stamp (default vs deny vs base diff: only the block). The 122 bump (R-64 U3) was for stamp values and macro redefinitions, not a bare #if. Conclusion: not an abi event; no finding.
- Recursion pins: 70720cd74 exists, is an ancestor, and `git log 70720cd74..c3218463c -- src cli lib memfn/src memfn/include` is empty. Lane commit, to be re-pinned at landing as the comment says.
- Built compiler, \p{Lowercase}+\p{Uppercase} (8 compiles, include name normalised): default differs from the b7e963b89 build only by the block; deny == base; "walk-rotated,no-walk-rotated" and the reverse order in one string == deny; across two flags the later wins both ways. tuning 2.66 p1/p3 and registry held.
- --list-axes row: pair, any, scalar, both tokens; text true to the above. --help read.
- Spec elsewhere (tuning 2.54, match_api, cli, docs/guide, docs/design/memfn): no sentence found that states the walk's loop form or a rotated-off default. cli.md 1.16 p4 says what 2.66 cites.
- cited run_landmark_walk.sh is in `make test-codegen` (Makefile:791). loopstep_report.md exists (not opened: denied).
- Not checked (denied files / no compiler): "gcc (16, arm64)" jump counts, "347 of 556", r72 identity counts.

## End
CRITIC COMPLETE
