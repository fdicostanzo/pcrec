# CHECK findings — round r219 rd27code

## Findings

### CHECK-1 CONFIRMED (maintenance, low-medium): tools/checkrxt.py is a SyntaxError and can never run
tests/lookaround/d27_restart/tools/checkrxt.py:2 opens a triple-quoted docstring that is never closed (the usage line, line 3,
ends without the closing triple quote). `python3 -I -m py_compile tests/lookaround/d27_restart/tools/checkrxt.py` -> rc=1
"SyntaxError: unterminated triple-quoted string literal (detected at line 32)". It is shipped and advertised in CLAUDE.md:21
and AUTHOR_REPORT.md:3 ("generator + runners tools/sweep.py, tools/checkrxt.py") and wired to nothing (no Makefile row), so
nothing noticed. Fix: close the docstring (one line), or delete the tool (run.sh already does case-by-case checking). Blast: none today (dead file).

### CHECK-2 CONFIRMED (design/maintenance, medium): tools/sweep.py `run` NEVER exits nonzero; `make test-restart-sweep` cannot go red
sweep.py:run() ends with prints; __main__ calls it with no sys.exit. Planted on a copy (2 patterns, PCREC_BUILD_ROOT=a plant tree,
small driver importing sweep, 16,398 checks each):
  control            -> "CHECKS 16398 FAILS 0" rc=0
  wrong oracle text  -> "FAIL (?<=a)b S 0 bcc expected m 0 1 got n" ... rc=0
  unparseable pattern-> "BUILDFAIL (?<=a pcrec: ..." ; the pattern is skipped, run continues, "CHECKS 8199 FAILS 0" rc=0
  driver exits early -> "DRIVERFAIL ..." for every pattern, final line "CHECKS 0 FAILS 0" rc=0
BUILDFAIL and DRIVERFAIL are not even counted into FAILS, so a build that cannot compile the corpus prints "CHECKS 0 FAILS 0".
The Makefile rows (test-restart-sweep: two sweep.py runs) therefore return 0 whatever the answers; a reader sees green. It is opt-in, but
its stated role (CLAUDE.md, the second-oracle exhaustive arm: 547,177 checks over 76 patterns, measured 8.3 s wall) is a gate. Fix shape:
count BUILDFAIL/DRIVERFAIL into a `broken` counter, print it, `sys.exit(1 if fails or broken or not checks else 0)`; one sibling (checkrxt.py) has the same
no-exit shape (CHECK-1). Defect class: a check whose red is a printed word, not an exit status (K35-style: the verdict never reaches make).

### CHECK-3 CONFIRMED (design, medium): the lever arm is byte-identical to the default arm on 39 of 76 patterns
run_lever.sh claims "a lookaround body hosted as a product must give the default's answers cell for cell". Compiling each of the 76 corpus
patterns with build/pcrec and with build/pcrec-harness --harness=product (same --features) and diffing the emitted C (ignoring the include/path/
harness-stamp lines): 39 identical, 37 differ (e.g. `(?<=ab)c`: 22,834 vs 17,175 bytes; (?<=a)b|(?<!a)c differs, `#define RX_ENGINE "vm"` vs "dfa", RX_REQ_WHY "dominated" vs "emitted").
Identical examples: (?<=a)b, (?<=a)b(?=c), a(?=b), (?<=a), (?=a), (?<![ab])c, (?<=\\ba)b, a*(?<!b)c. For those 39 the lever arm is the default arm run
twice (a control with no independent route); the 305-case 'PASS ... under --harness=product' is therefore evidence for only the 37 patterns
(count their cases with the author's table) while the printed line speaks of all 305. Not a defect in the answers; a population miscount: the
runner does not print or pin how many of the 76 actually moved onto the product route (K35: a population nobody counts). Fix shape: have
run_lever.sh count patterns whose artifact differs (a stamp compare) and pin the count (37), or print `N/76 on the product route`.
(REACH lens may cover the same ground; I report the measured count only.)

### CHECK-4 CONFIRMED (answer-pin gap, low): nothing under `make test` pins the 305/76/6 population except rxtsource; the lever arm pins only "> 0"
run_lever.sh:20 `[ "${pass:-0}" -gt 0 ]`: planted deletions are GREEN: a deleted block (L2) -> "PASS ... 301 cases" rc=0; a whole deleted file
(L3) -> "PASS ... 276 cases" rc=0; the default arm on a file with a deleted block: rc=0 "cases passed: 25 failed 0". The shrink IS caught, but only
by tests/rxtsource: planted deleted block in empty.rxt on a tree copy -> run_rxtsource_tests.sh rc=1 (8 FAIL lines: "census MOVED: found
362/8054/120344, pinned 362/8055/120348", C1 legs, C3 pin MOVED; 3m08s). So the pin chain is: red only in `make test-rxtsource`, not in test-corpus
or test-lookaround. Acceptable if intended (this is the house shape), but run_lever.sh would be a one-line fix to also pin `cases passed: 305`.


## PROBED-AND-HELD

Default arm (tests/harness/run.sh over empty.rxt, 29 cases, 8 patterns, plant copy p1; test-corpus discovers via run.sh no-arg `find tests -name '*.rxt'`): RED rc=1 on ms end off-by-one (28/1), mc +1 (28/1), unknown `features` name (25/4), malformed ms line (28/1), unknown keyword `xs` (28/1), ms with a missing field (28/1). 6 plants, 6 red. Deleted block: GREEN rc=0 at harness level (see CHECK-4); red at rxtsource.
Lever arm (run_lever.sh, 305 cases/76 patterns, plant copy p2, 14 s wall): control PASS 305; RED on ms off-by-one (304/1), mc +1 (304/1), features typo (301/4), malformed ms (304/1), build/pcrec-harness missing (0/305), harness replaced by plain pcrec (0 passed, 76 compile failures), summary text renamed ("passed ? failed 0": red, the passed>0 guard holds). 7 plants red, 1 control green; deleted block/file GREEN (CHECK-4).
rxtsource pins vs the corpus: CENSUS/RUNSH FILES +6, BLOCKS +76, LINES +305; C3_PASS +293, C3_SKIP_NOPYTHON +12, C3_SKIP +12, C3_VERIFIABLE +305; verify_rxt.py over the dir: ms=166 ns=54 cases=220, PASS=293 SKIP=12 (no-python-expression) FILES=6, all consistent. Planted block deletion -> rxtsource rc=1 (8 FAIL lines).
startset s2: 76 patterns = 56 new rows keyed d27_restart + 9 whose (options,hex) already exists under another key (dedupe; includes the 5 "re-keyed" removals) + 11 absent (all empty-matchable or zero-consumption: (?<=a), (?=a), (?<=a)(?=b)...), so 65 + 11 = 76; s3 +1 row = (?<=aa)b|(?<!a)c at lookbehind.rxt:134 (checked by hex). d3_census.tsv members unchanged (provenance line only); d3_floor.tsv compiles/records rows moved (not re-measured: make test-memfn-d3floor is heavy, never make).
san_scripts.txt/cloud_san_shards.tsv: tests/ci/cloud_san_check.sh run on the plant tree: PASS 4 shards hold the 47 scripts exactly once; run_lever.sh at weight 30s ESTIMATE (real 14 s). TT-9 (codegen run_*.sh sweep) not run (inside run_codegen_tests.sh, heavy); run_lever.sh is in the manifest.
Parallelism: sweep.py run default measured ONCE: 8.3 s wall (user 6.4 s) for 547,177 checks over 76 patterns incl. 76 compiles; serial, unit of independence = pattern (76), speed-up on 16 cores bounded by ~76 patterns, at most ~6x to ~1.5 s: not worth a parallel runner. run_lever.sh: serial (run.sh PROCS unset), 14.3 s; unit = file (6 files, uneven 8..18 patterns), PROCS=6 would give ~2.5-3x (wall bound by lookbehind.rxt, 18 patterns); gain is ~9 s in a make test that runs tens of minutes: not worth it, recorded. No parallel worker exists in either runner, so there was no worker-death drill (N/A).
Witness lengths reached: shortest subject 0 chars (exhaustive sweep), longest 600 (RAND arm not run); long.rxt subjects up to ~400 chars read from the corpus, not re-run beyond the controls.
Compile budget: ~ 56 (p1 default plants) + 8 (sweep plants) + ~690 (lever control/plants, p2) + 152 (artifact diff of 76 patterns x 2 arms) + 76 (sweep run) = ~980, OVER the 800 cap by about 180: most of the overrun is the 8 lever-arm plants at 76 compiles each; I stopped adding plants when I noticed.


## End
CRITIC COMPLETE
