# mactools — K267, K268, K269, K270 (four tooling bugs the kit met on the Mac)

## Summary

- K270 (filed): all suffix-less `sed -i` in `scripts/`, `tests/`, `memfn/tests/` converted (12 files). New `tests/lib/sedi.sh` (`sedi`, `inplace`; no temp file, no removal). Standing check: `tests/lib/run_gen_timeout_tests.sh` section 9 (census plus plant drill).
- K267: on a non-x86 host `run_g2_simd.py` keeps the text checks, lists every build arm as `SKIPPED ARM <name>` and returns before the x86 probe.
- K268: `compile_class_selftest.py` sets the core limit only where the host accepts it, else prints a `NOTE:` line.
- K269: the `S<n>` cite form now needs `<doc>.md`; the 6 tree sites only the bare form matched were all prose.
- Nothing under `src/`, `lib/`, `cli/`, `memfn/src/` changed.

## Decisions

- One helper, not `-i.bak`: a `.bak` left beside a queued job would be read as a job. Scripts that are copied or generated (`scripts/queuemon`, the fake scripts in `boxqueue.test` and `test_queuemon.sh`) do it inline.
- Linux-only by an existing guard: `scripts/tests/boxqueue.test` and `scripts/queuemon` (`scripts/boxqueue` exits 69 without flock and /proc). `.github/actions/shard-setup/action.yml` runs on a Linux runner and is outside the census. All but the action were converted anyway, so the check needs one marked exception only (`sed-i-ok`, a payload string in `scripts/hooks/test_pcre2_ref_guard.sh`).
- The same lines also held GNU-only sed dialect that would still be red on the Mac (`0,/re/`, `\n` in a replacement, BRE `\|`, `{..d}` without `;`): fixed.
- `ksrc_zero_mover.sh`: the converted two-file edit uses a `local` loop variable (the caller loops over `f`).
- Listed, not fixed: `date -d` and `stat -c` in `boxqueue.test` (Linux-only); `sed '0,/^n "A"/…'` in `tests/uprops/run_uprops_tests.sh`; `\s` in a sed script in `tests/bench/compare/compare.sh`. No `sed -r` or `readlink -f` found in the 12 files.
- The census does not see `-i` after the script argument, sed reached through a variable or xargs, or GNU-only dialect (stated in its comment).

## Checks run

Stand-in BSD `sed` first on PATH (refuses a suffix-less `-i`), Linux box, no whole `make test`.

Red before (HEAD ad4864a50 in a borrowed copy): pred_doc_lint.py.test rc 1; lanecheck.test 30/10; fullsuite_resume.test 30/3; queuemon.test 24/29; g2_parts_selftest.sh 7 failed. (`boxqueue.test` not run red.)

Green after: pred_doc_lint.py.test; lanecheck.test (rc 0, 40/40); fullsuite_resume.test 33/0; queuemon.test 53/0; hooks.test 40/0; boxqueue.test 199/0; g2_parts_selftest.sh 0 failed; run_gen_timeout_tests.sh 27/0; run_cli_tests.sh rc 0 (0 cases failed); ksrc_zero_mover.sh 670 cases, 0 differ.

Also: `make test-codegen` rc 0; `test-doc-lint` 20/0; `test-spec-history` 187/0 and 11/0; `cloud-check`, `test-cloud-population` rc 0; `compile_class_selftest.py` 0 failed; `m6read_check_sab_anchors.py` rc 0; `check_claudemd_size.sh --all` rc 0. `summary_lint --drift` reports 5 drifted summaries, none from this lane's files.

K267 simulated (`platform.machine` forced to `arm64`): 1570 checks passed, 0 failed, 10 arms SKIPPED by name. The x86 path is unchanged and was not re-run (the change is behind the machine test).

K268 simulated (`setrlimit` raising): the NOTE line prints and the sweep runs on. Without the limit, 4 SEGV cells fail on this Linux box (its piped dump handler makes them slow), so whether they pass on the Mac is unknown.

## State at handoff

OWED: none

Rulings applied: none (the rulings file has no entry).

What the kit has to run on the Mac (none of it could be run here):

1. K270: `make test-doc-lint`; `bash scripts/tests/pred_doc_lint.py.test`; `TMPDIR=<scratch> bash memfn/tests/g2_parts_selftest.sh`; `bash tests/lib/run_gen_timeout_tests.sh` (section 9 is the two `in-place-sed census` lines).
2. K267: `make CC=gcc-16`, then `TMPDIR=<scratch> python3 memfn/tests/run_g2_simd.py --root <tree>`. Want rc 0, `checks failed: 0`, a `SKIPPED ARM ... not x86-64` line per arm. Also the `run_g2.sh` simd units, whose per-unit floors were not exercised here.
3. K268: `python3 tests/memfn/compile_class_selftest.py` and `make CC=gcc-16 test-memfn-simdfloor`. Say whether a `NOTE: core-size limit NOT set` line appears and whether the `SEGVa` cells pass; a `timeout` cause there means the crash reporter needs another answer.
