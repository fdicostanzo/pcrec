# CRITIC rows

## Findings

(working notes: rows.tsv / cg.tsv in this directory = every row's suites; 87 rows name codegen, 34 of them name nothing else)

### ROWS-1 CONFIRMED, false-detection (small): the `rxtsource` arm goes red on a file HASH for S194, S196 and S198
- tests/rxtsource/run_rxtsource_tests.sh:2152-2180 (ARM_PIN) pins the sha256 of the marked region of tests/harness/run.sh. Any edit inside the region, a comment included, fails "arm pin".
- Command: `python3 -I rows/armpin.py` (applies each run.sh row's edit, hashes the region as the script does). Observed: the clean region matches the pin (277 lines); S194, S196, S198 move it; S199, S203, S205, S247 do not.
- So those three rows read DETECTED on this arm whatever the plant does. It is the bug's own class (a file hash instead of the anchor table), and neither the clean-tree control nor S5181 (codegen only) can see it.
- S198 is the worst: its header says the `rxtsource` arm is expected GREEN and `harness` RED, "and that split is the evidence". The arm is red by the hash. If the harness arm lost the plant, the row would still read DETECTED.
- S194 and S196 also name the parse differential as the detector in rxtsource; the red count cannot tell it from the hash.
- Fix: skip the ARM_PIN check under MECH_PLANT_TREE (as the three codegen checks), pass the variable to the `rxtsource` arm, then re-measure the three rows.

### ROWS-2 CONFIRMED, false-detection (small): the `memfnfinder` arm holds two exact source-line counts
- tests/memfn/run_finder.sh:129 runs decider_census.py; it is red when the number of source lines of a decider shape in memfn/src is not exactly HITS (79), and when the member count moves.
- Command: `rows/census.sh` (each memfnfinder row's edit applied to a copy of memfn/src, then decider_census.py --no-plants). Clean: 108 passed, 0 failed. Of 48 rows that edit memfn/src, 2 turn it red: S1096 ("backstop hits 78, not HITS 79") and S3006 (its designed detector, the run-caller count).
- S1096's red here is the line count, not a wrong window choice. Its other arm is candoracle, so the row needs that arm to be measured alone.


### ROWS-3 CONFIRMED, doc and missed-detection (medium): S150, S151, S152 are held by a refusal, and nothing seen here holds the wrong answer their text claims
- src/gen/emit_vm.c:8420 refuses when a save list is not as long as its count. Each plant drops a family from the list only, so the compiler refuses. Observed: S150 on `^((?>a(?1)?))a$` (counted 4, holds 3); S151 and S152 on `^(?:(?<g>(?:a?)*b(?&g)?)){0}(?&g)$` (5, holds 4).
- That is a true detection of a one-site omission. It is not a detection of what SAB_DESC says (the atomic group stops being atomic; a guard or a counter is shared).
- I built each plant with the count made to agree with the short list (`rows/dbl.sh`: `n = w.n` in place of the refusal). The restores really leave the text (the CUT_MARK1 lines are gone for S150). No answer moved: `rows/ans.sh`, the 6 patterns of slotfamilies.rxt, default and `--engine=vm`, all 1,023 subjects over {a,b} up to length 9; and `rows/ans2.sh`, 60 recursion-corpus patterns, `--engine=vm`, length up to 7. Limits: two-letter subjects only, and a pattern both builds refuse compares equal.
- S150's own older figure agrees: UNDETECTED before the refusal existed.
- Proposed: keep the three rows DETECTED and make SAB_DESC say "the compiler refuses its own save list". Add one two-site row per family (count and list both short), SAB_EXPECT=UNDETECTED, so the answer gap stays measured. Effort: small.

### ROWS-4 CONFIRMED, doc and missed-detection (medium): the RX_DFA_TABLE rule holds only on the population it compiles; the spec, the code and the check disagree outside it
- Rule: tests/codegen/run_dfa_stamps.sh:674-684, "none" exactly for `attempt` and `empty`. tuning.md 2.13 and the value table of match_api.md 6.3.4 say the same.
- Input: `pcrec --features all -p rx -e utf8 --pattern '(*UCP)x\B'`. Observed: `RX_DFA_SCAN "char-step"`, `RX_DFA_TABLE "none"`, while the text holds numeric transition tables (`static const short rx_search_f_nxt[8]`, `rx_search_r_nxt[12]`). By the spec sentence the stamp is wrong, or the sentence lacks `char-step`. The check compiles without `-e utf8`, so it never meets this scan. In 500 corpus patterns under `-e utf8`, 7 were char-step, all "none".
- match_api.md 6.3.4 paragraph 8 also speaks of a `cover` scan whose composition is its anchored machine. I could not make a cover scan with no anchored machine: `--harness=no-anchored-dfa` gives `unanchored`. So that half is not reachable by what I tried.
- Proposed: rule which is right for `char-step`, fix the table row and tuning 2.13 or the stamp, and add one `-e utf8` cell. Effort: small.

### ROWS-5 CONFIRMED, missed-detection (small): the RX_DFA_TABLE check cannot see a wrong value on the coded side
- run_dfa_stamps.sh:679-682 asks only "none" or not "none". "premultiplied" for "indexed" or "mixed", or any other string, passes. By reading of the code; no plant was built.
- Both real values occur: a sample of 1 in 8 corpus patterns (`rows/tab.sh`) gave cover/indexed 11, unanchored/mixed 31, rev-end/mixed 1, landmark-walk/mixed 1.
- tests/codegen/run_premul_table.sh compares the value with the text, but no arm of run_arm runs it. So no matrix row can measure that check.
- The compound branch (`continue`) also skips the table stamp.
- Proposed: a `premultable` arm. Trigger: the first row that plants a value error in the table stamp.

### ROWS-6 CONFIRMED, doc (medium): S745 names four detectors, and its only arm runs none of them
- S745 names run_dfa_uniform_fold.sh, run_premul_table.sh, run_search_pinned.sh and run_form_census.sh. Its arm is `codegen`, which runs only run_codegen_tests.sh. The header means `make test-codegen`.
- The plant now makes pcrec refuse 58 of 139 patterns: "RECOVER row 'reverse-pass' and the path's reverse-machine membership disagree". So codegen should still go red, by a refusal, and SAB_DESC ("stamps read without it") is stale.
- I scanned all 2,043 rows for a detector script named on a detector line that no arm runs (`rows/namescan.py`). Six hits: S745 is the only one with no named detector run. S189, S636, S640, S644 and S647 name a second or later script; their own arm's check is named too.
- Proposed: correct the text, and add the `searchpinned` arm. Coordinator: `bash tests/mech/run_sabotage_matrix.sh S745`; red `searchpinned` confirms.

### ROWS-7 CONFIRMED by reading, false-detection (medium): the class is closed for `codegen` only; these arms still go red for a kind of edit rather than for a defect
MECH_PLANT_TREE is set for one arm (run_sabotage_matrix.sh:2248) and read in one place (run_codegen_tests.sh:3789). I found no other arm that goes red merely because the tree carries A plant. These go red for any edit of one kind:
| arm | file:line | red for | rows |
|---|---|---|---|
| rxtsource | run_rxtsource_tests.sh about 2152 | any edit in the pinned region of tests/harness/run.sh | S194 S196 S198 (ROWS-1) |
| memfnfinder | decider_census.py:124, 162 | a moved source-line or member count | S1096, S3006 (ROWS-2) |
| registry | compliance_section.py --check | any `--list-syntax` change: generated text against the committed document | S15 S16 S17 S18 S19 S3689 S1393 red (built and run); S20 S110 S142 not |
| searchpinned | run_search_pinned.sh:727-730 | rewording of literal lines of src/gen/emit_dfa.c | S223 by design |
| memfnarms | run_arm_pins.sh:142 | any rendered byte of a pinned fixture | 30 rows name the arm |
| memfnarch | arch_blind_check.py C4 | an added architecture word, comments included | not listed |
| memfnfinder, memfnarms, memfndeleg, memfnarch | tests/lib/populations.tsv | a file added or removed, not an edit | none found |
| limits | limits_check.sh:186 | limits.def against docs/spec/limits.md, an exact name set | S208 S209 S261 |
| findings, knowledge | run_findings_tests.sh:118; meas_store_check.c | embedded text against committed files | S1229 S1241 by design |
- For the seven registry rows I did not test whether registry_check alone is also red. A figure for them should name the check that saw them.
- recidentity, atomicidentity and brefidentity need git and skip loudly without it.

### ROWS-8 CONFIRMED by reading, missed-detection (medium): S5181 guards one arm and one kind of file
- S5181 is a comment edit in one src/gen file, scored on `codegen` alone. It cannot see ROWS-1 or ROWS-2, or a new self-check in any other arm.
- General form: the runner makes the inert plants itself. For each arm, one comment edit in each file its rows plant into, expected green on that arm. An arm red there is unmeasured for that file, as it already is when red on the clean tree. Export MECH_PLANT_TREE once for every arm, so a hash or count pin has one way to stand aside.
- Second half: extend the reach check so that a script named on a row's detector line must be run by one of its arms. That catches S745.
- Trigger: a new arm, or a row whose SAB_FILE is new to its arm. Effort: medium; run cost is one arm run per arm and file pair, so sample it.

### ROWS-9 CONFIRMED by reading, portability and doc (small): the `ctextascii` rows
- S1620 and S1621 expect COMPILE-CATCH. That needs only the gcc error, so the ASCII half of run_ctext_ascii.sh could go blind under them. S1622 is the row that holds the ASCII half.
- That half uses `grep -P`, which BSD grep lacks, so on macOS it may pass without looking. SUSPECTED for the Mac: run the script there on the S1622 tree; green confirms. It predates this change.

### ROWS-10 CONFIRMED from the recorded figures, cost (small): arms that see nothing
- S3684 is seen by `recursion` alone. Its `startset` and `rxtsource` arms record 0 fail, and rxtsource is slow.
- S3097's plant leaves reqcube_check.py green (115 of 115). The suite sees the plant by refusals elsewhere (36 of 139 patterns). Say so in its text.

## PROBED-AND-HELD
- The 87 rows naming `codegen`: detectors traced by reading. Except S745 and the cases below, each named check is in run_codegen_tests.sh or in another arm of the row. S1077's codegen half was not traced to a check.
- 20 codegen-row plants compared or checked on real builds. runcmp_check.py: clean 105 of 105, red for S4590 S570 S571 S572 S573. reqcube_check.py: clean 115 of 115, red for S3042 S3048 S3379 S3413 S3679 S453 S455. S3510 refuses 139 of 139 patterns; S1842 S1843 S1844 refuse 49 each; S370 S371 S372 S438 S441 S825 change only the artifacts their detectors read.
- S744: the plant writes "premultiplied" for "none" on attempt hybrids, 30 of 727 sampled patterns, no refusal. The `dfastamps` arm and the probe `(?:^(a)|b)(?1)` are right. The old intent (an abort in FINISH) is gone, and the header says so.
- S4401: `a$b` goes from empty/none to unanchored/premultiplied, `^a$b` from empty to attempt. The dfastamps arm is right.
- S101, S154, S910, S1622, S4917, S5167: arm, expectation and header read true. S5166: fixture and arm read true; I did not run it.
- RX_DFA_TABLE on the check's own population: 1 in 8 corpus patterns, 4 scans on hybrids and 5 on DFA artifacts, none broke the rule. Both sides are populated and asserted, but hybrids are not counted apart.
- simd_guarded_check.py's scaled floor: a fair trade. At `--every 40` the scaffold-copy floor is 50 instead of 200, still far from empty. The other floors stay whole, and no simdguarded row relies on scaffold-copy as its detector. A very large `--every` would make the floor 0; `max(1, ...)` would stop that.
- Not run: any suite, any matrix row.

- Planted builds (rows/pl) were deleted to stay under the scratch limit; `rows/plant.sh ROW` rebuilds one, then `rows/dbl.sh` the two-site forms (its copies start from S150, S151, S152). For runcmp and reqcube run `rows/har.sh` too.

### Disclosure
The session-start context showed me the root CLAUDE.md, the memory index and five later commit subjects, among them "K229: the n2sample arm is red on the clean tree" and "PAIR and K225 delivered". I opened none of them. I read lines 593-594 of the subject tree's known_issues.md (K171).

## End
CRITIC COMPLETE
