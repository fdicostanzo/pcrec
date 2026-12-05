# genboundfix report (lane genboundfix, sonnet; fixes r176 GB-1..GB-4)

Branch lane/genboundfix, cut from lane/genbound 11b4c9142. No R-n rulings were
issued (the rulings file was empty at every checkpoint).

## Premise test

The census check (below) run on the UNMODIFIED branch (a `git archive` of
11b4c9142 tests/ + scripts/, scanner and allowlist from this lane) exited 1
and listed 44 bare executions in 15 files. That is r176's list plus sites the
critic's heuristic missed. Output kept at
`$PCREC_TMPDIR/scratch/genboundfix/premise.txt`. By file (count of lines):
run_gstart_diff.sh 3 (379, 380, 425), run_atomic_diff.sh 2 (518, 519),
run_backref_diff.sh 3 (662, 690, 713), run_comment_escape.sh 5,
run_entry_shape_identity.sh 2, run_recursion_identity.sh 2 (2426, 2427),
run_size_term.sh 1 (690), run_code_tests.sh 1 (557, GB-3),
run_findings_tests.sh 1 (456), run_cls_fold_agreement.sh 1, run_encoding_checks.sh 1
(the `$eel` reader), run_rev_end.sh 1 (sanprobe), run_arm_pins.sh 8,
run_subst_tests.sh 4, subst/d27/cli/cli.sh 7, **run_island_tests.sh 2 (434, 435):
NEW, not in r176's list**.
Not found by the scan and bounded by hand from r176's list:
run_examples_tests.sh 106 and 137 (binaries built by `make`, so no compile
statement to key on).

## Census check

`tests/lib/scan_bare_exec.py ROOT ALLOWLIST` (new). Added to the EXISTING
`make test-gentimeout` section (`tests/lib/run_gen_timeout_tests.sh` §7),
because that section already owns the D45 coverage assertions ("a grep is the
only thing that notices a new site"); no new make target, no new section.

How it works: for each `.sh` under tests/ and scripts/ (tests/bench excluded:
its timeouts are its measurement; heredoc bodies skipped), find compile
statements (gcc/cc/$CC/gen_cc ... `-o TARGET`) whose binary is generated code
(gen_cc, a pcrec output source, a gen*.c/.o source, or any other script-built
driver that does not link libpcre2; statements that build the compiler itself
are excluded), then flag any later line (split at `&&`, `||`, `;`) that runs
TARGET at COMMAND POSITION. A bounded run has a wrapper in front, so the
binary is not at command position. A target built to `$d/t` matches runs as
`$d/on/t` and `${ARR[k]}/t` (last path component under any prefix).
It is a heuristic floor, not a proof. Known blind spots: binaries built by
`make`, and python `subprocess` runs (r176's python generators:
run_subst_tests.py:254, gen_global.py:112, gen_wclass_illformed.py:86,
gen_landing_illformed.py:85, clskit proptest.py:222 / bench_bytes.py:356) are
NOT scanned and remain open; they were r176 SUSPECTED and are generators, not
suites. vlb_one.sh (r176 U13 SUSPECTED) is not flagged by the scan (no match
under the heuristic) and was not hand-checked.

Allowlist `tests/lib/bare_exec_allowlist.tsv`: 13 rows, each with a reason; a
row without a reason fails the check (exit 2). Every row is a checker/probe/kit
tool or a non-execution (a SAB_REACH string definition), never a matcher
(cli `$xt_dir/probe`, findings `$PROBE`, measures msc/ksgen, kit finder/arms
tools, mech registry_check, two trivial `int main` sanitizer probes, S230/S231
strings, scripts/measure.sh whose timing is the measurement). The goal is empty;
these rows are the honest residue of tools that are not generated matchers.

## Sites

Per-cell captures (GB-2) routed through `gen_cell`: backref 489, 624; mline
210, 217; kreset 277, 284, 490, 564, 627; gstart 240, 247, 356, 461; encoding_checks
259; n1_budget 92, 93. (run_premul_table.sh 750-751 already keep the rc via
`2>&1; echo rc=$?` and were left.) Newly bounded (GB-1): gstart 379, 380
(`gen_cell`), 425 (`gen_cell` in the process substitution); atomic 518, 519
(`gen_run` with a RUN-FAIL bad); backref 662, 690, 713 (`gen_run`); island
434, 435 (`gen_cell`); findings 456 (`gen_run`; rc 124 prints as "exits 124");
size_term 690, comment_escape 114-115 and 147-149, recursion_identity
2426-2427 (`gen_cell`); entry_shape_identity 162 (`gen_cell`), 183 (`gen_run`);
code_tests 557 (GB-3: the failure message re-runs the binary under
`$TIMEOUT_BIN 10`); cls_fold_agreement dump, encoding_checks `$eel`, rev_end
sanprobe (`$TIMEOUT_BIN`); subst run_subst_tests 273-310 and d27/cli/cli.sh
(`$T`/`$TIMEOUT_BIN 60`); memfn/run_arm_pins.sh 457, 605, 747, 822 (`gen_run`),
fx x3 and lmprobe (`$TIMEOUT_BIN 60`); examples 106, 137 (`$TIMEOUT_BIN 60`).
Not a generated matcher but treated as the same class (r176's own U12/U14).
The d27 cli.sh edit is a bound only; the adopted cases are untouched.

## Helper

`gen_cell <argv...>` in `tests/lib/gen_timeout.sh`: runs the binary under
`$TIMEOUT_BIN $(gen_run_secs)`; on rc 124 prints `TIMED OUT after Ns: <argv>`
and returns 124 (never an empty answer); otherwise passes output and rc
through, re-terminating the captured lines with a newline (found the hard way:
without it a `while read` consumer drops each last line; run_gstart_diff §1b
iterator read 880 of 888 runs before the fix and 888 after). Wall bound only:
the per-call watchdog (~170 ms) is too dear for per-cell loops, same split as
gen_timeout.sh's own header. Batch/one-shot sites use `gen_run` (wall + CPU +
RSS).

## Drill

1. Census: a planted bare `got="$("$d/t" "$subj")"` after a `gen_cc ... -o "$d/t"`
   is CAUGHT; the same site written with `gen_cell` is clean (in the suite,
   `run_gen_timeout_tests.sh` §7, runs every `make test-gentimeout`).
   Premise run: 44 hits on the unmodified tree; 0 on this branch.
2. GB-2: a looping stub run as the old shape yields the EMPTY string (so an
   empty-expected cell passes); under `gen_cell` it prints
   `TIMED OUT after 1s: <stub>` with rc 124 (§6 of the same file). A
   normal cell still returns its answer.
3. `make test-gentimeout`: 21 passed, 0 failed.

## Sanitizer spot check

GENCFLAGS = the `make asan` compilee flags (`-O1 -g -fsanitize=address,leak
-DPCREC_ARENA_POISON`), plain-built `build/pcrec`. Note: run_atomic_diff.sh and
run_kreset_diff.sh hardcode `-O2` and ignore GENCFLAGS, so a first spot check on
them was NOT a sanitizer run; discarded. Valid spot checks (matchers really
sanitized, gen_run budget 60 s wall / 200 s CPU / 512m): run_backref_diff.sh
13/13 passed, 143 gen_run calls, 0 non-ok watchdog verdicts, slowest 0.07 s;
run_encoding_checks.sh 14/14 passed, 4 gen_run calls all ok. No gen_run
RSS/CPU/wall kill; no cap raised. A full `make asan` was not run (box cost).

Plain-axis validation of every touched script run directly: mline, gstart (after
the newline fix), kreset, atomic, backref, island, code, findings, subst,
examples, n1_budget, comment_escape, size_term, cls_fold_agreement, rev_end,
encoding_checks, entry_shape_identity: all rc 0. `make test-gentimeout`,
`make test-memfn-arms` (398/0), `make test-subst-d27` (23/0): green.
run_recursion_identity.sh hit my 1500 s timeout in the first pass (it is a long
suite, not a hang finding); a 3300 s rerun was started in the background
(`$PCREC_TMPDIR/scratch/genboundfix/out2_recursion.log`) and is OWED, covered
by the queued make test as well. `make test-codegen` is likewise covered by the
queued job (see below).

## STATE AT HANDOFF

- Last ruling applied: none issued (file empty).
- Branch lane/genboundfix, committed; head sha in the handback message.
- OWED: queue `450-genboundfix-test` (make test via perfrun, niced); verdict by
  `scripts/monread` / the queue's done dir. It includes test-gentimeout and
  test-codegen.
- OWED: run_recursion_identity.sh standalone rerun log above (also in make test).
- Open, deliberately not done: python-side sites and vlb_one.sh (see Census
  check); GB-5 message wording (nit) untouched.
