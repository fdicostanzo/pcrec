# findings, lens checks, round u4d4-switch

## Findings

### CHECKS-1 the FIND half of `owned_inline` has no witness: the wrong entry bit goes unseen
SUSPECTED for the suite (the coordinator's run of plant X3 under `partlayout` settles it), CONFIRMED for the rest. Severity: maintenance (a wrong
`/held` on a caller's layout request, and the request not honoured). Effort: one row. Blast radius: tests/partlayout/witnesses.tsv.
- Site: src/gen/emit_vm.c:15703-15705, `sh.find ? PCREC_ENTRY_FIND : PCREC_ENTRY_SEARCH_RUN`. `sh.find` holds in utf8 (the start guard), not in byte.
- The only split under the plain rung in witnesses.tsv is `plain-ab` (byte); `ab-utf8` has the default rung. fixtures.tsv's one `--vm-entry-shape=1` row was moved to
  `-fno-vm-free-search`. `sec_disjoint` crosses the rungs with `ab-utf8` but only asks that a CHANGED head be a static subject; a held request changes none.
- Command: `python3 -I subject/tests/partlayout/evaluator.py plants/X3_owned_inline_wrong_entry/build/pcrec subject/docs/spec/tuning.md WD rx_prefilter=prefilter rx_prefilter=R2 '(a)b' -e utf8 --vm-entry-shape=1 --part-layout=prefilter:inline`
  Observed on X3: MISMATCH, stamp `prefilter=inline/held`, expected `prefilter=inline`; the same without `-e utf8` is OK on X3. The subject is OK on all four. S5956 is a MISMATCH on all four.
- Fix: add `plain-ab-utf8  -e utf8 --vm-entry-shape=1  (a)b  rx_prefilter=prefilter  rx_prefilter=R2` to witnesses.tsv, and a row for X3.

### CHECKS-2 `vm_retry_attempts` is never true in any check of a reduced request
SUSPECTED (plant: checks/want_retry_attempts_false.diff; `compound` should go red and is predicted green). Severity: maintenance (an artifact that does not compile, internal requests only). Effort: small.
Blast radius: tests/compound/check_entries.py or tests/captures/split_entries.c.
- Site: src/gen/emit_vm.c `vm_retry_attempts`, read by `vm_makes_attempts` and `vm_reports_captures`. It matters only on a split that keeps the iterator, keeps no match-here entry, and reports empty matches.
- By default such a pattern is never a split (its prefilter is declined, `declined-nullable-default`): of the 596 corpus rows that the stamps and the model say are fixed and open to the split, all 596 stamp `RX_ITER_RETRY "none"`.
  It needs `-fprefilter`. compound_drive passes no such option, split_entries.c exports the search alone, and split_cases.tsv's `-fprefilter` row `([a-z]*)` keeps every entry, so `vm_body_called` hides the predicate.
- The subject itself is right here: checks/mydrive.c (forced prefilter, exports search and next) on 8 nullable patterns gives `RX_VM_SEARCH "dfa"`, `RX_ITER_RETRY "retry-budgeted"`, the two helpers written and called
  only by the retry; gcc -Wall -Wextra -Werror is clean, and the iteration equals the denied form's on 10 texts each.
- Fix: one more arm of check_entries.py with the prefilter forced and `([a-z]*)` and `(?m)([^c]{0,2})$` as witnesses, and a sabotage row.

### CHECKS-3 `movers` does not count or name the patterns it never asks, and the floor leaves room for a whole class
SUSPECTED for the plant (checks/want_three_groups_no_prefilter.diff; `vmfree` should go red and is predicted green), CONFIRMED for the counts. Severity: speed (patterns that silently keep the VM's search; answers stay right). Effort: small.
Blast radius: tests/captures/split_check.py.
- `move_of` (split_check.py:180) asks the model only where the DENIED artifact stamps a hybrid prefilter of the exact language, a capture as the reason, and where the twin is a DFA artifact. All three come from the compiler under test.
  A defect ahead of the switch changes default and denied alike: nothing moves, nothing is asked, no line is printed. Only the floors stand behind it.
- Counts today: 576 move, floor 540, so 36 may vanish. Exactly 25 split corpus patterns have three groups (3 in utf8, none in split_model.tsv, none with the reverse pass's floor), so a compiler that declines the prefilter
  of every three-group pattern leaves 551 movers (floor 540), 541 splits (floor 540), 75 utf8 (floor 70): predicted PASS. The same for four or more groups would be caught, but only because split_model.tsv happens to name such rows.
- Also from the corpus: 63 patterns on the VM that the model calls fixed are not asked; none is wrong today (nullable patterns whose prefilter is declined, patterns with another reason for the VM, one with variables).
- The 5% allowance (MOST_UNREAD, line 41) is 47 patterns of 948, and today none is unread. A pattern added later that neither the model nor the table reads would pass with either selection, named only inside a PASS line.
- Fix: print and pin the not-asked rows that the model calls fixed, by the stamp that excluded them (nullable, other reason, collapsed, no prefilter); set MOST_UNREAD to 0.

### CHECKS-4 the re-aimed reach probes print when no pattern is a split at all
CONFIRMED. Severity: maintenance (a dead witness would read as an UNDETECTED plant, or stay hidden behind other detectors, where the matrix has the verdict UNREACHED for it). Effort: a one-word edit per row. Blast radius: tests/mech/sabotages.
- Command: `python3 -I checks/reach.py ROWS` runs each row's own SAB_REACH against the subject and against plants/S5952, the compiler whose default is off (no split by default).
- Observed: 16 rows whose witness must be a split still report reach there: S5605, S5608 to S5615, S5617 to S5621, S5952, S5953. They grep `^#define RX_VM_SEARCH`, which every VM artifact has.
  Expected: UNREACHED, as S5607, S5791, S5793 and S5954 to S5956 correctly give. (S5602's witness is rightly not a split; S5600 and S5604 need only a VM artifact.)
- The weakness is older than this unit (the old probes grepped the same line under the lever), but the unit rewrote every one of these lines, and the default is now what decides whether the witness is a split.
- Three plants sit in the end walk's tie (S5611, S5612, S5619); their probes do not show the tie either. `RX_DFA_SCAN "rev-end"` is the least they could ask.
- Fix: grep `RX_VM_SEARCH \"dfa\"` in the 16; I ran that form on the subject and all 16 still print.

### CHECKS-5 S5955's probe names a pattern on which its detector cannot fire, and two sibling predicates have no row
CONFIRMED (the witness), SUSPECTED (that X1 and X2 are caught: the coordinator's compound runs settle it). Severity: maintenance. Effort: small. Blast radius: two or three sabotage rows.
- S5955's SAB_REACH uses `(a)b`. Its helper is `static inline` there (`RX_VM_ENTRY_SHAPE "inline"`), and gcc does not report an unused `static inline` function. The plant is caught only on the plain rung.
- Command: the plant's own compound_drive, `entries`, on 7 split patterns, each export-search artifact compiled with gcc -O0 -Wall -Wextra. Observed: `rx_report_captures defined but not used` on 2 of 7, both plain
  (`((?<!b)\s\s+?\n?$)` and `(foo)[a-z]*(bar)`), silent on `(a)b`. X1 and X2 behave the same on the same 2. So check_entries.py's new witness `(a)b` tests none of the three; the tie witness does.
- `vm_makes_attempts` (X1) and `vm_body_called` (X2) have no sabotage row. The lane's S5955 covers `vm_reports_captures` alone.
- Fix: probe with `((?<!b)\s\s+?\n?$)` and require `RX_VM_ENTRY_SHAPE "plain"`; add X1 and X2 as rows.

## PROBED-AND-HELD

- split_model.tsv: all 31 verdicts derived again by hand, S and E in bytes. All agree, the three `\10`/`\12` rows too (fewer groups stand before the escape than its number, so it is an octal byte).
- The model over the 2,767 corpus patterns with a group: 665 it calls fixed, 711 it calls not fixed, 37 in its own hand table, 31 in split_model.tsv, the rest unread or unparsed. I compiled 2,056 of them denied (all but the 711).
- One latent point, no finding: the model's own hand table is looked up by pattern without the options, though its verdicts are utf8 ones. No corpus row gets a wrong verdict from it today (movers passes with 0 unread).
- A default that changes together with the denied compile BECAUSE the deny is ignored: caught (S5600, 48 FAIL lines, `denied:` and `movers`). Default off: caught (S5952, 52 lines). Six groups or more: caught by `movers` alone (S5953, 6 lines, 10 patterns).
- S5954 is caught in all three arms of check_entries.py, by one pattern only (the named tie witness); no sampled corpus pattern reaches it at EVERY=8. The witness is load-bearing.
- `split_open`: a row for each condition but `chosen == ENGM_VM`, which `pcrec_fit_split` asks again, so dropping it changes nothing I could name. `dfa_member_machines`: S5260 (the whole line) and S5954 (the new conjunct).
- The arms named in SAB_SUITES run the detecting script: vmfree runs run_split.sh, compound run_compound_unit.sh, partlayout run_partlayout_tests.sh, spanstore run_span_store.sh.
- Re-aimed with `-fno-vm-free-search`: S1919's detector has an `engine vm` block and the DFA twin, S264's prechecks rows run under `-fno-rev-end` and both engines, S5459's and S5468's checks gained the denied arm. No orphan found.
- fixed_drv.c asks `_search`, `_search_in`, `_match`, `_match_caps`, `_match_caps_in`, `_next` and `_next_n`, with and without an array; the longest subject it can get from `near` is 100 bytes.
- Not run: the plants of CHECKS-2 and CHECKS-3, any suite, the matrix. At the time of writing the coordinator's X1, X2, X3, S5955 and S5956 suite verdicts were not in.
- Compiles: about 3,000 pcrec, about 700 gcc and clang. Longest witness text of mine: 10 bytes (iterator probe).

## End
CRITIC COMPLETE
