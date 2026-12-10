# tmpfix report: r178 fixes on lane/tmporphan (sonnet)

## Summary
Applied the r178 FIX-NOW and DOC rulings that fall on tmporphan (branch lane/tmpfix, cut from lane/tmporphan 67fd1123c). Scanner rewritten and mutation-gated, one python rooting helper replaces 18 one-liner copies and roots 17 newly found files, watchdog.test cases 15-16 rebuilt, 2 plan rows added. No edit under src/, cli/, lib/, memfn/; no abi, flag or D/K number; no sabotage id used (S4350-S4364 untouched). The review's findings reproduced on the branch (premise: the unchanged scanner killed 44 of 70 harness mutants; the fixed census newly reports 20 files, matching CHECK-1/2/3 counts).

## Fixes by finding id
- CHECK-1: fixed, tests/lib/scan_bare_tmp.py `BADDIR` (dir=None, environ.get/getenv("TMPDIR") with no default, gettempdir() are sites); 17 python files rooted (commit tmpfix 1).
- CHECK-2: fixed, scanner `tmp_value()` judges the VALUE of -p/--tmpdir (and templates), `${VAR:-/tmp..}` and TMPDIR-built roots are sites, bare --tmpdir is a site; tests/lookaround/run_product_emit.sh rooted.
- CHECK-3 / GF-2: fixed, scope is by shebang for extensionless files under tests/ and scripts/; scripts/fullsuite_resume, scripts/monitor_preflight, scripts/check_sab_reach_arms.py rooted.
- CHECK-4: fixed, section 8 of tests/lib/run_gen_timeout_tests.sh gained a plant per survivor (see Mutation gate); docstring claims only plant-tested positions.
- CHECK-5 (cheap part): fixed, scanner resolves the `$(dirname "$0"|"${BASH_SOURCE[0]}")/../tmpdir.sh` form and flags a missing target; python PCREC_TMPDIR/tempdir/import test runs on code lines only. The rest is in the docstring's blind-spot list.
- CHECK-6: doc, scanner docstring blind spots (command/nice/timeout/coproc/case arm, aliases beyond `import tempfile as` / `from tempfile import`), docs/testing.md; `from tempfile import` and `import tempfile as X` shapes added and plant-tested.
- CHECK-7: fixed, census prints "scanned N files, M sites" and errors on empty / under-floor (floors 1500 files, 250 sites passed by section 8; today 2233, 403) and on an allowlist row whose file is gone or has no hit.
- GF-9 (carries GF-1, GF-6): fixed, tests/lib/pcrec_tmproot.py (root from `sh scripts/tmpdir.sh --print`; sets tempfile.tempdir, TMPDIR, PCREC_TMPDIR); 18 one-liner copies replaced, tests/lib/CLAUDE.md updated. The scanner treats the import as the rooting.
- GF-1: fixed via GF-9 (os.environ["TMPDIR"] set, children follow). GF-6: fixed via GF-9 (one user-name source, tmpdir.sh `id -un`).
- GF-8: fixed and doc, tests/families/module_diff.sh now roots from its BASH_SOURCE-derived ROOT_DIR; the `$0`-keyed caveat is a line in tests/lib/CLAUDE.md.
- WD-1: doc, scripts/watchdog header INT caveat (inherited-ignored INT cannot be trapped).
- WD-2, WD-3: fixed, scripts/tests/watchdog.test case 15 asserts the inner's single sigkill-group exit=143 line; case 16 is a loop over TERM, HUP, INT and a TERM-ignoring child, asserting rc 143/129/130, exactly one sigkill-group log line with that exit, the stderr breach line, no survivor, a bounded wait (10 s poll, never an open `wait`) and elapsed <= 8 s. INT is started via python with SIGINT reset to default (equivalent of the setsid route; a `&` job inherits INT ignored).
- GF-3: plan row [TMP-ROOT-KIT] (Backlog). GF-4: plan row [WD-SETSID-TIE] (Backlog). `make test-plan-lint` clean.
- Also: scripts/tests/emit_sweep.py.test PYTHONPATH gains tests/lib (its plant copy lives outside scripts/, and the new import failed there until it did; found by running the test the original lane never ran).

## Mutation gate
Scanner, premise run (original orph harness, 70 mutants, unchanged scanner): 44 killed, 26 survived (matches the review).
Scanner, after: the original harness applies 44 of its 70 mutants to the rewritten source (26 anchors no longer exist) and 43 are killed; the one survivor is `root_le` (equivalent: a site and the rooting match cannot start at the same column, they begin on different tokens). My extended set (/var/tmp/pcrec-pcrec/scratch/tmpfix/mutate2.py, 108 mutants covering every regex alternative, branch and exit path, drilled by the section 8 plants): 105 killed, 3 survive, all equivalent:
- root_le (above).
- first_hit_only_sh: only the earliest site per file decides the verdict, and later sites on the line are later columns.
- missing_base: `"." + g` vs `g[1:]` both normpath to the same file.
First run left 14 survivors; each got a plant (any `. file` rooting, mktemp after then/do/else, after `||` and `|`, `( )`, same-line rooting after the site, exempt-then-bare on a line, the scripts/ walk, .test suffix, SpooledTemporaryFile, reasonless/stale allowlist rows, floors, shebang scope, symlinks, trailing-comment quote guard, BASH_SOURCE depth, -dp cluster) or a simplification (a dead `$(` branch in tmp_value removed).
Watchdog trap mutants (10, my reconstruction of wd's list: no traps, no break, TERM->0, HUP->1, INT->2, TERM-only trap, verdict ok, stderr breach line removed, no KILL, no HUP trap): old test killed 2 of 10 per wd; new test kills 10 of 10 (m8, the stderr line, needed a stderr assertion added after the first run).

## Validation
All run niced, bounded, from the worktree, logs under /var/tmp/pcrec-pcrec/scratch/tmpfix/:
- `make -s test-plan-lint`: PASS (477 rows, 0 violations; selftest 18/18 rules).
- `make strict`: rc 0 (strict.log).
- tests/lib/run_gen_timeout_tests.sh (the test-gentimeout recipe's script, built tree): 24 passed, 0 failed (gt2.log), including the new census line "scanned 2233 files, 403 sites" and the drill.
- scripts/tests/watchdog.test: 21/21 (wd3.log).
- scripts/tests/emit_sweep.py.test: 30 passed, 0 failed, rc 0 (es2.log; the first run failed 2 plant cases, fixed by the PYTHONPATH change above).
- python3 scripts/m6read_check_sab_anchors.py: clean.
- Not run: full make test (the landing queues it). Files that changed in place were checked by `ast.parse`; the 17 newly rooted python files and run_product_emit.sh are exercised only by their own suites inside make test.

## STATE AT HANDOFF
Rulings file docs/dev/lanes/tmpfix_rulings.md was empty at launch and at each re-read: last R-n applied: none.
Validation COMPLETE; nothing owed (the landing lane queues make test). Branch lane/tmpfix, scratch and drills under /var/tmp/pcrec-pcrec/scratch/tmpfix/ (mutate2.py, drill2.sh, wdm/).
OWED: none
