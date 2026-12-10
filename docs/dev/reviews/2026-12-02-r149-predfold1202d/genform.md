# r149 predfold1202d — lens GENFORM

## Findings

### GENFORM-1 — `pcrec.search.empty` restatement MOVES the trigger: "final pattern" (conditions excluded) became "program" (conditions included)
CONFIRMED (a run). Severity: design (a warning's trigger moved under "meanings unchanged"). Effort: one cell. Blast: the
`pcrec.search.empty` row; the empty-search-error ruling's statement.
- R/subject/core.md:3631 now: "a searched PROGRAM that can report an empty find". BASE (`git -C R/clone show
  195549592:docs/design/predicates/core.md`, line 3594): "a searched FINAL PATTERN that can report an empty find". The
  ruling (COND-FAMILY.md:2842-2848) is on "a nullable final pattern SEARCHED" / "a searched pattern that can match
  nothing". The same fold DEFINED "final pattern" (core.md optional-general, ~1866): "every `&` pattern operand, `~`
  and lookaround applied, CONDITIONS EXCLUDED". So the BASE row fires on a nullable pattern whatever its conditions;
  the new row only where the conditions also let the empty text through.
- Run (kit, from the round dir; `K.cond("(?<h>\d*)", ["h"], test)`): CONTROL `lambda L: True` FIND-ALL `a1b` =
  [0-0, 1-2, 2-2, 3-3] (the final pattern IS nullable: empty finds). The condition `(h: <5)` (sentence implemented:
  h present, a canonical numeral (number domain: the empty text is no number), value < 5): FIND-ALL `a1b` [`1`@1];
  `` / `a` / `7` FAILS in every mode; SEARCHED `x 3 77` `3`@2. Minimum witness length 0 (the empty subject) reached.
  So `/(?<h>\d*)/ & (h: <5)`, searched: BASE row fires (nullable final pattern), new row does not (the program can
  never report an empty find). Observed: trigger differs; expected (form call (c)): meaning unchanged.
- Fix shape: keep the trigger on the final pattern and move only the message clause to source terms ("a searched
  final pattern that can match empty; it names the written parts that can match empty"), or rule the narrowing as a
  change. The source-terms principle governs what a message SAYS, not which program state fires it.

### GENFORM-2 — the count-hole restatement dropped the ZERO-VALUES count case from `pcrec.match.never`'s row, and left its sibling sentences in copy terms
CONFIRMED (text diff). Severity: doc (a trigger now covered only vacuously; a message clause that cannot apply).
Effort: small (one row clause + two sibling sentences). Blast: `pcrec.match.never` row, core/holes/zero-values/count,
the core/holes/insert table.
- BASE row: "every copy of a product removed, a hole of zero values or all members removed (pattern, class, range
  end)". Zero values in a COUNT hole (core.md:2605 "zero values remove every copy ... with the can-never-match
  warning") was covered by "every copy removed" (zero values = zero copies); the zero-values clause names only
  "(pattern, class, range end)". NEW row (core.md:3639): "a literal whose count holes' every combination of values is
  illegal (it names the holes and values)". With `n := []` there are no combinations: covered only vacuously, and
  "it names the holes and values" names no values. The meaning held only by a vacuous-truth reading the text does not
  state.
- Siblings left in lowered "copy" terms (if "copy" is lowered, as form call (c) treated it): core.md:2605 (the
  zero-values count piece's statement, a WARNING TRIGGER: "remove every copy ... with the can-never-match warning"),
  core.md:2415 (the insert table's zero-values cell "every copy removed"), core.md:2475 (count's statement "an
  illegal copy removed whole"). If instead "copy" is the language's own vocabulary (core/holes/count defines the
  copies; "The copies are written as PCRE's branch reset"), the restatement was not needed; either way the five
  sentences now speak two vocabularies for one fact.
- Fix shape: add "count" to the row's zero-values list ("a hole of zero values (pattern, count, class, range end)")
  and restate core.md:2605 in the row's words ("no combination: the literal never matches; the warning names the
  empty hole").

### GENFORM-3 — the principle was applied to five rows only; the diagnostic that IS the owner's concern (`pcrec.test.never` from an intersection-narrowed domain) says nothing of which source parts it names
CONFIRMED (text). Severity: doc/design (the principle's point 2 not carried to its first real client). Effort: one
row clause + the walk list below. Blast: core/diagnostics/warnings, core/conditions/form/optional-general.
- core.md:3630, `pcrec.test.never`: "a test whose outcome is fixed ..." — no naming clause, while the four restated
  rows gained one ("it names the written parts", "it names that side and its flag", "named where it is written",
  "it names the holes and values"). The new printed lines core.md:1879-1880 (`/(?<h>\d)?x/ & /(?:[5-9])?x/ & (h ?: <5)`
  and the `~/[0-4]x/` spelling) print bare "`pcrec.test.never`". Here the fixed outcome is the PRODUCT of an `&`
  operand / a `~` with the `?:` set: exactly his C++-template concern (a result of intersection) and point 2's "the
  smallest set of source parts that still cannot match together" = {the `?:` set `<5` (line), the second operand or
  `~` (line) that removes `0`-`4` from h}. Nothing says the message names the narrowing operand rather than "h's
  domain is 5..9" (a lowered fact). Same gap: core.md:1880's line "A label at two depths" (the narrowing is the loop's
  re-setting), and `pcrec.match.never`'s "an alternative of a narrowing site" (it names the alternative, not the
  narrowing part).
- The walk (errors table, warnings table, piece-local diagnostics; grep "compile error|warning|pcrec\." with
  automaton/product/copy/state/final-pattern terms). Stated in LOWERED terms and not restated:
  (1) core.md:2466 + 2472, core/holes/resolve line 4's compile error: "whose side ... has NO AUTOMATON ... cannot be
  formed into one pattern" (the side's regularity named by the automaton; the source fact is "a backreference to an
  unbounded group" / "a test on a label's value"); not in the errors index either.
  (2) library.md:715 (lib/counting/count): refused "where it would cost more STATES than the budget allows" (the
  message names `exactly`: source; the trigger and any "why" are states). Same for core.md:2329/2336 "over-budget rx"
  and core.md:1823 "cannot decide ... within the budget" (no budget in source units).
  (3) core.md:2605, 2415 (count copies; GENFORM-2).
  (4) `pcrec.test.never`, `pcrec.label.unset`, `pcrec.default.unused`: source-neutral triggers, no naming clause
  (fine as triggers; no message rule).
  Stated in source terms already (held): every errors-table row (core.md:3577-3605; each names a written form, and many
  say what it names), `pcrec.dollar.filter`, `pcrec.hit.nullable`, `pcrec.test.consumes`, `pcrec.class.join` (it
  points at a spelling), the restrictions refusal (library.md:301 "names the piece, what it needed, and the target or
  switch").
- Fix shape: one sentence in core/diagnostics/warnings ("each row's text names the source parts per
  core/principles/source-terms-diagnostics; where a row's cause is a narrowing, it names the narrowing part") rather
  than per-row clauses (the five rows are siblings of a general rule; per-row clauses are the special-case form).

### GENFORM-4 — "final pattern" now names three things: the program's `return(A)`, the domain's operand-applied pattern, and (in the BASE search row) what form call (c) treated as lowered
CONFIRMED (text). Severity: doc (terminology; feeds GENFORM-1). Effort: small. Blast: optional-general, statements,
warnings.
- core.md:3302 (core/operators/statements): a program "states a final pattern only as `return(A)`" (a SOURCE term,
  his "explicit final pattern", library.md:163). optional-general (~core.md:1866): "the FINAL pattern of the definition
  holding the condition: every `&` pattern operand, `~` and lookaround applied, conditions excluded" (a per-definition
  composed pattern, not `return`). Form call (c) removed "final pattern" from `pcrec.search.empty` as lowered.
  A definition with no `return` and a binding that is not the program both have a "final pattern" in the domain
  sense; under the statements sense only a program does. Fix shape: name the domain's pattern by its own term
  ("the definition's combined pattern") or state that the two coincide for a program.

### GENFORM-5 — `options.on("eval")` is not in its rule family: neither options piece the errors row cites carries `eval`, its error text differs from `vm`'s, and switch-vs-program-option scope is unstated
CONFIRMED (text). Severity: design/doc. Effort: small (two bullets) + one ask-or-settle (scope). Blast:
lib/builtin/eval, lib/builtin/options/names, lib/builtin/options/restrictions, core/diagnostics/errors.
- The errors row (core.md:3599) cites lib/builtin/options/names and lib/builtin/options/restrictions for
  "`options.on("eval")` likewise until its unit". Neither piece names `eval`: names (library.md:258-277) lists five
  option names; restrictions (library.md:279-317) names the `vm` switch and targets only. By the names piece's own
  rule, `options.on("eval")` today is "a selector matching no name on its list ... a compile error, a typo" — a
  DIFFERENT error from "requires the unit". The family rule exists only in lib/builtin/eval's bullet.
- Wording: `vm`'s "on" is "a compile error saying it requires the VM unit" (library.md:302, errors row "it says the
  unit is required"); eval's is "a compile error naming the option" (library.md:194, library_details "naming the
  option"); the errors row says "likewise". Two texts for one rule; per source-terms (and D26's "requires module
  'X'") the `vm` form is the one.
- Scope: `vm` is a RESTRICTION (whole program, last statement decides, binds imported elements; "a library file's own
  `options.on("vm")` lifts nothing", library.md:313-314). A program option applies to "the literals written after it
  in the same file" (library.md:228). `eval` links a runtime (output no longer self-contained, library.md:192): that is
  a what-the-program-compiles-into fact, i.e. the restriction family; but nothing states it, so a library calling
  `eval` under its own `options.on("eval")` is undecided (lifted, as an option; or not, as a restriction).
- "never by default" vs `{*} := pcrec` giving the name bare: consistent (the NAME is default, the USE is not), held.
  But the statement (library.md:189) and bullet still say "only the EXPLICIT MODULE `pcrec.eval` would provide" — with
  eval a member of the predeclared tree, nothing is explicit about the module; the opt-in moved from the module to
  the switch. And the details reading (library_details ~205) still says "requires module 'eval'" otherwise. Stale.
- Fix shape: one bullet in lib/builtin/options/restrictions ("`eval` is a switch, off by default; its "on" is the
  unit-required compile error until its unit lands, as `vm`'s"), drop "explicit module" from lib/builtin/eval, and
  one error wording.

### GENFORM-6 — "where the compiler can decide it" is stated at ONE sibling (the hole edge); the general fact (an undecidable structural warning is not given) and its consequence for `warn.error` / `pcrec.warn.unused` are stated nowhere
SUSPECTED (design; confirm by asking whether a program under `warn.error(/.*/)` may compile on one build and be refused
on another). Severity: design. Effort: one sentence in core/diagnostics/warnings. Blast: every `pcrec.match.never`
cause, `pcrec.test.never/always`, `pcrec.warn.unused`.
- The qualification sits at core/holes/pattern (core.md:2436-2437) only. Its siblings carry none: the sequence join
  (core/patterns/sequence, core.md:385-397, says nothing of the warning; the record's join answer is "one reading"
  with the hole, and the manager's reading "a warning that cannot be decided is simply not given" lives only in the
  record entry "lookarounds at a sequence join"); an `&` operand alternative and a `label:` set alternative (row
  core.md:3639, header "known at compile time" — that header is the general form the hole bullet restates);
  `pcrec.test.never/always` on a `?:` whose domain needs a non-regular side (a backreference narrowing h): undecidable
  by the same machinery, unqualified.
- Against the warnings statement (core.md:3617): "moves no answer" HOLDS for match answers (not given = no answer
  moves). "One stable name" holds. But "can be ... made an error by a selector": under `warn.error`, a warning that
  fires "where the compiler can decide it" makes ACCEPTANCE depend on compiler ability (a stronger build refuses a
  program a weaker one compiled); and `pcrec.warn.unused` ("a control whose selected warnings never fire") then fires
  or not by ability too. Neither consequence is stated; core/principles/structural-warnings ("structural") reads as
  a property of the written program, not of the compiler's reach.
- General form: one sentence in core/diagnostics/warnings: "a warning on a compile-time fact fires where the compiler
  decides that fact (the record's 'a warning that cannot be decided is simply not given'); what a stronger compiler
  adds is a new firing, not a new answer", plus the `warn.error` consequence ruled or asked; the hole bullet then
  points at it. UNLOCK: the same sentence covers optional-edges' compile error "by ability" (core.md:1823) — both are
  ability-dependent diagnostics; TRIGGER: the first warning built on the emptiness test (emptiness-equivalence).

### GENFORM-7 — label-domain and emptiness-equivalence record ONE fact as two unconnected blocks; the can-never-match emptiness test the record calls "the same intersection machinery as absent-domain" is on neither's edges
CONFIRMED (TSV + text). Severity: maintenance/design (the building-blocks map). Effort: small (edges + a pieces
cell). Blast: building_blocks.md 3.2, blocks.tsv, the absent-set unlock.
- building_blocks.md:209/220 and docs/dev/lanes/predfix148_evidence/blocks/blocks.tsv: `emptiness-equivalence` =
  "Deciding whether a set is empty ... by the product" (deps checker-product, subset-dfa-min, expression-parser;
  pieces: lib/assert/assert only). `label-domain` = "the product projected onto the label, MET WITH A TEST'S SET at
  compile time" (deps checker-product, lookahead-obligation, label-tags-runtime, enumerate-finite, numeral-range-set;
  pieces: "-", NONE). "Met with a set" and asking whether it is empty IS emptiness-equivalence's question (domain ∩ S
  = {} is `pcrec.test.never`; = D is `pcrec.test.always`). label-domain does not depend on it; the record entry
  "lookarounds at a sequence join" says the join's can-never-match is "the emptiness of the joined pattern's
  automaton, the same intersection machinery as absent-domain": a shared fact recorded in neither block.
- Also: `pcrec.match.never` / `pcrec.test.never` (core/diagnostics/warnings) are pieces of neither block; the warning
  blocks (warning-framework, form-keyed-warnings) do not depend on emptiness-equivalence, though [NEVER-MATCH] is
  credited to it (building_blocks.md:373). label-domain's empty pieces cell: its pieces are optional-entry /
  optional-general (where the domain is defined); the TSV row says "-".
- General form: ONE block "compile-time set facts over the product" (project, meet, empty?, equal?), with label-domain
  as its projection member, or label-domain depending on emptiness-equivalence. Siblings to name on it: the four
  warnings of the absent-set unlock, the join's `pcrec.match.never`, `assert`'s emptiness, `pcrec.label.unset` and
  `pcrec.default.unused` (presence: GENFORM-8).
- blocks_check (8 checks, plants 8/8) cannot see this: it checks the TSV against itself and the documents' tags, not
  whether two blocks state one operation (a control sharing its source with what it checks, learnings §3).

### GENFORM-8 — the absent-set "values of an expression" unlock claims four warnings "on one fact", but `pcrec.default.unused` (and the unlisted sibling `pcrec.label.unset`) rest on a label's PRESENCE, which the domain cannot carry (core/principles/no-absence)
SUSPECTED (design; confirm by stating the one fact as a value set and checking it decides "can never be absent").
Severity: design. Effort: one clause in parked/ideas/absent-set + label-domain's line. Blast: the unlock, label-domain.
- parked.md:579-582: "one compile-time 'values of an expression' analysis serving `?:` and the four warnings on one
  fact: `pcrec.test.never`, `pcrec.test.always`, `pcrec.match.never` (a `label:` set alternative meeting no value) and
  `pcrec.default.unused` (generalised, a reading: a default or `?:` on a left part that can never be absent) ...
  Its block: label-domain". label-domain is "a label's value set" (building_blocks.md:220). Whether a label CAN BE
  ABSENT is not a member of a value set: core/principles/no-absence, "A set never contains absence" (core.md:~50).
  So default.unused needs a second fact (presence over the final pattern), and so does `pcrec.label.unset` ("a label
  a condition names can be absent where it is read", core.md:3627), the missing fifth sibling. The four do not share
  ONE fact; they share one analysis computing a PAIR (can be absent; the value set), or the domain must be stated as
  over values-or-absent (against no-absence, which is ruled for sets, not for an analysis result).
- Fix shape: state the analysis's result as (presence, domain) per label; label-domain gains "and whether the label
  can be unset there"; the unlock lists label.unset beside default.unused.

### GENFORM-9 — two of the new absent-set triggers cannot fire as written: the (Q, D) trigger is a legal shape the documents already write, and the `math.*` trigger's refusal asks for a remedy with no spelling
CONFIRMED (text). Severity: doc (parked triggers). Effort: two trigger sentences. Blast: parked/ideas/absent-set.
- (Q, D), parked.md:583-587: "TRIGGER: default-set's own, or the first `!` over a joint or a computed value". `!` on
  any test is legal (core/filters/negation) and `?:` on a joint/computed value is ruled legal (optional-edges), so
  `!((a, b) ?: ...)` is a program of the language TODAY; the projection bullet two lines below WRITES and runs one
  (parked.md:585, `!((a, b) ?: ("5", "3"))`, run PARKED148). Either the trigger has fired (and the idea should
  leave parked) or "first `!`" means something unstated. Its answer needs nothing from (Q, D): it follows from the
  general `!` and the per-presence-pattern absent case (optional-edges). A trigger that can fire is a PROBLEM the
  parked form would solve, e.g. "a `!` identity needed for a joint or computed value (a rewrite, a spelling, a
  printed equivalence) that the per-presence case split cannot state".
- `math.*` per-part D, parked.md:576-578: "TRIGGER: the first refusal by ability a real program meets" — the
  refusal (core.md:1823, errors row core.md:3593) "asks for an explicit default", and the same bullet says how an
  explicit default is written inside a computed value "is not yet stated (queued for the spellings pass)". So the
  refusal text cannot be honoured today; the real trigger of the unlock is the spellings-pass item (QUEUED in record
  "2026-12-02 MANAGER — predfold1202b merged ..."), which is a scheduled event, not a program meeting a refusal (none
  exists before a build: design only).
- The projection's trigger ("the first program that meets that refusal", the read-in-set refusal) and the
  values-of-an-expression trigger ("the first of them built") can fire (at build): held.

### GENFORM-10 — the principle's application list lives in a lane report, not in the documents
CONFIRMED (text; the report itself is DENIED and was not opened). Severity: maintenance. Effort: move the list into
the details entry. Blast: core/principles/source-terms-diagnostics.
- core_details.md (source-terms-diagnostics readings): "the existing diagnostic pieces checked against it (report
  only, no meaning moved): lane predfold1202d's report, section WHAT MOVED, lists each whose stated trigger or
  message is in lowered terms." The documents are the contract; a lane report is a delivery note. Which pieces still
  speak lowered terms (GENFORM-3's walk: core/holes/resolve line 4 "no automaton", count's "states", the copy
  sentences) is therefore invisible to the next fold, and nothing marks them as pending under the principle. Fix
  shape: the walk as a readings bullet here (piece tag + the lowered words), each "restated" or "pending: wording at
  build" (points 2-3 are a direction).

## PROBED-AND-HELD

- Point 1's scope (core.md:186-201 + core_details source-terms readings): stated as main's graph-form requirement
  ("main's to build, not a rule of this language"), SUPPORTED by the ruled entry's own "sent to main as a graph-form
  requirement"; the statement's "where each part came from" is the message obligation that consumes it: consistent.
- `pcrec.anchor.whole` (BASE 3598 vs core.md:3634): trigger text unchanged, a naming clause added: meaning unchanged.
- `pcrec.case.fixed` (BASE 3607 vs core.md:3644): `fixed` is defined as "the pattern's own flag set its case"
  (core.md:2672), so "an `&` side whose own case flag keeps a letter of the result `fixed`" = "a letter made by `&`
  whose `fixed` mark" (either side's, core.md:2705): meaning unchanged. (Neither text covers `~`, which
  core/holes/flags/in-filter also resolves; pre-existing, not raised.)
- `pcrec.match.never` count clause: meaning unchanged for 1+ values (every copy removed <=> every combination
  illegal); the zero-values case is GENFORM-2.
- `{*} := pcrec` giving `eval` bare vs "never by default": consistent (name default, use switched); GENFORM-5 for the rest.
- domain-context left UNSTATED: optional-general's "the definition's own, never its use site's" decides the per-use
  variant only; both domain-context options (stretch alone / any surrounding text) are use-site independent, so neither
  is chosen. No printed line runs a lookbehind reaching outside the stretch.
- Projection trigger and the values-of-an-expression trigger can fire (GENFORM-9 last bullet).
- blocks_check from R/clone: "blocks_check: 8 checks, 0 failed; plants 8/8 caught; OK" (structural checks c1-c8 only).
- Kit CONTROL for GENFORM-1: `lambda L: True` on `(?<h>\d*)` reproduces the bare pattern's 4 empty/non-empty finds on `a1b`.

CRITIC COMPLETE
