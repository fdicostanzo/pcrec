# CRITIC rows: mechtrim-code (r446)

## Findings
(started: reading; entries appended below as they are established)

(reading notes, to be confirmed by runs) SUSPECTED so far: S3613/S3615/S3643 harness target holds no `\p` / class-kit pattern; S264's target is the file its own SAB_DOC_FIGURE says reads 0 failures; S5342's witness (walk-faults, group k235) is not in its groups.

### ROWS-1: every trimmed `compound` row reads ANOMALY: the new "N group(s) run" line hides the PASS/FAIL line from the runner
CONFIRMED. `R/kit/row.sh rows S5342` (real runner): the plant applied, 11+ FAIL lines in groups declines and k184, log ends `test-compound: 2 group(s) run of COMPOUND_ONLY='declines k184'` / `test-compound: FAIL`; verdict `ANOMALY (no assigned arm produced a measurement: compound:no-count-scraped:compound.log)`, cell `compound:ERRfail`. The coordinator's S896 run reads the same (R/STATUS 16:15:14).
Cause: the runner reads `grep -m1 '^test-compound: ' compound.log` and accepts only `test-compound: PASS|FAIL`; run_compound_unit.sh now prints `test-compound: $ran group(s) run of COMPOUND_ONLY=..` BEFORE that line whenever a selector is set, so the first match is neither and the count is empty.
Severity: power-lost (promise 2; loud, since the anomaly ceiling is 0, but no such row can say DETECTED or UNDETECTED). Reachable TODAY.
Blast radius: the rows with SAB_GROUPS="compound:.." (count below); those with only the compound arm are all unmeasured; the others live on their other arm alone.
Where: tests/compound/run_compound_unit.sh, the last `[ -z "$ONLY" ] || echo "test-compound: $ran group(s)..."` line; tests/mech/run_sabotage_matrix.sh `compound)` arm.
Fix: print the count line under another prefix (`== COMPOUND_ONLY: ..`), or have the runner match `^test-compound: (PASS|FAIL)$`; add a runner self-test that a selected compound run is read. Effort: small. The row evidence must be re-taken after the fix.

### ROWS-2: S3613, S3615 and S3643: the trimmed harness arm catches nothing (0 failures); the runtime check the rows were written for is no longer exercised
CONFIRMED by three real-runner runs: S3613 `corpus:0fail/1131pass,core:2fail/67pass`, S3615 `corpus:0fail/1131pass,core:1fail/68pass`, S3643 `corpus:0fail/1131pass,core:1fail/68pass`. All three read DETECTED on the static scanner alone (`scope rule L2-static: .. pcrec_scope_open .. with no pcrec_scope_close in the same function`).
SAB_DESC and the headers still say "the success-path check_closed refuses every \p / kit-emitting / whole-set-emitting compile (corpus red)". The one selection given to all three, `never_reach.rxt never_item.rxt`, holds no `\p` and (0 failures) emits no class-kit matcher: a selection copied over a family.
If `pcrec_scope_check_closed` stopped working, all three rows would still say DETECTED. Promises 1 (header and catch disagree) and 2 (power lost). Reachable TODAY; silent: the runner prints the 0fail cell and nothing judges it. Severity: power-lost.
Where: the SAB_HARNESS_TARGET line of the three rows; src/core/compile.c:5136 is the check left unwatched.
Fix: give each row a corpus file that reaches its client (a `\p` file for S3615, files whose artifacts hold a kit and a whole-set matcher for S3613 and S3643) and read `corpus:Nfail`, N > 0, from a run. Effort small.

### ROWS-3: S264's target is the one corpus file its own header says no longer sees the plant
CONFIRMED: real runner, `reach:ok(2/2),corpus:0fail/66pass,prechecks:12fail/418pass`, DETECTED on the structural check alone (`[2.1b] .. no clamp .. is emitted`). SAB_DOC_FIGURE already states "tests/assertions/end_window.rxt reads 0 failures under the plant now .. the answer-level detector is the rest of the corpus (kreset.rxt, multiline.rxt, rev_end.rxt)", 31 failures there; the trim selected end_window.rxt.
The row's stated point is that it is "THE ONE ROW .. WITH A REAL ANSWER-LEVEL DETECTOR"; it no longer has one. Promise 2; TODAY; silent. Severity: power-lost.
Fix: SAB_HARNESS_TARGET="tests/assertions/multiline.rxt" and/or the rev_end/kreset files, confirmed by a run. Effort small.

#### Additions to ROWS-1, 2 and 3 (later runs)
- ROWS-1 count: 58 of the 117 rows carry `compound:` groups. 53 have only that arm, so all 53 read ANOMALY. The other five (S5212 S5213 S5472 S5473 S892) rest on their resource or harness arm. Seen on S5342, S3985, S3987 and S5472 (my runs) and S896 (coordinator). The line came in with ccd5a9182 (`git log -S`), before the trim commit b4e887c75, so no `DETECTED` for a selected compound arm can come from the runner as frozen.
- ROWS-1 is a scoring fault only: in the kept logs the arms do go red, on the right checks (see PROBED-AND-HELD).
- ROWS-2, targets that work, measured with run.sh on the runner's kept planted trees: S3615 on tests/utf8/fold.rxt + axis02_class_boundary.rxt = 5 failures (`arena registry: a scope left open at the end of a successful attempt`), S3643 on tests/uprops/size_ladder_prefilter_drop.rxt = 38, S3613 on tests/utf8/wide_share.rxt = 15 or tests/litscan/reqcube.rxt = 10. S3613 is 0 on all of tests/uprops, so the three rows need separate targets.
- ROWS-3, same method: S264 on tests/assertions/rev_end.rxt + multiline.rxt = 1 failure, a wrong answer (rev_end.rxt:386 `a\Kb$` on "xab\n": expected match 2 3, got nomatch). A thin catch; the kreset file the header names was not tried.

### ROWS-4: nothing before a mech run checks that a named group or corpus file exists, and a list that loses one file is not noticed by any run
CONFIRMED, three parts.
(a) Edited rows S896 with `compound:B1parts` and S5472 with `tests/assertions/never_item_renamed.rxt`, `VALIDATE_ONLY=1`: both `FIELDS OK (definition parses and every field validation passes..)`. scripts/m6read_check_sab_anchors.py, the tripwire in make test, never reads SAB_GROUPS or SAB_HARNESS_TARGET (grep: 0 hits).
(b) A renamed GROUP is loud, but only when the mech row runs: `FAIL: test-compound: COMPOUND_ONLY names no group 'B1'` on an edited script; the clean tree fails too, so by score_arm the arm is unmeasured. A row with another catching arm still says DETECTED, with `(not by ..)` appended (read, not run).
(c) A renamed FILE: a single missing target is unmeasured (S5472 edited: `corpus:ERRfail/0pass`). In a LIST it is silent: run.sh on S3613's pair with one name gone prints `run.sh: file not found` to the log, `cases passed: 105, cases failed: 0`, rc 0.
Promise 4. Reachable after a rename. Severity: maintenance ((c): power-lost). Blast radius: all 117 rows; (c) only the three rows with a list.
Where: run_sabotage_matrix.sh, the SAB_GROUPS field check and the `harness)` arm; tests/harness/run.sh:2448.
Fix: in the runner's field check require every SAB_HARNESS_TARGET word to exist and every group to be in its script's GROUPS_ALL; make the anchor tripwire do the same, so make test reports it the day of the rename. Effort small.

### ROWS-5: an arm that stops catching is never reported while another arm or group still does
CONFIRMED for arms: S3613, S3615, S3643 and S264 all say DETECTED with `corpus:0fail`.
CONFIRMED for a deleted check inside a standing group: with `k175_hook defs admit` removed from the script, group k175 passes on S3985's planted build. S3985 would then read UNDETECTED (loud, right). S3987 selects k175 AND shell, and its plant also reds shell's check (6), so the same deletion leaves it red with its own check gone. By the same reading, S3984, S3986, S5479, S1292, S1189, S1190, S894 and S5342 also name more than one group (not run for this).
Promise 2. The arm half is reachable TODAY. The verdict rule itself is older than this change; the change makes each arm's target a hand-made choice, which nothing then checks. Severity: power-lost. Effort medium.
Fix: let a row state which arms (or groups) must be red, and score a listed arm at 0 failures as UNEXPECTED; at least print `arm X caught nothing` in the summary.

### ROWS-6: headers that name a check the row does not run
CONFIRMED by run:
- S5342: header "Witness: compound_drive.c `walk-faults`" and SAB_REACH_POP on that line. That is group k235, not selected, and it PASSES under the plant (run on the row's planted build: test-compound: PASS). The real catch is declines (`(?m)^a|b$`: A2, recorded refused) and k184. The reach guard therefore watches the wrong check.
- S194: "TWO ARMS ON PURPOSE .. `harness` because 4,182 fewer cases are scored". The arm reads `corpus:0fail/14pass`; a count that shrinks is never judged. Older than this change, but the trim kept an arm that cannot fail.
By reading:
- S5194 names check_entries.py (group B0) as a witness; only k184 is selected. k184 needs libpcre2, as do G2 (S1076, S902) and K263. Without libpcre2 a selection of only those groups ends in `ran no group`, on the clean tree too, so unmeasured rather than falsely DETECTED.
- S5070 says "Section 1f", whose heading is now group `walk`; its FAIL is in group `possess` and `walk` added nothing (run). S5081, S5128, S5136, S5142 and S5180 use the same section name.
- S3985's described symptom ("a target calling a definition declines the split") is shell's check (6), red under the plant when selected (edited row), but the row selects k175 only. It is still caught by its own `walk-hook defs`.
- run_compound_unit.sh's comment calls the row field SAB_COMPOUND_ONLY; the field is SAB_GROUPS.
Severity: doc (S5342's reach guard: maintenance). Effort small. Fix: correct the witness lines and point S5342's SAB_REACH_POP at check_declines.py.

### ROWS-7 (for the runner critic): with MECH_FAILS_OUT set, start-up prints `run_sabotage_matrix.sh: line 1698: SAB_ID: unbound variable` (33 times in the S3615 log)
Observed in my runs with MECH_FAILS_OUT set (R/rows/mech.S3615.*/out.log). It comes from score_arm, called before any row is loaded, so probably from the clean-tree scoring self-test, whose cases may then not be judged. SUSPECTED; not followed up. The next block of score_arm uses `${SAB_ID:-}`; line 1698 does not.

## PROBED-AND-HELD
Method: selections, plants and headers of all 117 rows read once; 12 real-runner runs (limit 12): S3615 S5342 S264 S3643 S3613 S194 S3987 S1161 S4901 S5070 as frozen, S5472 and S3985 with an edited selection. Compound catches below are read from the kept FAIL lines, since the runner cannot score them (ROWS-1).
- S5342: declines names the two `(?m)^` controls, A2 recorded refused. S5472 (compound arm): K263 names `(?:c\G)?+` and the internal error the row describes. S3985, S3987: `walk-hook defs: verdict 'refused', want 'admit'`.
- S1161: DETECTED, `corpus:3fail/14945pass, asrt:0fail/64pass`; tests/assertions keeps the 3 failures its header quotes for the whole corpus.
- S4901: DETECTED, 1 fail / 9 pass, `rep 5500 --engine=dfa .. memory limit exceeded`. A memory bound is its only catch, as the header always said.
- S5070: DETECTED, 1 fail / 100 pass, on cfgfrom's own line. It reads `n=0 steps=0`, i.e. the compile gave no count.
- By reading the group boundaries: the SAB_REACH_POP witnesses of S4827 S4889 S4890 S4901 S5039 S5040 S5070 S5081 S5128 S5136 S5139 S5142 lie inside a group the row selects.
- An unknown group name fails the compound script (run) and the resource script (its line in the runner's self-test baseline).

NOT CHECKED: the other 105 rows were not run. S194's verdict here is ANOMALY because rxtsource is red on the clean tree too (`leg B: run.sh --dump failed`); I did not find out whether the kit's tree or the subject causes that.
Leftovers under R/rows: edtree, edtree2, ed, vsab, src, c, logs. All edits were made in those copies.

## End
CRITIC COMPLETE
