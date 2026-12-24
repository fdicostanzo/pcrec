# CRITIC scripts

## Read



# lens scripts

## Findings
(in progress)

SCRIPTS-1 CONFIRMED (by emulation + tree's own doc), portability, effort XS. tests/codegen/run_codegen_tests.sh:3422 `sed -E "s/\\b($k35_w)[[:space:]]*=//g"`. BSD sed has no \b (same file line 444; tests/codegen/CLAUDE.md:77): text passes unchanged, so scripts/safekill:361 `comm="${line#*(}"; ...` is counted as an unguarded comm and [K35] is RED on macOS on a clean tree. Emulated by deleting the sed line: "1 line(s) ... scripts/safekill:361 (0 of 1 guarded)", sites=332. Fix: a portable boundary `(^|[^A-Za-z0-9_])(words)[[:space:]]*=` with \1.
SCRIPTS-2 CONFIRMED, missed-detection, XS/S. run_codegen_tests.sh:3405 site regex misses a command after `{`, then, do, else, if, `!`, while, backquote, xargs, case-arm `)`, env/command/timeout/time/nice prefix, /usr/bin/, quoted env value, `bash -c`. Live unguarded today, check green: scripts/gestalt:386 `oldest() { sort -n |`, tests/code/card_inline.sh:113 and tests/landwalk/card_lwalk.sh:118 `median() { sort -g |` (their other sort -g sites were guarded by this diff). Observed: mut.py rows sites=0. The ok line's "every ... command word" and K35's FIXED claim are false.
SCRIPTS-3 CONFIRMED, missed-detection (latent), XS. export_in_func / in subshell / in here-document / `unset LC_ALL` after export all count as guarded (`^[[:space:]]*export`); `set -u; export LC_ALL=C` is not seen (noisy). No file in tree has an indented export today. Extensionless or .bash shell scripts under tests/ are not read (tests/lib/pcrec_lever).
SCRIPTS-4 minor false positive: "a | sort", "(sort order)", here-doc text, python `sort(x)`, `true # (sort later)` flag red.
SCRIPTS-5 CONFIRMED, missed-detection (latent), XS. scripts/check_sab_reach_arms.py:58 RUN_LINE `\b(?:bash|sh|...)\s` matches the ".sh " ending of any file name: `run_group.sh run_k.sh` or `grep bash run_j.sh` or `echo "rerun: bash tests/x/run_a.sh"` count as running. Fix `(?<![.\w-])` and drop echo lines. Direct execution (`"$D/x.sh"`, `./x.sh`, `exec`, `; . x`, `"$PY" x.py`, continuation line) is not seen (false red only; lint green on subject: 438 rows; a strict re-check found 0 targets resting on a mention today).
SCRIPTS-6 CONFIRMED (code), cost, S. run_sabotage_matrix.sh run_one_timed wraps run_one, whose score_arm->clean_verdict->clean_baseline runs or waits (sleep 0.5 lock loop) for clean arms; MECH_TIMES_OUT seconds therefore include clean runs (compound ~950 s, possessify ~1190 s, wordctxidentity ~1500 s estimated) and lock waits, charged to whichever row asked first. The next cloud-reweight weights rows by them. Fix: subtract clean_baseline wall/wait inside the row (it is already in KEY.log.done) or record it separately.
SCRIPTS-7 CONFIRMED, missed-detection, S. scripts/summary_lint.py:140 has_history() is "git rev-parse --show-toplevel == root"; ANY git failure reads as "no history". Input: a checkout with GIT_TEST_ASSUME_DIFFERENT_OWNER=1 (dubious ownership: sudo/container) or a broken .git dir; command `summary_lint.py --root d`. Observed: one SKIP line, "checks passed 211, failed 0", green; before this change the sha checks were RED. run_doc_lint.sh prints the SKIP but still PASSes. Also --drift silently has no drift. Fix: SKIP only when os.path.exists(root/.git) is false (the rule run_codegen_tests.sh uses); otherwise red. git worktree (.git file) and shallow clone read as history (held, by code).
SCRIPTS-8 held note: verify_rxt `oracle none` — 7 case kinds (m,n,g,perr,flags-i m,pattern-esc m, line after case) all counted skips; file scope is unreachable (head file refused); witness pair rerun: SKIP=2 oracle-none=2, control rc=124.

SCRIPTS-9 doc, XS. known_issues.md K35 "Closed": "all now prefixed LC_ALL=C, and the [K35] check reads every shell script there for all three commands" is contradicted by SCRIPTS-2 (3 unguarded sorts: gestalt:386, card_inline.sh:113, card_lwalk.sh:118; forms not seen) and SCRIPTS-3 (extensionless tests/lib/pcrec_lever not read).
SCRIPTS-10 cost, CONFIRMED by estimate, M. Table 90 shards, predicted work 2170-2551 s. Extra = one clean build + one clean run per distinct failing arm (arm s = median single-arm row - 22 s p5 row; crude for multi-arm-only arms). If every arm goes red: total +58 row-hours on 109 (+54% at most). Worst shard 68 (36 rows, 25 arms): 2170 s wall + 4246 row-s, i.e. ~4300 s (PROCS=2) to 6400 s serial, under the 10800 s limit: HELD. S221 shard 1: 2550 weight = 5101 row-s + searchpinned 263 + harness. The shard table is not arm-aware (no grouping of rows by arm, weights omit clean runs). --rows (10 shards, one row each when <=10 ids) pays most per row: clean build plus every failing arm, about double the row; no limit risk seen.
SCRIPTS-11 SUSPECTED, not from this diff's lines, XS. `m6read_check_sab_anchors.py --selftest` in the export: 75 cases, 1 failed ("a grandchild escapes the group, holding the pipes": missing 'PIPES STILL HELD'), run pinned to one core. Confirm: run that command unpinned in a clean checkout; a fail there makes [SABANCHOR] red.

## PROBED-AND-HELD
- K35 on subject: green, 346 scripts (floor 300), 331 sites (floor 270). Catches: bare, pipe, (, <(, "$(, continued lines, env prefix, LANG/LC_COLLATE=C, extensionless scripts/ with sh shebangs, export-below.
- list_files in run_wreply/run_product_emit: export walk 16995 files = commit tree 16998 minus the 3 files the coordinator stripped; no quoted names, symlinks or tracked build*. (In a checkout the set now also holds untracked non-ignored files; floor failure status is lost through `| tr`, stderr only.)
- check_matrix_arm_bounds: 126 commands, 0 unbounded (base 125), selftest 0 failed.
- check_sab_reach_arms: green, 3 controls red; 2.8 s, selftest 8.6 s.
- summary_lint selftest 52/0. m6read "no .git" case ok.
- K145 fixture: PASS=1 SKIP=2 oracle-none=2; control rc=124. Supervisor SKIP_KEYS parses oracle-none; no corpus .rxt has `oracle none`, so no pin moves.
- K131 (test-spec in `make test`), K171 (selftest at matrix start, one clean_baseline) claims match the tree.
- Portability: apart from SCRIPTS-1, no new GNU-only construct in the added lines (others are pre-existing lines that only gained LC_ALL=C).

## End
CRITIC COMPLETE
