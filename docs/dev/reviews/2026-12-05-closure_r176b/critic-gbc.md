# gbc findings (genboundc closure check)

## Verdicts
- Q1 PARTIAL: all five r176 shapes caught (capture, batch feed, failure-message re-run, pipe, untouched-file run); but CMDPOS misses if/elif/while/until/{/backtick/exec/time/env-prefix, non-$ compile targets, indirection; docstring claims "if" (GBC-1,2,3).
- Q2 HELD: looping stub via gen_cell (GENRUNTIMEOUT=2): empty-expected hang -> "TIMED OUT after 2s: ..." rc 124; normal cell stdout "0,2", rc 3 passes through, stdin pipe works. Real path: run_comment_escape.sh 9/9 pass.
- Q3 HELD: every failure-message hunk read; run_code_tests.sh:557 now bounded (literal 10, GBC-6); no failure branch re-runs a binary bare.
- Q4 HELD: run_gstart_diff.sh (34k timed runs, 888 iterator cells passed) slowest 4.8 ms vs 10 s bound; run_comment_escape.sh slowest 3.4 ms. Margin >2000x. Plain axis only. Repro: TIMEOUT_BIN=<logging shim> bash tests/assertions/run_gstart_diff.sh.

## Findings

### GBC-1 CONFIRMED (maintenance/answer-class for the claim; effort small; blast: every suite) scan_bare_exec.py CMDPOS misses `if`, `while`, `until`, `elif`, `{`, backtick, and the docstring lies
tests/lib/scan_bare_exec.py:20-21 docstring lists "if" as a command-position lead, but CMDPOS (line ~44) has only `then|do|else|!` and punctuation. Repro: scratch root with `gen_cc ... -o "$d/t" ...` then `if "$d/t" a; then :; fi` (also `while "$d/t" a; do`, `until`, `elif`, `{ "$d/t" a; }`, backtick capture, `f() { "$d/t" a; }`, `time`/`exec`/`FOO=1 "$d/t"`/`nice`/`xargs`): scanner exit 0, nothing reported. `if ! "$d/t"` IS caught (via `!`). Real tree has no such site today (grep), so drill is green, but the next `if "$bin" x; then` bare matcher passes the census. Fix: add if|elif|while|until|\{|` and `time|exec|env-assign` prefixes to CMDPOS.

### GBC-2 CONFIRMED (doc; small) blind spots not listed in header/CLAUDE.md
Header says only "Heuristic scan (a floor, not a proof)". Not seen, and not listed: (a) compile -o target not starting with `$` (literal `out/bin`, `./m`: planted `cc -o "out/bin" gen.c; got=$(out/bin a)` MISSED; `$WORK/lit` variant caught), (b) relative `./t` after cd, (c) variable-indirected names (`BIN=$d/t; $BIN a`; `b="$d/t"; $b`), (d) eval/bash -c/xargs/exec, (e) *.py and make-built binaries (108 tests/*.py files mention subprocess; only *.sh scanned), (f) helper scripts under other extensions. Ask: one sentence each in the docstring and tests/lib/CLAUDE.md:73.

### GBC-3 CONFIRMED (doc; trivial) tests/lib/CLAUDE.md:73 says census runs in run_gen_timeout_tests.sh section 7; scanner docstring-adjacent allowlist header says "section 6". Actual: section 6 = gen_cell, section 7 = census (run_gen_timeout_tests.sh:453,472). Header of bare_exec_allowlist.tsv line 2 is wrong.

### GBC-4 SUSPECTED (maintenance; small) five r176 shapes result
Caught: per-cell `$(...)` capture, `< cells` batch feed (and `< <(...)`), failure-message `$(...)` re-run, `| "$bin"` and `cat x | "$bin"` pipes, a bare run in a file nobody touched (scripts/foo.sh and tests/x, root scan is whole tests/+scripts/, not diff-based). 5/5 caught as specified; misses are the GBC-1/2 shapes only.

### GBC-5 PROBED gen_cell semantic notes (nit)
gen_cell buffers the whole stdout then re-prints: stdout/stderr interleave order changes for callers doing `2>&1` (e.g. run_gstart_diff.sh:425, run_entry_shape_identity.sh:162); trailing blank lines are stripped for file-redirect callers (entry_shape_identity `> it.out`, line count n_it=wc -l). Harmless for those consumers (iterator lines are OK/SKIP-prefixed, non-empty). A cell that legitimately exits 124 is indistinguishable (negligible).

### GBC-6 CONFIRMED (nit/maintenance; trivial) hard-coded bounds beside gen_run_secs
New bare-bound sites use literals: run_code_tests.sh:557 `"$TIMEOUT_BIN" 10 "$K/nu"` (not gen_run_secs: under a sanitizer axis the budget is 60 s, so a slow-but-legit asan failure-message re-run is cut at 10 s), plus `"$TIMEOUT_BIN" 60` at ~12 sites (examples, subst, arm_pins, sanprobe, cli.sh `$T`). Not wrong, just two numbers for one rule (D45 "ONE implementation").

## PROBED-AND-HELD
- 32 plant shapes run through the scanner (5 required + variants); 13 allowlist rows read: probe/checker rows plausible (cli probe, findings PROBE, measures msc/ksgen, kit fx/chk/probe/entry, registry_check, int-main sanprobes x2), S230/S231 rows are string definitions not executions (honest), scripts/measure.sh is the bench rule. Real-tree scan with allowlist rc=0.
- gen_cell: 6 behaviours on a stub (hang, empty ok, normal, rc3, stdin pipe, no-trailing-newline).

## End
CRITIC COMPLETE
