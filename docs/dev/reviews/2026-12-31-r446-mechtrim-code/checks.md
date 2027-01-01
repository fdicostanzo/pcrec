# CRITIC checks: mechtrim-code (r446)

## Findings

### CHECKS-1: the runner's compound reader matches the new "N group(s) run" line, not the verdict, so a row with compound groups has no count
(first note, from reading; to be tried through the real runner after GO)
run_compound_unit.sh:163 prints `test-compound: N group(s) run of COMPOUND_ONLY='..'` BEFORE `test-compound: PASS|FAIL` (:164).
run_sabotage_matrix.sh:3790 reads `grep -m1 '^test-compound: '`: the FIRST such line. It is neither PASS nor FAIL, so f="" (:3794), "compound:ERRfail", UNMEASURED.

### CHECKS-2: a guarded block whose group is not in GROUPS_ALL never runs in an ordinary `make test`, and groups_sum.sh cannot see it (from reading; tried below)
Promise 4 (and 3 after an edit). `group()` tests membership in `${ONLY:-$GROUPS_ALL}` and returns 1 for a name that is not there, silently
(run_compound_unit.sh:65-69, run_resource_tests.sh:137-140). An `if group newname "..."; then` added without the GROUPS_ALL entry is skipped by the WHOLE run and by every
split run. groups_sum.sh compares whole with split, both from the same GROUPS_ALL, so both lack it. Its header (lines 6-7) claims "a group missing from GROUPS_ALL ... would be short".
Reachable after a named future edit (adding a group). Severity power-lost. Fix: `group()` fails the section for a name that is not in GROUPS_ALL (one line, tested before the selection); it then goes red in every ordinary run.

### CHECKS-3: groups_sum.sh passes when both sides are all FAIL (from reading; tried below)
groups_sum.sh:33 asks only n>0 and equal lists; no exit status and no FAIL count is read. A broken PCREC gives the same FAIL lines whole and split, hence `PASS: compound`.

### CHECKS-4: resource, a selection whose cases are all INCONCLUSIVE is a FAIL on the plant's side (from reading; tried below)
run_resource_tests.sh:3184 counts pass+fail and not inconc or skip. Groups k67, minfast, vlookbehind hold only load-guarded cases. Loaded box while the plant's arm runs: 0 pass, 0 fail, N inconclusive -> `bad "ran no check"` -> checks failed: 1.
The clean control runs later; with the load gone it passes -> `new` -> DETECTED, by load alone. BASE read the same event as 0 failures. No row selects these three groups at the SUBJECT (counted), so after a named future edit.
Fix: print no `checks failed:` count (unmeasured) when nothing but INCONCLUSIVE/SKIP happened under a selector.

### CHECKS-5: a selector inherited from the environment narrows `make test` and the section reads green
Promise 3's edge. Makefile:1793 and :1897 do not clear COMPOUND_ONLY / RESOURCE_ONLY. compound says "1 group(s) run"; resource's Summary says nothing about the selection (only `checks passed` drops), exit 0, and the `.ran` trailer is touched.
Fix: the two make recipes set the selector empty; resource prints the selection in its Summary.

### CHECKS-6: a missing file in a SAB_HARNESS_TARGET list is dropped without a count
run.sh:2447 prints "file not found" to stderr and continues. As one of several targets the others run, so the arm is measured (p>0) and green; `no case ran` guards only the wholly empty list. With another arm in the row the row still reads DETECTED and the harness evidence is gone.
Nothing static reads the field's existence (m6read_check_sab_anchors.py never names it). Fix: the runner's field check requires every word to exist in the tree, beside the SAB_GROUPS loop at :1959.

## Findings, final state after the runs (these entries supersede the first notes above, same ids)

### CHECKS-1: every row with compound groups has an unmeasured compound arm; 53 are ANOMALY, 5 can read DETECTED without it
CONFIRMED. Severity verdict-wrong. Breaks promises 1 and 2. Reachable TODAY. Effort: one line. Blast radius: the 58 rows whose SAB_GROUPS names compound (rowtab.txt).
- run_compound_unit.sh:163 prints `test-compound: 1 group(s) run of ..` before :164's PASS/FAIL; run_sabotage_matrix.sh:3790 takes `grep -m1 '^test-compound: '`, so f="" and the cell is `compound:ERRfail`.
- `row.sh checks S892` (compound harness): observed `compound:ERRfail,corpus:27fail/13812pass  DETECTED`, trailer `anomalies: 0`. compound.log ends `test-compound: FAIL` and holds the G2 FAILs. Expected a compound count.
- S896 (compound only): `ANOMALY (no assigned arm produced a measurement: compound:no-count-scraped)`; the coordinator's own first run in R/STATUS, and the same log lines read by me.
- Of the 58, 53 have compound as sole arm: ANOMALY, over the ceiling of 0, so a mech run goes red (loud). The other 5 (S892 S5472 S5473 S5212 S5213) lose the arm silently whenever another arm catches.
- Why unnoticed: the self-test (:1841) feeds only the unknown-group exit, through `tail -1`, never through the arm's own reader.
- Fix, TRIED in a private clone: `grep -E '^test-compound: (PASS|FAIL)$' .. | tail -1`. S896 -> `compound:42fail DETECTED`, S5472 -> `compound:32fail,corpus:532fail/494pass DETECTED`, both clean controls green, ceiling 0, rc 0 (checks/fix.*.log).
  Add a self-test that sends a selected run's real last lines through the reader. All 58 rows need a run after the fix: at this commit the runner cannot have scored any of them by compound.

### CHECKS-2: a new guarded block missing from GROUPS_ALL never runs, in `make test` too, and groups_sum.sh says PASS
CONFIRMED. Severity power-lost. Breaks promise 4 (3 after the edit). Only after a named future edit: adding a group. Effort small.
- run_resource_tests.sh:137-140, run_compound_unit.sh:65-69: `group` returns 1 without a word for a name not in GROUPS_ALL.
- Input: the resource script cut to 4 cheap groups (mktiny.py) plus `if group newchk ..; then bad "[NEWCHK] this check fails"; fi`. Whole run: `checks passed: 9, checks failed: 0`, no NEWCHK line.
  groups_sum.sh: `PASS: 9 result lines whole, the same 9 over its 4 groups`. Its header (:6-7) claims "a group missing from GROUPS_ALL .. would be short": false, both sides lack it.
- No standing suite sees it. Fix: `group` counts a failure for a name not in GROUPS_ALL, before the selection test; that goes red in every ordinary run.

### CHECKS-3: groups_sum.sh passes on a tree where the checks fail
CONFIRMED. Severity power-lost (hand-run tool). Reachable TODAY. groups_sum.sh:33 reads neither exit status nor FAIL count.
- `PCREC=/bin/false` on the uncut-guard tiny tree: `PASS: resource: 9 result lines whole, the same 9 over its 4 groups`.
- What else it cannot see, by reading: a changed number (all masked), result lines not starting PASS/FAIL/SKIP/INCONCLUSIVE/ok, which group holds a check (its header says so), and CHECKS-2.
- Fix: require the whole run to exit 0 and its list to hold no FAIL.

### CHECKS-4: under a selector, all-INCONCLUSIVE counts as one failure
Section behaviour CONFIRMED; the DETECTED verdict SUSPECTED (read from clean_verdict, not run through the real runner). Severity verdict-wrong. Breaks promise 1. Only after a future row selects k67, minfast or vlookbehind alone: 0 rows do today.
- run_resource_tests.sh:3184 tests pass+fail and ignores inconc and skip.
- Input: RESOURCE_ONLY=minfast, LOAD_GUARD_RATIO=0, a PCREC that spins: `passed 0, failed 1, inconclusive 2`. The same group on the clean binary with the guard not tripped: `passed 2, failed 0`.
- So load during the plant's arm that is gone by the control gives fc=1 against a clean 0, which clean_verdict calls `new`. What would confirm: a row on minfast with load present only during the plant's arm.
- Fix: with only inconclusive or skipped cases, print no `checks failed:` count, so the arm is unmeasured.

### CHECKS-5: a selector inherited from the environment narrows an ordinary run and resource does not say so
CONFIRMED at the section script; the make recipes read, not run. Severity power-lost, low. Outside the letter of promise 3 (no selector set). Reachable today by an exported variable.
- RESOURCE_ONLY=clskit with the recipe's command line (Makefile:1897): 2 checks, `checks failed: 0`, exit 0, no line naming the selection. compound prints one. BASE ignored both variables.
- The mech arms always pass the variable, so they do not inherit it. Fix: both recipes (Makefile:1793, :1897) set the selector empty; resource's Summary names it.

### CHECKS-6: a missing file in a SAB_HARNESS_TARGET list is dropped, and the arm stays measured
CONFIRMED at run.sh. Severity power-lost, low. Breaks promise 4 for corpus names. Only after a corpus file is renamed.
- run.sh with never_item.rxt and a nonexistent never_reach_RENAMED.rxt: stderr `file not found`, `cases passed: 1026, cases failed: 0`. The new `no case ran` test (:3573) covers only a wholly empty list.
- If the lost file held the catch and another arm or file still fails, the row stays DETECTED; if nothing else fails it is a loud UNDETECTED.
- Fix: beside :1959, refuse a target word that does not exist in the tree. The same place could check group names against GROUPS_ALL, so VALIDATE_ONLY finds a rename without running the row.

### CHECKS-7: MECH_FAILS_OUT prints `SAB_ID: unbound variable` once per logged self-test case
CONFIRMED (S892's out.log; run_sabotage_matrix.sh:1698-1699). Severity maintenance. No verdict moves: the self-test and the row go on. The next block (:1703) already guards SAB_ID. Fix: the same guard. Also run_compound_unit.sh:53 names a field `SAB_COMPOUND_ONLY` that does not exist (SAB_GROUPS).

## The two short answers

**Siblings and the general form.** Yes: this is a third spelling of an existing family. run_match_here.sh (ONLY=splits, used by a mech arm), run_growth.sh (ONLY), split_check.py (--only), run_finish.sh (POPS / ARTIFACTS, used by two arms) and MEMFN_REACH_ONLY each select part of a section with their own rules.
The general form is one sourced helper (say tests/lib/groups.sh) that owns the group list, the unknown-name, undeclared-name and nothing-ran failures and a fixed summary line, with SAB_GROUPS accepting any arm whose script sources it. It would put CHECKS-1, -2, -4 and -5 in one place, and unlock trimming other slow arms and sharding a section by group.

**Parallelism.** groups_sum.sh runs a script's groups one after another beside the whole run; each group is its own process with its own WORKDIR, so a small pool would cut its stated 15 minutes toward the longest group (not measured). `test-resource` is a serial script (302 s in cloud_test_shards.tsv) and could run its groups the same way.
Keep the groups with tight CPU budgets (minfast and vlookbehind at 1 s, k67, altnf) out of the pool or serial, since contention turns them inconclusive or red. Compound already passes JOBS to most of its checks.

## PROBED-AND-HELD
- Ordinary run, promise 3 with no selector: both scripts diffed against BASE with guards, headers, comments and blank lines removed. Only the selector block, the `fi` lines, `red` and the closing guards differ; no check moved or went. Guard names equal GROUPS_ALL: 14 of 14 and 18 of 18. Static; I did not run either whole script.
- Cross-group state in both scripts (checks/xuse.py: functions and variables defined in one group and used in another): none real. The hits are locals, awk variables or helpers defined outside the guards.
- An unknown group in a row: S5217 with `resource:nosuch` through the real runner -> clean tree red -> ANOMALY, not DETECTED.
- A check outside every group: groups_sum.sh fails (10 lines whole, 13 over 4 groups).
- A group renamed at its guard only, by reading: the old name runs no check, which fails under a selector and in groups_sum.sh. An ordinary `make test` does not notice.
- The clean control's key holds the arm's groups; plant and control get the same selector (by reading, and arm-compound-* / arm-resource-* keys seen in the runs).
- libpcre2 absent, by reading: `k184` alone runs no group and fails on both trees (not a detection); mixed with another group it is a SKIP line, as in BASE.
- compound_drive.c not building, by reading: no verdict line, so unmeasured, as in BASE.
- None of the 117 trimmed rows expects UNDETECTED, so no expected-miss row was narrowed. Every SAB_HARNESS_TARGET added by the change exists in the tree.
- The new `fail-line` stderr lines: scripts/verdict and cloud_mech_shard.sh do not match them (tabs are replaced, no line starts with FAIL).
- Runs used: 2 rows on the subject runner (S892, S5217 edited), 2 on the fixed clone (S896, S5472), 2 kit group runs, 9 other slot runs. Leftovers under checks/: fixclone, fixscratch, tiny.*, rows1.

## End
CRITIC COMPLETE
