# Lane predfold1202 — five late 2026-12-01 owner entries folded into the predicate documents (2026-12-01)

Branch `lane/predfold1202`, cut from `lane/pred-rev28` at 301b9bc3a. Opus. Design only: nothing under src/ cli/ lib/
memfn/ tests/ scripts/ was edited.

## STATE AT HANDOFF

- DONE: all five folds, the evidence model (the new chain head), the report.
- Rulings file `docs/dev/lanes/predfold1202_rulings.md`: empty at every re-read (launch, each commit, before the
  report). Last R-n applied: none.
- Premise test: `scripts/pred_doc_lint.py` "failed 0" on the launch tree. predfix141's model re-run on the launch tree
  was NOT byte-identical: one red, `FAIL CITES141: every RULING entry of the range cited (8 to add, 0 without words)`.
  The cause is the three RULING entries the record gained after predfix141's tip, which are 8 tagged pieces not yet
  cited. This lane's fold cures it, and the line is declared LAUNCH in `predfold1202_succ_decl.tsv`. At the delivered
  tip CITES141 passes again. CENSUS141 is now red instead, because tuple-brackets made `[A, B]` legal. It is declared,
  and CENSUS1202 carries the census (see EVIDENCE).
- Final verdicts: `predfold1202_model: 12 checks, 0 failed`; plants 12/12, each failing exactly its own check;
  pred_doc_lint "failed 0"; blocks checker "8 checks, 0 failed; plants 8/8 caught; OK"; `make -s test-plan-lint`
  and `make -s test-doc-lint` green.
- Next step: the manager reviews and merges.

OWED: none

## RULINGS FOLDED

Source: the record entries from "2026-12-01 MANAGER — default-equals settled by one-equals" through "2026-12-01 OWNER
RULING — default-imports: (a) nothing is bare except `pcrec`", each read whole.

- default-equals (the manager's `:=` call WITHDRAWN; his "because h is a label"):
  - The syntax summary's exception 6 loses its condition-default clause, along with "asked". The default is stated
    under Labels as the labelling `=`.
  - core/conditions/defaults gains the bullet "A default is spelled with the labelling `=` ... not an exception" and
    the slug `default-equals`. The `:=` call is recorded as rejected and never folded.
  - core/conditions/form/value-left: "stays a label form (a reading ...)" is now ruled.
- tuple-brackets (a):
  - core/values/tuples: the comma makes the tuple in either grouping bracket (`[9, 30]` = `(9, 30)`). Inside braces
    the comma separates array entries, so an array of tuples is a set of rows. Its (b) and (c) are rejected. Slug
    `tuple-brackets`.
  - core/modules/map: `[A, B]` is a pair of patterns. Where one pattern is expected it is the arity error "only an
    arity-1 set has text", and the message names `{A, B}`.
  - The syntax summary's "(a tuple `(9, 30)` aside, asked)" becomes the stated rule. The errors index gains the
    arity-error cell.
  - core/modules/positional records `(a, b) := lo` as a CANDIDATE, marked the manager's suggestion and NOT a
    ruling. The piece stays `open tuple-parts`.
- The OBSERVATION: needing the VM is the compile verdict on the written program in its mode, never a feature list.
  It is stated at:
  - core/principles/all-dfa, with `/(\w)\1/` = `aa|bb|…` in ASCII and the copy language `(\w+)\1` as the case that
    can never be a DFA;
  - the core/filters/family DFA column, now marked an estimate per form;
  - lib/builtin/options/restrictions;
  - building_blocks.md section 8 item 2 and section 10.3;
  - the three vm-engine dependents (match-time-read and atomic-with-conditions in the table; all three in
    blocks.tsv): "may need the VM: the build decides".
- vm-switch-in-set-one (a):
  - restrictions: the `vm` switch is in set 1, and turning it on is a compile error requiring the VM unit until that
    unit lands. The default "VM not allowed" is ruled, and both LEAN marks are removed. The same change in
    lib/builtin/import's level bullet.
  - building_blocks.md and blocks.tsv: reading (1) of vm-scope is now CONFIRMED.
  - Details: the restrictions readings are marked CONFIRMED/RULED, and (b)/(c) are rejected. The errors index gains
    the `options.on("vm")` cell. Slug `vm-switch-in-set-one`.
- default-imports (a):
  - core/modules/default-set/members goes from open to ruled: nothing is bare except `pcrec`. Its rejected lines are
    (b) and (c).
  - core/modules/default-set goes from reading to ruled: `pcrec` is the one predeclared name, and every example
    assumes `{*} := pcrec` first.
  - core/operators/statements says the same, with `pcrec.options.on(…)`.
  - An unknown standard name's error suggests `{*} := pcrec` or `pcrec.NAME`. This is in statements, members and the
    errors index.
  - blocks.tsv: module-import's status drops default-imports. building_blocks.md section 10.2 marks it RULED.
- `rulings:` items: the 8 items for the three RULING entries were added by predfix141's `add_rulings.py --apply`.
  default-equals (2 pieces) and the OBSERVATION (2 pieces) were added by hand, because their titles do not say RULING.

## MANAGER READINGS TESTED

- The braces-vs-tuples answer: SUPPORTED. The run used libpcre2 10.46, with the label read through a per-pass marker
  group:
  - `(h: {9, 10})` holds on `9:05`.
  - `((h, m): {(9, 30), (10, 15)})` does not hold.
  - tuple-brackets' example with `(9, 30)` and with `[9, 30]` gives the record's answers. WHOLE: `10:15` and `9:30`
    hold; `9:05` and `8:45` fail. SEARCHED `8:45 9:05 10:15` gives `10:15`@10. FIND-ALL `9:30 8:45 10:15` gives
    [`9:30`@0, `10:15`@10].
  - This is check BRACES1202. The answers are printed in core_details as readings.
- The `(\w)\1` = 63-way alternation claim (ASCII): SUPPORTED. The run used python3 -I `re`:
  - `\w` has 63 ASCII members;
  - 0 of the 9,025 2-character printable subjects differ;
  - SEARCHED `aa bb cd ee` gives (0,2) for both;
  - FIND-ALL gives (0,2),(3,5),(9,11) for both.
  - This is check ALT63.
- My reading of "program examples print the line once": the line is stated once, in core/modules/default-set, and
  every example assumes it. No example was respelled to print it. It is marked the lane's reading in the details. If
  the manager meant each program example to print the line, a follow-up respell is needed.

## ANSWERS CHANGED

None. No mode line in core.md, library.md or parked.md was added or changed. predfix141's ANSWERS141 passes
unchanged in the successor run. The new runs are details readings.

## WHAT MOVED

- Base: core.md (all-dfa, family, value-left, defaults, tuples, statements, map, default-set, members, positional,
  errors, syntax summary) and library.md (import, restrictions). Details: core_details.md and library_details.md
  (slugs, rulings, rejected, readings and history for each).
- Status changes: core/modules/default-set goes from reading to ruled. core/modules/default-set/members goes from open
  default-imports to ruled. The status dates of core/conditions/defaults and core/values/tuples are now 2026-12-01.
  parked.md is unchanged.
- docs/dev/pred/building_blocks.md: a FOLDED paragraph, two table rows, section 8's intro and item 2, and sections
  10.2 and 10.3. No block, edge or category moved.
- Evidence: docs/dev/lanes/predfold1202_evidence/ (its CLAUDE.md lists the files) and a lane index line in
  docs/dev/history/claude_md/docs__dev__lanes.md.

## DRAFT READINGS ADDED

- The positional take-apart candidate `(a, b) := lo`: the manager's suggestion, NOT a ruling, still to be asked.
- The reading of "print the line once" in default-set's history (see MANAGER READINGS TESTED).
- The braces-vs-tuples answer is in core/values/tuples' readings as the manager's, SUPPORTED by the run.
- Found, not fixed (outside this fold): building_blocks.md section 3.2 still spells `h[k]` (label-array), `a=`
  (symbol-params) and `=date` (reference-params), which are pre-respell names. They are in the table's prose, not
  programs. They belong to the next carry.

## OWNER QUESTIONS LEFT

Not ruled, and not touched beyond the markings above:

- restriction-limit-spelling;
- zero-bound-alone;
- restriction-per-definition and restriction-per-section;
- the tuple take-apart spelling (tuple-parts, with the new candidate);
- every "to confirm" reading.

## EVIDENCE AND COMMANDS

Run each from the worktree root:

- `timeout 900 python3 -I -B docs/dev/lanes/predfold1202_evidence/predfold1202_model.py` →
  `predfold1202_model: 12 checks, 0 failed`. Committed as `predfold1202_model.out`.
- `PREDFOLD1202_SABOTAGE=sN` for s1..s12 → each prints `12 checks, 1 failed (<its check>)`. Committed as
  `predfold1202_sabotage.out`.
- `python3 -I -B scripts/pred_doc_lint.py` → `failed 0`.
- `python3 -I -B docs/dev/lanes/predfold1202_evidence/blocks/blocks_check.py --root .` → `8 checks, 0 failed;
  plants 8/8 caught; OK`.
- `python3 -I -B docs/dev/lanes/predfold1202_evidence/census/census141.py` → `unexplained 0; stale 0`.
- `make -s test-plan-lint`, `make -s test-doc-lint` → green.
- Reproduction: on an archive of the launch tree 301b9bc3a, run `fold1202_apply.py`, then
  `predfix141_evidence/add_rulings.py --apply`, then `blocks_fold1202.py`. The output is byte-identical to the
  delivered core.md, core_details.md, library.md, library_details.md, building_blocks.md and blocks.tsv (cmp).
- The successor (inside SUCC1202): predfix141_model.py has one red, `FAIL CENSUS141: census141.py exit 1`. Two
  `[A, B]` lines are unexplained and its reasons row is stale, because tuple-brackets made `[A, B]` a pair of patterns.
  Its 6 differing lines are declared. Every other line is byte-identical, CITES141's PASS included.
