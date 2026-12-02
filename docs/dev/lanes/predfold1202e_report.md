# predfold1202e — domain-context (b) folded; the record entries after predfix149 cited

## STATE AT HANDOFF

STATE: done. Branch lane/predfold1202e, cut from lane/pred-rev28 at dc2a49d03. Rulings file: R-1 applied (the
range ends at "2026-12-02 OWNER RULING — domain-context: (b), the domain over any surrounding text"; the later
"no-go-back: yes" entry is out of scope and is not in this worktree's record). Premise verified at the cut:
pred_doc_lint "failed 0"; predfix149_model "11 checks, 2 failed (SUCC149, CITES149)", with the FAIL lines exactly as
the brief gives them. Owed runs: none.

## RULINGS FOLDED

- domain-context (b), his words verbatim: "domain-context: b. yes its right, but its tricky." (record "2026-12-02
  OWNER RULING — domain-context: (b), the domain over any surrounding text"). core/conditions/form/optional-general,
  domain bullet: one clause, "Ruled (domain-context): a match with any surrounding text, never the stretch alone, so
  a lookaround reaching outside the stretch may see text there; one domain for every mode, decided once at compile
  time", and the new printed line "A lookbehind outside the stretch":
  WHOLE `x` HOLDS, `3x` FAILS / SEARCHED `a7x x` `x`@2 / FIND-ALL `a3x a7x x` [`3x`@1, `x`@6, `x`@8]
  (`/(?:(?<=a)(?<h>\d))?x/ & (h ?: <5)`), run (PROGRAM1202E), equal to the record's (b) answers. The pointer in
  core/conditions/form/optional-entry's domain bullet now says "(which pattern, with what text around: ...)".
  (a), the stretch alone, is listed under `rejected:` with its run answers (domain {}; WHOLE `x` FAILS / SEARCHED
  FAILS / FIND-ALL [`3x`@1]). His words are cited in the `rulings:` of both details entries.

## MANAGER READINGS TESTED

- "where no surrounding text lets a match set the label, the domain is empty and `(h ?: <5)` never holds" — SUPPORTED
  as run (READING1202E): on `/\b(?:(?<=a)(?<h>\d))?x\b/` the (b) domain and the (a) domain are both empty; the entry
  holds on none of the 30941 pool subjects searched. Printed, marked the manager's reading, as "No text lets the label
  be set": WHOLE `x` FAILS, `3x` FAILS / SEARCHED `a7x x` FAILS / FIND-ALL `a3x a7x x` [] with `pcrec.test.never`.
- The MANAGER correction (record "2026-12-02 MANAGER — predfix149 merged; a reading of mine corrected"): the
  re-export spelling is `export("rx")`, not `export(rx)`. Cited at lib/builtin/export and core/modules/map as a
  `(class: MANAGER, no owner words)` item; the lib/builtin/export reading is now marked "WITHDRAWN as written by the
  manager". No base-file sentence.

## ANSWERS CHANGED

None. Every answer line at the cut is unchanged in core.md, library.md and parked.md (ANSWERS1202E); the only new
answer lines are the two above.

## WHAT MOVED

- core.md: optional-general's domain bullet (+4 lines: the ruled clause and the manager's reading); two printed
  lines added; optional-entry's domain-bullet pointer rewrapped into its 4 lines (the piece is at the 40-line cap).
- parked.md: parked/ideas/atomic gets one line, "It has returned with domain-context, as a "don't go back" operator
  (his spelling a placeholder); a question to come (the details entry)." No meaning changes.
- core_details.md: optional-general rulings (+DISCUSSION, +RULING), rejected (+(a)), readings (+2), history;
  optional-entry rulings (+RULING), history; core/patterns/atomic rulings (+DISCUSSION); core/modules/map rulings
  (+MANAGER).
- parked_details.md: parked/ideas/atomic rulings (+DISCUSSION), history (his words verbatim and the re-run run
  table: as written / possessive `?+` / `(*SKIP)` / `(*COMMIT)`, all equal to the record).
- library_details.md: lib/builtin/export rulings (+MANAGER), reading marked WITHDRAWN as written.
- The evidence directory and the history index line (docs/dev/history/claude_md/docs__dev__lanes.md).

## DRAFT READINGS ADDED

- The manager's empty-domain reading (above), written into the base file and marked "The manager's reading".
- None of my own.

## OWNER QUESTIONS LEFT

Not ruled; none applied: no-go-back (the OWNER DISCUSSION entry; recorded under parked/ideas/atomic as history, a
question to come; the later "no-go-back: yes" record entry is the next fold's, R-1), bare-label-pattern,
pcrec-first-level, namespace-construction, sequence-mark, tuple-parts, zero-bound-alone, restriction-limit-spelling,
the explicit-default spelling inside a computed value. HELD1202E counts these slugs (plus `:::`) in the base files,
the same as at the cut.

## EVIDENCE AND COMMANDS

- Model: docs/dev/lanes/predfold1202e_evidence/predfold1202e_model.py, run from the worktree root with
  `timeout 900 python3 -I -B docs/dev/lanes/predfold1202e_evidence/predfold1202e_model.py`. Last line:
  `predfold1202e_model: 9 checks, 0 failed` (exit 0). Output: predfold1202e_model.out.
- SUCC1202E re-runs predfix149_model, which now ends "11 checks, 3 failed (SUCC149, ANSWERS149, HELD149)". Each of
  those FAIL lines is declared by its text in predfold1202e_succ_decl.tsv: CITES149 is now green; ANSWERS149 and
  ANSWERS148 are red because of the two new lines; HELD149 is red because domain-context is now ruled.
- Sabotage: `PREDFOLD1202E_SABOTAGE=s1..s9` each turned exactly its own check red, 9/9
  (predfold1202e_sabotage.out). s2 to s7 are document-side plants: the clause, a printed program, the reading mark,
  a table value, a citation, an earlier answer.
- Lints: `python3 -I scripts/pred_doc_lint.py` failed 0; `make -s test-plan-lint`, `make -s test-doc-lint` green.
  `scripts/lanecheck` DONE rc=0.
