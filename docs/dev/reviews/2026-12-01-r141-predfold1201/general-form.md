# CRITIC general-form: r141 predfold1201

## Findings

### GENERAL-FORM-1 — Restrictions are "options", but the options piece's REACH rule cannot hold for them; the general form (one settings table: governs / reach / crosses import / combination) is planned and unstated
CONFIRMED (by the text; no run needed). Severity: design. Effort: medium (one table + three sentences). Blast radius:
lib/builtin/options, lib/builtin/options/restrictions, lib/builtin/import, parked/ideas/severity-table, main's [PRED-CLI-OPTIONS].
- The options piece defines what an option does by its reach: library.md:188 "`options.on(sel)` and `options.off(sel)`
  turn on or off, for the literals written after them in the file, the options ..."; library.md:193-194 "applies to
  the literals written after it in the same file, from the statement on ...; never across an import (a library file
  keeps its own options)".
- Restrictions are ruled to BE options (restriction-word-and-home, record line 14724: "a switch is an option
  (`options.off("vm")`) ... a target is a named bundle of options turned on the same way"), but a restriction governs
  what the PROGRAM compiles into, not literals after a point, and it DOES cross an import: library.md:113 "A library
  element that needs more than the program's restrictions allow ... is a compile error naming the element".
- So three combination rules exist for one kind of setting, none stated as one rule: within a file "the later
  statement wins" (library.md:253-254); command line vs source "the stricter wins" (library.md:255); program vs
  library: the program's restriction governs the library element (library.md:113), while "a library file keeps its own
  options" (library.md:194) would let a library file's own `options.on("vm")` re-allow the VM for its elements. Which
  wins there is not stated.
- Unstated cases the general form would settle: `options.off("vm")` written MID-FILE (does a binding above it escape
  the restriction, as a literal above an `options.on("dot-all")` does, library.md "Mid-file" line?); a matching option
  given on the command line (what is "stricter" for `case-insensitive`?); `options.on(/.*/)` selecting matching options
  and every target bundle at once.
- The general form already exists, named and unbuilt: parked.md:169-171 (severity-table) "its general form, one table
  of the file settings (what each governs, its reach, whether it crosses an import or a hole, its strength), is
  planned". Restrictions are the member that makes it necessary: they are the one setting whose reach is the whole
  program and whose combination is a MEET across authorities (CLI, program, library) rather than last-write.
PROPOSED disposition: FIX-NOW (DOC): add the settings table with one row per family (matching options, weak `i`,
warnings, restriction switches, targets, limits) and columns governs / reach / crosses import / crosses hole /
combination within a file / combination across authorities; mark the restriction row's reach and cross-import cells as
the manager's readings to tell. General form: a setting = (name, domain, reach, combine-within, combine-across).

### GENERAL-FORM-2 — `options.on/off(sel)` has no slot for a VALUE, yet restrictions are ruled to carry limits and bundles; `off` of a target is undefined
CONFIRMED (by the text). Severity: design. Effort: small to state, the spelling is a ruling to ask. Blast radius:
lib/builtin/options, lib/builtin/options/restrictions, lib/builtin/warn (sibling).
- library.md:266 (restriction-targets, record line 14021): "a switch overrides the bundle either way (on, off, a
  limit)"; the record's lean: a target = "a named bundle of switches plus limits, e.g. ... a tight state limit".
- The only spelling ruled for a restriction is the options call (library.md:252-253): `options.off("vm")`,
  `options.on("simd-dfa")`. `options.on(sel)` takes a selector and nothing else (library.md:188); no document gives a
  spelling for setting a limit (grep `limit` over library.md/parked.md: only library.md:266 and unrelated macros).
- A target is not two-valued: `options.on("simd-dfa")` is an ASSIGNMENT of several switches and limits; what
  `options.off("simd-dfa")` means (each switch back to what? the default? the value before?) is stated nowhere. One
  statement selecting two bundles with conflicting members (`options.on("simd-dfa" | "gpu-dfa")`) has no order:
  "the later statement wins" orders statements, not members of one selection.
- Sibling: the warning family has THREE levels by three method names (`warn.off/on/error`, library.md:170); options
  two; limits an open domain. The general form all three are instances of: `set(sel, value)` over a named list, each
  name with a declared domain ({on, off}, {off, on, error}, a count, a bundle = a list of (name, value)); `on`/`off`/
  `error` are named values of that one call, and a bundle is a named list of assignments applied in order.
PROPOSED disposition: PLAN (a spellings item, asked with a run when the first limit is designed) + DOC now: state that
a limit and `off` on a target have no spelling yet, and that one selection of two conflicting bundles is a compile error
until ruled. General form: a setting is a name with a domain; every control is "assign a value to the names a selector
picks".

### GENERAL-FORM-3 — "One rule for the three selectors" lists three members of a family of FOUR (import omitted), and the members disagree on the one fact the rule should fix: an empty selection
CONFIRMED (by the text). Severity: design (a typo's outcome differs by which call it is in). Effort: small. Blast
radius: lib/builtin/options/names, lib/builtin/warn, lib/builtin/export, lib/builtin/import, core/diagnostics/warnings.
- library.md:240-241: "One rule for the three selectors: a selector is a pattern over a named list (options, warnings,
  export) (the manager's reading)". `import(names)` is the same shape and is not listed: library.md:105 "`import(names)`
  takes a constant set of names, an rx over file names"; library.md:111 "The argument is a set of names, as `export`'s is".
- Empty selection, member by member: options: library.md:239 "A selector that selects no option is a compile error";
  import: library.md:112 "No file matched is a compile error (a reading)"; warnings: library.md:181 "A selector that
  selects nothing draws `pcrec.warn.unused`" (a warning); export: not stated.
- The stated reason for the options error is the typo (record line 14286, reading (c): "a typo would otherwise silently
  do nothing; the same reasoning as unused-definition-error"); it applies to a warning selector word for word. Two
  facts are also conflated on the warn side: "selects no NAME on the list" (a typo, the options case) and "suppresses
  nothing that FIRED here" (core.md:3502 `pcrec.warn.unused` "a `warn.off` that suppresses nothing"), which is
  legitimately a warning (a blanket `warn.off` for a library family not used in this file).
- Matching WHOLE is stated for options (library.md:228) and warnings (core.md:3491); for export and import it is not.
PROPOSED disposition: FIX-NOW (DOC, the readings are the manager's): state the rule once with four members and two
outcomes: a selector that matches no name ON THE LIST is a compile error everywhere (typo); a warning control whose
selected warnings never fire in the file draws `pcrec.warn.unused`; every selector matches whole. General form: a
selector is a pattern matched whole over a named list; the list is the only thing that varies.

### GENERAL-FORM-4 — The file's options reach an rx SELECTOR; the exemption is stated for strings only, though the reason (not matched against the subject) covers every selector
SUSPECTED (by the text; confirm by stating the reading and a run of a selector under `case-insensitive`). Severity:
design (compile-time selection, no match answer). Effort: one sentence. Blast radius: lib/builtin/options,
lib/builtin/warn, lib/builtin/options/names, lib/builtin/export, lib/builtin/import.
- library.md:213-214: "a string used as a name not matched against the subject (`capture("name")`, a warning
  selector's names) is unaffected". An rx literal is the other spelling of the same selector (`warn.off(/compare\.width\..*/)`,
  library.md:175) and its options are the file's: library.md:193 "applies to the literals written after it in the same
  file". So in a file opening `options.on("case-insensitive" | "extended-pattern-literals")`, `warn.off(/Pcrec\.Test\..*/)`
  and `warn.off(/pcrec\.test\.never # why/)` select differently from the same text in a file without them, and
  `options.off(/I/)` selects the alias `i`. "Any pattern" (record line 14286) makes rx selectors the common case.
- General form: program options govern patterns matched against the SUBJECT; a selector is matched against a NAME LIST,
  so no matching option applies to it, whatever its spelling (string or rx). The subject states it only for one spelling.
PROPOSED disposition: DOC (a reading to tell): a selector's pattern is read with no program options; its own written
flags still apply.

### GENERAL-FORM-5 — Exceptions 4, 5 and 6 are one family ("refused for now, the error naming the spelling to use"), not exceptions to one-spelling-one-meaning; the summary lists three of at least ten members
CONFIRMED (by the text). Severity: doc (maintenance: the list will drift). Effort: small. Blast radius:
core/spellings/syntax-summary.
- core.md:3582: the summary lists "the few principled exceptions to "one spelling, one meaning", each with its
  reason". Ex4 (core.md:3601: "`!` on a set or pattern and `~` on a test are compile errors naming the other"), Ex5
  (core.md:3602, `c := ($0: 5)` "refused for now") and Ex6 (core.md:3604, "`?:` on a joint ... is refused for now")
  give no form two meanings: each is a REFUSAL, the conservative-first overlay (core/principles/conservative-first),
  most with an error that names the right spelling.
- Members of the same family in the documents, not in the summary: `pattern($x)` "a compile error naming `pattern(x)`"
  (library.md:152); a bare numeral left of `:` "a compile error naming `$1`" (core.md, core/labels/numbers); `..`
  "a compile error" naming `...` (core.md:3550 / record line 14599); a bare `h[2]` on a label naming `@h[2]` (record
  line 14389); `x{}` naming `x*` (core/patterns/quantifiers/braces); `[a = A | b = B]` naming `[a = A, b = B]` (record
  line 14463); `~^A` naming `!^A` (core/filters/family); `_` in a pattern position "a compile error for now"
  (core/operators/bindings/unspecified); a literal's strict subset `\K`, `(*ACCEPT)`, `\G`, verbs, callouts
  "refused until their predicate meaning is defined" (core.md:292), which also qualifies Ex1's "Inside `/.../`
  everything is PCRE's".
- Picking three members and leaving seven out makes the list look complete when it is not, which is what his request
  for the summary was against ("exceptions must be known", record line 14242, the manager's reading).
PROPOSED disposition: FIX-NOW (DOC): replace Ex4-Ex6 by one line "A form refused for now is a compile error naming the
spelling to use (conservative-first)", pointing to the index that already exists for them, core/diagnostics/errors (core.md:3438, "this index is
PARTIAL"), which holds Ex4's members (core.md:3455) but not `pattern($x)`, the bare-numeral-names-`$1` error, or the
empty options selector. General form: refused-with-a-pointer is ONE rule; its rows live in the errors index, not the
syntax summary.

### GENERAL-FORM-6 — A backreference name from a hole is ALLOWED in core/patterns/literals and a compile ERROR in three other places
CONFIRMED (by the text). Severity: answer (a program is legal in one piece and refused in three). Effort: small (pick
one; the rx-text-boundary reading says allow). Blast radius: core/patterns/literals, core/holes/no-hole,
core/holes/insert, core/diagnostics/errors.
- core.md:285-286 (literals, rewritten in this fold): "A backreference's name may be a hole (`/\k<${n}>/`), under the
  group-name hole's rule: one name, known at compile time (a reading, the manager's)", from rx-text-boundary's reading
  (2), record line 14239.
- Against it: core/holes/no-hole headline "A backreference's name or number takes no hole (a compile error)";
  core/holes/insert's table row (core.md:2334) "a backreference's name or number; inside `\Q..\E` | core/holes/no-hole |
  no hole | no hole | no hole"; core/diagnostics/errors (core.md:3438ff) "a backreference name or number from a hole".
- General form: Ex1/rx-text-boundary say the hole is the one predicate form inside rx text, judged by POSITION
  (core/holes/insert "its meaning by position"); a backreference name is a group-name position. The fold moved one
  member and left its three siblings.
PROPOSED disposition: FIX-NOW: carry the literals reading into no-hole, the insert table (a row "a backreference's
name: as a group name, one value") and the errors index; or revert literals and keep the refusal. One choice, four sites.

### GENERAL-FORM-7 — The `_` "unspecified" rule is two rules (ABSENT vs UNCONSTRAINED); the count is the member that splits them, and one stale cell still says the old ruling
CONFIRMED (the documents' own printed lines, and libpcre2 10.46 for PCRE's `x{}`). Severity: design + doc (one stale
cell). Effort: small to state; the pattern cell is a ruling to ask when it is needed. Blast radius:
core/operators/bindings/unspecified, core/holes/count, core/holes/insert, core/spellings/syntax-summary Ex8.
- The headline (core.md:3171): "An argument given as `_` says the part is not written: the body means what the
  construct at that position already means without it". Ex8 (core.md:3607): "`_` alone is what the writer leaves out
  (a name, an argument, a count)".
- The count does not follow it. The piece's own lines: "The count left out of the body" (`E0(rx.digit)`, E0(x) :=
  `/(?:${x})/`) gives ONE digit (FIND-ALL `1234567 12` [`1`@0, ...]); "An exact count" (`E(rx.digit, _)`) gives `{0,}`
  (FIND-ALL [`1234567`@0, ``@7, ...]). PCRE's own "without the count" is literal text: run
  (general-form/brace.py, libpcre2 10.46): `x{}` WHOLE holds on `x{}` only, fails on ``, `x`, `xx`; `(?:\d){}` holds on
  `1{}` only. So `_` at a count means "any value", not "the part left out"; the owner ruled exactly that
  (brace-count-underscore, record line 14737: "`A{_}` an exact count left unspecified = any count").
- Two general forms, then: ABSENT (name, label, option, argument: the construct without the part) and UNCONSTRAINED
  (count bound 0/no maximum, exact count any). They coincide everywhere except the count, and they DIVERGE at the
  one cell still refused: a pattern position. ABSENT gives `/${a}${b}/` without `a` = `/${b}/` (the unspecified
  piece's own overlay line, core.md:3182, which states the ABSENT answer as what "the rule gives"); UNCONSTRAINED
  gives `anything` there. Lifting the overlay is a choice between the two forms, which the overlay line presumes
  already made.
- Stale cell: core.md:2329 (core/holes/insert, the count row, `_` column): "a whole count `{${n}}` a compile error
  (his ruling, exact-count-unspecified)", superseded by brace-count-underscore (record line 14737: "Supersedes ...
  'The underscore where a body writes an exact count is a compile error'"); core/holes/count (now `{0,}`) and the
  unspecified piece were updated, this cell was not.
PROPOSED disposition: FIX-NOW for the stale cell; DOC for the rule: state `_` as "the position's unconstrained value;
for a name, label, option or argument that is the part left out" (one rule, the count its witness), and mark the
pattern-position cell as the place the two readings part. General form: `_` = the top of the position's domain.

### GENERAL-FORM-8 — Of the eight "exceptions", only four give one spelling two meanings; Ex2 is Ex1 plus the one-scope rule, Ex3 is a partial list of the namespace-by-slot rule
CONFIRMED (by the text). Severity: doc. Effort: small. Blast radius: core/spellings/syntax-summary.
Classification, each against the rule it follows from (core.md:3593-3608):
| ex | what it is | general form it is an instance of | stated? |
|---|---|---|---|
| 1 | rx text vs language (`^`, `&`, `(?:`/`?:`, escapes, braces) | rx-text-boundary (core/patterns/literals) | yes; but "everything is PCRE's" omits the literal's strict subset (core.md:292) and says PCRE where the ruling says pcrec's regex language (core.md:273-275) |
| 2 | `(?i)` over `&`/`~` vs over an rx lookaround | Ex1 (its own text: "the lookaround half is PCRE's") + one-scope-rule (record line 14675: "everything written in a definition is settled where it is written") | both halves stated elsewhere; NOT an independent exception |
| 3 | a bare name: label left of `:`, binding right; a reference argument | namespace by SLOT: one-equals (record line 14463: "`:=` gives a NAME to a value, in the binding namespace ... `=` gives a LABEL ... in the label namespace") | partly; the summary lists 2 of the label slots |
| 4,5,6 | refusals | conservative-first, the errors index (GENERAL-FORM-5) | not exceptions to one-spelling-one-meaning |
| 7 | `(?<:x>...)` | the one named exception to rx-text-boundary (record line 14242) | yes; principled |
| 8 | `_` alone vs a leading `_` | its own text: "a rule on names, not syntax" | two jobs, principled; the count split: GENERAL-FORM-7 |
- Ex3's missing label slots, each a bare name in the label namespace: left of `=` in a label set (`[x = A]`, `(x = A)`,
  `${x = A}`, record line 14538); members of an export list (`[{year} = isodate]`); the name after `->` and `<-`; the
  argument of a reference parameter (`pattern(x)`, library.md:151). `$`/`@` are the marks that reach the label
  namespace from a binding slot. Stated as one rule ("a bare name is a binding except in a label slot: ..."), Ex3 stops
  being an exception and becomes the namespace rule's table.
PROPOSED disposition: DOC: fold Ex2 into Ex1 (a note), restate Ex3 as the namespace-by-slot rule with its full slot
list, and keep the exceptions list to the genuine double meanings (1, 3, 7, 8).

### GENERAL-FORM-9 — The placeholders table ("names each thing spelled") and the syntax summary ("the ruled syntax in one place") each omit ruled forms the other has, and both omit some
CONFIRMED (grep over core.md:3544-3609). Severity: doc. Effort: small. Blast radius: core/spellings/placeholders,
core/spellings/syntax-summary.
- In NEITHER: the comparisons `<` `<=` `>` `>=` and `==` dropped (number-or-text-literal, record line 14556: "`==`
  dropped; `<` `<=` `>` `>=` kept"); `range(lo, hi, step)` (same entry and record line 14580); `pattern(x)` with a
  reference parameter (dollar-in-pattern, record line 14446).
- In the summary only (ruled, absent from a table that claims every spelled thing, core.md:3545): `;` (statement-end),
  `#` comments (program-comments), `return(A)` (his placeholder name), trailing flags `/.../i` (trailing-literal-flags),
  `$x` and `$1` (numeral-as-label), `{*} := pcrec` as the provided-name home (counting-family-home).
- In the table only, ruled, absent from the summary's form lines: the prefix operators `!X` `~X` `^A` `!^A`
  (zero-width-family-spelling; the summary names them only inside Ex4), `atomic(X)` as a name (same ruling),
  arithmetic as `math.*` calls (plus-quantifier-or-addition, record line 14681).
PROPOSED disposition: FIX-NOW (DOC): give the table a row for every spelled thing and mark the ruled ones (it already
has the column); make the summary a projection of the table's ruled rows. General form: ONE table with a "ruled" column;
the summary is generated from it (or checked against it by pred_doc_lint), never kept by hand beside it.

### GENERAL-FORM-10 — The default restriction depends on the ENTRY, not the text: a one-literal program is "every PCRE pattern" with "no restriction beyond today's engine choice", while a predicate program defaults to no VM
SUSPECTED (by the text; confirm by stating which default `/(a)\1/` gets as a one-literal predicate program).
Severity: design (a program compiles or is refused by default). Effort: one sentence + a ruling if the manager's
reading is not enough. Blast radius: core/patterns/literals, lib/builtin/options/restrictions, lib/builtin/import,
main's [PRED-CLI-OPTIONS].
- core.md:280-281: "A one-literal program is a valid program: every PCRE pattern is one (a reading: no strict subset,
  no restriction beyond today's engine choice: lib/builtin/import)".
- library.md:259-260: "The VM engine itself is governed ...; plain PCRE outside the language is unchanged. The default
  (no VM) is his LEAN"; library.md:113 "automaton code only by default".
- `/(a)\1/` as a one-literal program: by the first, it compiles as today (VM allowed); by the second, a predicate program
  needing the VM is refused by default. The boundary "outside the language" is not defined when every PCRE pattern is
  also a program of the language. Also core.md:292 (the strict subset `\K`, `(*ACCEPT)`, ... "Inside a larger program")
  is a second entry-dependent rule: one literal alone vs one literal inside a program.
- General form: the DEFAULT row of the settings table (GENERAL-FORM-1) is per ENTRY (pcrec proper's pattern entry; the
  predicate front end; a library), and a one-literal program takes the predicate entry's defaults unless stated.
PROPOSED disposition: DOC now (state which entry a one-literal program is, the manager's reading); ASK only if the
answer is "the predicate default", since that makes every existing VM pattern a refused one-literal program.

### GENERAL-FORM-11 — UNLOCK (proposal): every label read is a function of a label REFERENCE; `$x` and `@x` are its two sugared members, `pattern(x)` the first unsugared one
PROPOSAL (nothing here is a ruling). Severity: design (an unlock). Effort: small to state.
- The family: `$x` the text, `@x` the settings array, `$1`/`@1` by number, `$0` the match so far (core.md:3591),
  `pattern(x)` the written pattern, declared with a reference parameter and called with a bare name (library.md:151,
  dollar-in-pattern, record line 14446: "`$` keeps one meaning, the text read"), and the still-unspelled carried
  capture "where a `$` reads, the form that reads the capture is still to be spelled" (core/values/reads,
  core.md:2098; placeholders row "the CARRIED-CAPTURE form").
- General form: a read is `view(<-x)` for a view in {text, settings, pattern, capture}; `$`/`@` are the two views
  common enough to earn a sigil; a number or `0` is a label name the reference accepts.
- Unlock: the carried-capture spelling becomes a ROW (one more reference-parameter function, e.g. a placeholder
  `capture_of(x)`, by the naming-pass `_of` rule for values) instead of a new sigil or mark; no new syntax, no new
  ambiguity, and the summary's Reads line gains no member. TRIGGER: the spellings pass reaching the carried-capture
  row (it is listed in core/spellings/placeholders), or the first example that needs a capture's value where `$` reads.
- Secondary: `@0` (no array of the match so far; core/diagnostics/errors already refuses "a group question or an index
  on `0`") falls out as "the settings view is not defined for `0`", a cell, not a special case.

### GENERAL-FORM-12 — UNLOCK (proposal): with settings as named values over a selector, both parked restriction ideas become ROWS of existing mechanisms
PROPOSAL (nothing here is a ruling). Severity: design (an unlock). Effort: none now; a sentence each when triggered.
- Per SECTION (parked/ideas/restriction-per-section, parked.md:524): restriction-word-and-home already names the cost
  "matching options and engine restrictions share one namespace (name prefixes such as `engine.vm` at the naming
  step)" (record line 14724). If a section is a name PREFIX (placeholder `search.vm`, `finalize.vm`), a per-section
  restriction is an ordinary option, and the ruled ANY-pattern selector (record line 14286) already selects across
  sections (`options.off(/.*\.vm/)`); no new statement or scope. Combination: the meet across authorities
  (GENERAL-FORM-1), per name. TRIGGER: the parked piece's own, "the design of a target beyond the default".
- Per DEFINITION (parked/ideas/restriction-per-definition, parked.md:532): "a library file keeps its own options"
  (library.md:194) already gives a library a place to write `options.on("vm")`; read as a DECLARATION met with the
  importer's restrictions (not a widening), it IS "a library piece marked needs the VM", seen at the import line rather
  than discovered at the element's compile error. Needs only GENERAL-FORM-1's cross-import cell set to "meet; refusal
  names the library's declaration". TRIGGER: the parked piece's own, "the first library element whose needs the
  importer should see declared".
- Sibling with the same shape: the warning family's "a per-binding form" (library.md:182-183, a reading). Reach is one
  column (file-from-statement / definition / section / program), not a per-family invention; the same table answers
  all three. TRIGGER: whichever of the three is designed first.
- Retires: the open question "`options.off` of a target" (GENERAL-FORM-2) if a target is a bundle of ASSIGNMENTS
  applied in order (off = not a member; the error says to assign the switches), and the warn/options difference in
  level names (three named values of one `set`).

### GENERAL-FORM-13 — UNLOCK (proposal): "refused like today's `--engine=dfa`" is one mechanism, not an analogy: the existing flag is the command-line side of the `vm` switch
PROPOSAL. Severity: design (an unlock, main's surface). Effort: none in the predicate documents beyond one sentence.
- His words (library.md:268-270, record line 14087): "There is an option, like today's engine=dfa, that simply says the
  pattern or predicate can't be built as written given the restrictions"; restriction-word-and-home: "the flag only
  restricts further" (record line 14724). Today's `--engine=dfa` already has exactly that semantics for pcrec proper.
- General form: one restriction namespace for every pcrec entry; `--engine=dfa` = `options.off("vm")` from the command
  line, met with the source by the stricter-wins rule. [PRED-CLI-OPTIONS] (main 3858b18f6, plan.md [PRED-CLI-OPTIONS]) then is a
  mapping row (existing flag -> option name), not a new flag family, and GENERAL-FORM-10's entry question has one
  answer for both front ends.
- TRIGGER: [PRED-CLI-OPTIONS] chartered (its own trigger: "the predicate front end's first build" and [IFACE-PUSH]).

## PROBED-AND-HELD
- Selector family membership and empty-selection outcomes: 4 members (options, warnings, export, import) read in full
  (library.md:104-142, 169-243); held: "the later statement wins" is stated alike for options and warnings.
- Placeholders table vs summary: 31 table rows and 4 summary form lines cross-checked by grep for 25 spellings; held:
  every summary form line's member that is ruled has a ruling in the record range (14221-14762).
- The eight exceptions: each traced to its ruling or piece; held as principled: Ex1 (rx-text-boundary, 14221), Ex7
  (label-only-group-home, 14242), Ex8's two jobs (underscore-group-name, 14693).
- Ex4's two refusals agree with core/filters/family's operator table (core.md:2065-2070) cell for cell (4 cells).
- Restrictions piece vs its five rulings (14021, 14038/14053, 14061, 14087, 14724): every quoted owner sentence present;
  the withdrawn readings (two layers, realizer bundles) are absent from the base file (library_details.md:266 records the
  withdrawal); per-section and per-definition are parked, not applied.
- `_` positions: 7 printed lines of core/operators/bindings/unspecified read; the count lines agree with
  brace-count-underscore. libpcre2 10.46: `x{}`, `x{,}`, `(?:\d){}` are literal text (4 patterns x 7 subjects, WHOLE,
  general-form/brace.out; witness length up to 4); `x{0,}` holds on ``, `x`, `xx`.
- Option names: the five names and aliases, the alternation form and the binding of a selector (library.md:227-243)
  agree with words-and-strings and options-any-pattern (14263, 14286).

CRITIC COMPLETE general-form
