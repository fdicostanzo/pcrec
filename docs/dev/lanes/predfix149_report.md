# predfix149 — review r149's ruled dispositions applied; the review filed

Lane predfix149 (opus), 2026-12-02, branch `lane/predfix149` cut from `lane/pred-rev28` at 531241dbe. Design only:
no edits under src/ cli/ lib/ memfn/ tests/ scripts/; no make beyond test-plan-lint and test-doc-lint.

## STATE AT HANDOFF

STATE: delivered. Every ruled disposition of review r149 is applied (FIX-NOW, DOC, and the PLAN items done in this
lane: GENFORM-7, GENFORM-8, EXAMPLES-2); EVAL-1 (ii) and (iv) stay HELD behind pcrec-first-level. The review is filed
as docs/dev/reviews/2026-12-02-r149-predfold1202d.md with its critic files and an INDEX line. The three record
entries in range are cited at every tag. Rulings file docs/dev/lanes/predfix149_rulings.md: empty at every re-read
(before each commit and before this report): last R-n applied: none. OWED runs: none.

Verdicts: `python3 -I scripts/pred_doc_lint.py` "checks passed 12705, failed 0"; `make -s test-doc-lint` and
`make -s test-plan-lint` green; chain head `predfix149_model: 11 checks, 0 failed`; sabotage 11/11 plants caught,
each failing its own check only; blocks_check "8 checks, 0 failed; plants 8/8 caught; OK".

Premise test at the cut (re-run by this lane): pred_doc_lint "failed 0"; predfix148_model "12 checks, 1 failed
(CITES148)", its FAIL line naming exactly the three new entries (OWNER PROPOSALS at 7 tags, OWNER DISCUSSION at 5,
MANAGER r149 at 4). Cleared: CITES148 now passes.

## RULINGS FOLDED

From r149_dispositions.md (quoted whole in the filed review), each by finding id:

- RULING-1 (FIX-NOW): core/conditions/defaults' shorthand bullet now reads "`(h ?: S)` answers as `(h = v: S)`, v any
  value of h's domain in S (`"0"` for `<5` on `/(?<h>\d)?x/`); with none it never holds", as at optional-entry;
  optional-general's readings item restated "on a pattern whose domain holds `0`". Sibling grep: 7 lines in the six
  files name `h = "0"`; 2 restated here, the rest already qualified (optional-entry, the r148 reading), a printed line
  on `/(?<h>\d)?x/`, a `pcrec.default.unused` reading, or history before-texts. FIX149's census: 1 non-history
  statement of the identity left, 0 unqualified.
- GENFORM-4 (FIX-NOW): optional-general's pattern bullet names "the DOMAIN PATTERN: the final pattern of the
  definition holding the condition (core/model/modes' sense, conditions included) with its conditions removed, every
  `&` pattern operand, `~` and lookaround applied", his quote kept; the printed line "A second `&` operand" says "in
  the domain pattern". "Final pattern" is left in core.md only in core/model/modes, core/operators/statements and his
  quote (4 lines). The `pcrec.search.empty` row ("a searched program") is unchanged: GENFORM-1 REFUTED, NOTED.
- RULING-2 (DOC): optional-general's and optional-edges' statements say "any value of their domain(s)"; the domain
  bullet keeps the old words as quoted ("the general form as first put").
- RULING-4 (DOC): the principle's point (1) ends "The manager's reading: KEEPING the origin is main's to build, a
  requirement on its graph form; NAMING the origin in a message is this principle's."; its details reading likewise.
- RULING-5 (DOC): core/holes/count's and core/diagnostics/warnings' readings in combination words.
- EXAMPLES-1 (DOC): "each of the two lines answers as the plain spelling".
- GENFORM-2 (DOC): the `pcrec.match.never` zero-values list is "(pattern, count, class, range end)"; one vocabulary
  over the five sentences: the cause is a COMBINATION of the count holes' values, a copy is what one combination
  makes (core/holes/insert's cell, core/holes/count's statement, core/holes/zero-values/count's statement "zero
  values leave no combination ... naming the empty hole", the row).
- GENFORM-3 + GENFORM-10 (DOC): one general sentence in core/diagnostics/warnings (every row follows
  source-terms-diagnostics; a narrowing cause names the narrowing part) and in core/diagnostics/errors; the
  `pcrec.test.never` row "names the parts that fix the outcome, a narrowing part included"; the walk of pieces moved
  into the principle's details as readings, each "restated" or "pending: wording at build" (pending: core/holes/resolve's
  "no automaton" error, lib/counting/count's "states" refusal, "over-budget rx", optional-edges' "within the budget").
- GENFORM-6 (DOC): core/diagnostics/warnings: "A warning on a compile-time fact fires where the compiler decides the
  fact; one it cannot decide is not given, so a stronger compiler adds firings and never changes an answer", the
  precedent the refusal by ability (optional-edges); "Under `warn.error` acceptance then depends on the compiler's
  reach, and `pcrec.warn.unused` fires by it too (the manager's reading, told to him)"; core/holes/pattern's bullet
  points at it.
- GENFORM-9 (DOC): parked/ideas/absent-set's (Q, D) trigger is "the first `!` identity a joint or a computed value
  needs (a rewrite, a printed equivalence) that the per-presence case split cannot state"; the `math.*` trigger is
  "the spellings pass stating how an explicit default is written inside a computed value (queued)".
- EVAL-1 (i)-(iii) (DOC): lib/builtin/eval's statement and bullet drop "the explicit module `pcrec.eval`" (usable
  only under `options.on("eval")`); one refusal text, `vm`'s ("the compile error saying the unit is required");
  its 2026-11-14 reading drops "only as an explicit MODULE ("requires module 'eval'" otherwise)"; the errors row's
  eval clause marked the manager's reading, pointing at lib/builtin/eval.
- GENFORM-7 (PLAN, done): `label-domain` DEPENDS ON `emptiness-equivalence` (the smaller of the two allowed changes:
  one edge, no block merged); its pieces cell filled (optional-entry, optional-general); siblings named in its
  reason (the join's and a `label:` set's `pcrec.match.never`, `pcrec.test.never`/`always`, `pcrec.default.unused`,
  `pcrec.label.unset`, `assert`). Filling the pieces derived five C8 pairs, each waived READ with its reason.
- GENFORM-8 (PLAN, done): the absent-set unlock's result is "a pair (presence, domain)" per label; the domain serves
  `?:`, test.never/always, match.never; the presence serves `pcrec.default.unused` and `pcrec.label.unset`;
  label-domain's meaning and building_blocks row carry presence.
- EXAMPLES-2 (PLAN, done): PROGRAM149 (below).
- EXAMPLES-3: NOTED (no change). GENFORM-1: REFUTED (no change).
- Record citations: OWNER PROPOSALS (class PROPOSALS, none a ruling) at its 7 tags, OWNER DISCUSSION (class
  DISCUSSION) at its 5, MANAGER r149 (class MANAGER, no owner words) at its 4; every item "cited, no meaning moved".
- HELD (not applied): EVAL-1 (ii), the switch's home in lib/builtin/options/restrictions, and (iv), the switch's
  scope (restriction or program option), both behind pcrec-first-level.

## MANAGER READINGS TESTED

- "a sub-namespace can be a file bound and re-exported (`rx := import("rx")` then `export(rx)`)" (record "2026-12-02
  OWNER DISCUSSION — nested namespaces; a path as a pattern value"): SUPPORTED in the spelling `export("rx")`:
  lib/builtin/import binds a file's exports as a map to a name, lib/builtin/export exports a binding by its name,
  and `.` reaches a member's field (core/modules/map; `pcrec.rx.digit` in core/modules/default-set). NOT SUPPORTED
  as written: a selector is a set of NAMES; a bare `rx` there is the bound map, as a pattern the alternation of its
  members (core/modules/map), so `export(rx)` selects the file names its members' patterns match, not `rx` (and if
  none, the selector's compile error). Untestable by matching (no matching involved). Recorded in
  lib/builtin/export's details readings, in no base file (READING149).

## ANSWERS CHANGED

None. Every answer part of every printed line in core.md, library.md and parked.md is unchanged from 531241dbe
(ANSWERS149); one program parenthetical is reworded ("A second `&` operand": "in the final pattern" -> "in the domain
pattern"). No factual sentence about what a pattern matches was added except RULING-1's restatement, run in
IDENT149: on `/(?<h>\d)?x/` `(h = "0": <5)` answers as `(h ?: <5)` in WHOLE/SEARCHED/FIND-ALL; on
`/(?:(?<h>\d)(?<=[5-9]))?x/` `(h = "5": <5)` does and `(h = "0": <5)` does not (WHOLE `x` HOLDS against FAILS).

## WHAT MOVED

- core.md: optional-general (statement, two bullets, one printed parenthetical), optional-edges (statement),
  core/conditions/defaults (one bullet), core/principles/source-terms-diagnostics (point 1), core/holes/pattern (a
  pointer), core/holes/insert (one cell), core/holes/count (statement), core/holes/zero-values/count (statement),
  core/diagnostics/errors (a general bullet; the last bullet joined onto one line, the piece at its 40-line cap; the
  eval clause and its piece column), core/diagnostics/warnings (two general bullets; the test.never and match.never
  rows).
- library.md: lib/builtin/eval (statement, bullet).
- parked.md: parked/ideas/absent-set (two triggers, the values-of-an-expression unlock).
- Details: readings restated (optional-general, holes/count, warnings, source-terms-diagnostics with the walk,
  lib/builtin/eval), the export reading, 16 citation items, history lines at 12 entries.
- docs/dev/pred/building_blocks.md: a CARRIED paragraph, the label-domain row. Data:
  docs/dev/lanes/predfix149_evidence/blocks/ (one edge, five READ waivers).
- Filed: docs/dev/reviews/2026-12-02-r149-predfold1202d.md and its directory (COMMON.md, ruling.md, examples.md,
  genform.md, coordinator_process.md); docs/dev/reviews/INDEX.md line; this report's line in
  docs/dev/history/claude_md/docs__dev__lanes.md.

## DRAFT READINGS ADDED

All the manager's (or this lane's) readings, marked as such in the documents, none ruled:
- core/diagnostics/warnings: the source-terms general sentence and the decided-fact sentence with its `warn.error`
  consequence (the latter TOLD per the MANAGER r149 entry).
- core/diagnostics/errors: the source-terms general sentence; eval's refusal "the same text" as `vm`'s.
- lib/builtin/eval: the refusal text, `vm`'s.
- core/principles/source-terms-diagnostics details: the walk's verdicts (restated / pending).
- lib/builtin/export details: the re-export reading's verdict (above).
- core/holes/zero-values/count: "naming the empty hole" (the reading status the piece already has).
- building_blocks: the five READ waivers' reasons; label-domain's dependency (the lane's pick, PLAN).

## OWNER QUESTIONS LEFT

Not ruled, not applied:
- domain-context (ASKED 2026-12-02; no R-n arrived).
- bare-label-pattern (proposal 3: a bare label as `pattern(label)`), pcrec-first-level (proposal 4: what is first
  level in `pcrec`; `sys`; eval out of `{*}`'s reach), namespace-construction (inline namespace literal vs a file
  per namespace): raised by the OWNER PROPOSALS / DISCUSSION entries, cited at their tags as class items only.
- sequence-mark, tuple-parts, zero-bound-alone, restriction-limit-spelling, the explicit-default spelling inside a
  computed value (the spellings pass; now the `math.*` unlock's trigger).
- HELD behind pcrec-first-level: EVAL-1 (ii) the switch's home in lib/builtin/options/restrictions, (iv) its scope.

## EVIDENCE AND COMMANDS

All from the worktree root /home/pcrec/projects/pcrec/worktrees/predfix149.
- `timeout 900 python3 -I -B docs/dev/lanes/predfix149_evidence/predfix149_model.py` -> last line
  `predfix149_model: 11 checks, 0 failed` (committed as predfix149_model.out). Its SUCC149 re-runs predfix148_model:
  `predfix148_model: 12 checks, 4 failed (SUCC148, FIX148, FORM148, PARKED148)`, each FAIL line declared by its text in
  predfix149_succ_decl.tsv (SUCC148: predfold1202d's PRINCIPLE1202D and EVAL1202D now name RULING-4's and EVAL-1's new
  text; FIX148: GENFORM-8's unlock; FORM148: EVAL-1's refusal text and errors row; PARKED148: GENFORM-9's trigger).
- PROGRAM149 (EXAMPLES-2): ten printed lines (optional-general's four, optional-entry's six) parsed from the document:
  the program in the parenthetical is run through libpcre2 (runs148's callout model, the domain computed from the
  parsed pattern) and the answers compared with the line's own; the parsed program equals the one the chain ran.
  Its plant s5 edits the DOCUMENT text (the operand `/(?:[5-9])?x/` -> `/(?:[4-9])?x/`) and turns the check red on
  both the program and the answers.
- `PREDFIX149_SABOTAGE=sN` for N in 1..11 -> predfix149_sabotage.out: 11 of 11 exit 1, each "11 checks, 1 failed"
  naming its own check.
- `python3 -I -B docs/dev/lanes/predfix149_evidence/blocks/blocks_check.py --root .` -> "blocks_check: 8 checks, 0
  failed; plants 8/8 caught; OK" (blocks_check.out).
- `python3 -I scripts/pred_doc_lint.py` -> "pred_doc_lint: checks passed 12705, failed 0".
- `make -s test-doc-lint`, `make -s test-plan-lint`: green.
