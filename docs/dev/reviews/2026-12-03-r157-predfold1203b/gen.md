# CRITIC GEN: predfold1203b (r157)

## Findings

### GEN-1 — five `rulings:` lines still say the shadow sentence "stays as written" (CONFIRMED; doc; effort 5 one-line marks; blast: 5 details pieces)
The one-kind-per-name rulings line ends, in five places, verbatim: "NOT applied: the OBSERVATION "I can't think of a
legitimate need for shadowing names" reaches naming-pass item (5), "A name may be shadowed" (core/operators/bindings),
which stays as written: asked as no-shadowing". The sentence "A name may be shadowed" is gone from the base since this
fold (diff hunk core.md @@ -3047: replaced by "No shadowing (ruled, no-shadowing)"). Sites, none marked:
core_details.md:2088 [core/labels/paths/argument-default], :3937 [core/operators/bindings], :4710
[core/diagnostics/errors], :4798 [core/diagnostics/warnings]; library_details.md:225 [lib/builtin/pattern].
The fold DID mark the parallel items: the readings item core_details.md:3954 got "[SUPERSEDED 2026-12-03: applied by the
ruling no-shadowing ...]" and the naming-pass rulings line :3940 got "— REVERSED 2026-12-03 by no-shadowing". So the
documents' own convention marks a rulings line whose state-claim moved; these five were missed (the census searched
"shadow" in readings, not in rulings). Command: `grep -n 'stays as written' R/subject/*_details.md` (5 hits, 0 marked).
Fix: append "[APPLIED 2026-12-03 by no-shadowing: the sentence replaced by the ban]" to each.

### GEN-2 — details readings still reading the shadow rule / the hiding warning as live (CONFIRMED; doc; effort 2 marks; blast: argument-default, warnings)
(a) core_details.md:2105 (one-label-rule reading (2), status SUPPORTED) supports itself with a quoted BASE sentence:
"a hole's own binding, its scope the hole (core/operators/statements, ...; "an inner binding … hides the outer one inside
its scope", core/operators/bindings)". That base sentence no longer exists (removed by this fold); the reading's three
stacked markers ([RESTATED r152 A1], [WITHDRAWN r152 A4 (a)], [r152 A4 (b)]) do not cover it. A reader following the cite
finds the ban. (b) core_details.md:4813 [core/diagnostics/warnings] readings: "the binding-hides-label warning is the
owner's 2026-11-13 "Warn (or error) on hiding label", read as a warning — UNTESTED." — unmarked, while the same piece's
:4816 says the `pcrec.label.hidden` row is removed (NO CASE LEFT). His 2026-11-13 "(or error)" is now the ruled form
(one-kind-per-name / no-shadowing). Pre-existing for (b) (predfix152 removed the row) but it is a live reader of the
hiding world the fold set out to retire. Fix: mark (a) "[its cited base sentence REMOVED 2026-12-03 by no-shadowing]";
mark (b) "[ANSWERED 2026-12-03: an error, one-kind-per-name and no-shadowing; the warning has no row]".

### GEN-3 — details readings print banned programs (`date :=`, `<-date`, a parameter `rx`) as legal and run; two of them describe base lines the fold renamed (CONFIRMED; doc; effort 1 sentence + 2 renames; blast: 8 readings in core_details)
The rename covered base program text only (47 lines, `date` to `ymd`). Every printed program "assumes `{*} := pcrec`
first" [core/modules/default-set; core/operators/statements], under which `date` (a family) and `rx` ("as today") are
bare, so each of these readings (not quotes, not history: `readings:` items with live statuses) now states a
no-shadowing compile error as legal:
- core_details.md:2243 [core/labels/paths/placed-part] "line 3's example re-spelled ... (`date := [year = /\d{4}/] SEQ
  "-" SEQ /\d\d-\d\d/ & (year: < 2100)` ...) — RUN (the line "The context left behind")": the base line it names now
  prints `ymd := …` (diff core.md @@ -1720). A direct rename miss.
- core_details.md:4198 [core/operators/bindings/reference] "... (no reference lists; `<-date` and a missing
  `date.year`, review r141 C22)": the base line ("A missing label") now prints `<-ymd`, `ymd.year`. Same miss.
- parameter `rx`, stated legal/run: :912 [core/labels/rule/gates] `N5(rx) := …` ("`3xx` holds, `7xx` fails, RUN");
  :1184 [core/labels/rule/argument-place] "`B(rx) := rx & (rx.g: < 5)`, is legal (WHOLE `3` HOLDS, `7` FAILS) —
  SUPPORTED as run"; :1792 [core/labels/export/named-list] `N2(rx)` "the other reading (legal ...) RUN"; :1830
  [core/labels/paths] `B(rx)`; :1998 [core/labels/paths/call-prefix] `B(rx) := /${[p = rx]}xx/` SUPPORTED as run;
  :2593 [core/conditions/match-so-far] `B(rx) := /${rx}xx/`.
Command: `sec.py '(?<![\w.])date :=|<-date|\w\((\w+, *)*rx(, *\w+)*\) :=' R/subject/*.md` (a section-aware grep that
skips `history:`; my scratch gen/w/sec.py), then excluding owner quotes (his `B(rx)` examples at :932, :3721-3723,
library.md:407, library_details.md:443/905/946 are quotes: UNAFFECTED).
Expected: the 2026-12-01 naming-pass convention ("examples use `x`") was already a style rule, so `rx` in readings was
tolerated; under no-shadowing it is an error, and a reading that says "is legal" about it is false as written. No
answer moves (rename-invariant, as RENAME1203B shows for the base). Fix (the 90%): rename the two direct misses
(2243, 4198) to `ymd`; add ONE readings item at core/operators/bindings: "readings and runs dated before 2026-12-03 that
bind `date` or name a parameter `rx` are read renamed (`ymd`, `x`): no-shadowing; no answer moves". SUSPECTED beside
it: library_details.md:460 `padded(rx, n) := …` is a PROVIDED body; reading 4 ("a file is checked against its own
names") does not say whether pcrec's own library file has its own members (`rx`, `text`, `date`) in scope; if it does,
pcrec's own heads (`file.records(text, x)`, library.md:885) are the error too. Confirm by a sentence on a module's own
file scope (a question, not a fold).

### GEN-4 — the errors row gives the label-over-binding case two messages (CONFIRMED; doc (D26 message tier) but a first-match-table symptom; effort 1 clause; blast: core/diagnostics/errors, argument-default reading (1))
core.md:3739 [core/diagnostics/errors], one cell, after the fold: clause A "a label set to the name of a binding in
scope, however set (`B([A = A])`, a named group `(?<A>…)`, the binding's own body included ...) (for `B([A = A])` it says
"write B(A): the placed binding is read as A", ruled, label-rhs-binding; for a named group its message is not stated)";
clause B (new) "a name reused where it is already in scope: a binding, a parameter (a symbol, a reference) or a LABEL
over a program binding, a macro's name, a name `{*}` brings or an enclosing definition's parameter (ruled,
no-shadowing; it names the outer name and asks for a rename, the manager's reading)". A label over a program binding
or a `{*}` name is in BOTH clauses: for `(?<count>…)` under `{*}` clause A says "not stated", clause B gives a message;
for `B([A = A])` clause A says "write B(A)", clause B "names the outer name and asks for a rename". The argument-default
reading core_details.md:2105 (1) still says "no sentence or ruling gives the message for a named group or a spread
name" — now one reading does. Also default-set (core.md:3592) gives the `{*}` case a third wording ("names the brought
name and asks for a rename or a named import list"). Fix: drop "or a label" from clause B (labels are one-label-rule's
rows, already in clause A) or state the order (label-rhs-binding's message first, then the `{*}` wording, then the
generic); the general fix is GEN-7's table.

### GEN-5 — the `{*}` cost and its parked relief still count labels only (CONFIRMED; design/doc; effort 2 sentences; blast: all-symbols, default-set, parked spread-names-yield)
The cost sentences predate the ban and state its population as label settings only:
- core.md:3546-3547 [core/modules/all-symbols]: "A name a library adds later is a binding in scope under `{*}`, so it
  can break a program that used `{*}`: a label set to that name (`[range = …]`, `(?<range>…)`) becomes a compile error
  (ruled, clash-spread-names and one-label-rule: the accepted cost of `{*}`)".
- core.md:3597 [core/modules/default-set] clash-spread-names bullet: "... and a name a later release adds can SO break a
  `{*}` program" ("so" = by a label setting).
- parked.md:678-683 [parked/ideas/spread-names-yield]: "a name spread in yields to a label of its name: the label is set
  and wins"; "Today a spread name is a binding in scope ... and setting a label of its name ... is a compile error".
Under no-shadowing (his Asked: "`count := /\d+/` under `{*} := pcrec` likewise") a later release adding `items`
also breaks every program BINDING, macro name, parameter or symbol `->items`, not just a label: the larger population
(users name bindings far more often than labels). The fold changed default-set's first bullet (the binding is the
error) but left both cost sentences and the parked relief at the label-only population, so the "accepted cost" a
reader sees is understated, and spread-names-yield, the one recorded relief for the `{*}` column, no longer covers the
column it relieves. Fix: all-symbols: "a binding, parameter or label of that name (`count := …`, `[range = …]`,
`(?<range>…)`) becomes a compile error (clash-spread-names, one-label-rule, no-shadowing)"; spread-names-yield's
statement "yields to a name the program writes (a binding, a parameter, a label)" with its Today bullet citing
no-shadowing; its trigger unchanged.

### GEN-6 — same-scope reuse: no-shadowing now owns redefinition, beside call-forms' "two heads" and the "no word is reserved" reading (CONFIRMED overlap; design; effort 2 sentences; blast: call-forms, statements, errors row)
The ruling bans reuse of "a name already in scope where it is written", and core/operators/statements (core.md:3443)
says "each [binding] is in scope over the whole program, before its own line as after". So a second top-level
definition of one name is no-shadowing's error, in the SAME scope, not an inner one. Two sentences already speak of it:
(a) core.md:3369 [core/operators/bindings/call-forms] "Two heads for one name: modes: a compile error (`R(rx.digit)`,
R(x) := `/${x}/`, R(x, y) := `/${x}${y}/`: one head per name, no overloading)" — the same program is now also
no-shadowing's error ("names the outer name, asks for a rename"): two rulings, two messages, no order stated. (b) A
plain rebinding `x := /a/` then `x := /b/` was stated nowhere before (grep 'bound twice|rebind|defined twice|two
bindings': 0 hits); it is now an error only by reading no-shadowing's "in scope" as covering the same scope. The
bindings bullet's examples of the outer name ("a program binding, a macro's name, a `{*}` name, an enclosing
parameter") never show the same-scope case, and the evidence grid's rows (grid lens) should say whether it was
counted. (c) core.md:3435 [core/operators/statements] "no word is reserved (the manager's reading)": with `pcrec`
"the one predeclared name" and default-set's new "`pcrec` alike, a reading", `pcrec` may now never be bound, be a
parameter or be a label anywhere: reserved in effect. Fix: call-forms' line cites no-shadowing as the general rule and
keeps "no overloading" as its message row; one example of same-scope rebinding in the bindings bullet; statements:
"no keyword is reserved; `pcrec` can never be reused (no-shadowing)".

### GEN-7 — GENERAL FORM: the name-clash family is one rule with ~12 rows spread over 9 pieces; a declared table is its home; unlocks and a relaxation record (design; CONFIRMED as a census of the documents' sentences; effort: one table piece (~15 rows) + cites; blast: errors row, 9 pieces)
THE FAMILY AS THE DOCUMENTS NOW STATE IT (inner = the name written; outer = the name in scope; message status):
| # | member (status) | inner written | outer in scope | message | home |
|---|---|---|---|---|---|
| 1 | label-rhs-binding (ruled 12-02) | label `[A = A]` (rhs is the binding) | binding A | "write B(A): the placed binding is read as A" (RULED) | lib/builtin/pattern, argument-default |
| 2 | one-label-rule (ruled 12-03) | label, any spelling (`[x=]`, `(?<x>)`, `(?<:x>)` reading) | binding (program, macro, `{*}`) | names the binding, rename or name the imports (reading); named group "not stated" | argument-default |
| 3 | clash-spread-names (ruled 12-02) | label | `{*}` name | via row 2 | default-set |
| 4 | label-needs-mark (ruled) | label set from an UNMARKED parameter | that parameter | the mark's: "a symbol is marked `->l`" | bindings/label-needs-mark |
| 5 | one-kind-per-name (ruled 12-03) | binding (a hole's own) | label set | names the label, rename the binding (reading) | argument-default, statements, binding-list |
| 6 | no-shadowing (ruled 12-03) | binding, parameter (`->a`, `<-r`), label | program binding, macro name, `{*}` name, enclosing parameter | names the outer name, rename (reading); for `{*}`: "rename or a named import list" (reading) | bindings, default-set, label-variables |
| 7 | binding-names-own-group (ruled 12-03) | label in a binding's own body | the binding itself | names the binding, rename group or binding (reading) | lib/builtin/pattern |
| 8 | two-spreads (nested-binding-list, ruled) | a spread name | a spread name | names both sources; `_ := range` or rename | all-symbols, import |
| 9 | call-forms "one head per name" (ruled 11-23) | a macro head | a macro head, same name | "one head per name, no overloading" | call-forms |
| 10 | metadata names (reading) | user label `index`/`label` | a member's metadata field | "would hide them: a compile error", no message | core/values/metadata (core.md:2395) |
| 11 | `pcrec.label.parameter` (warning, reading) | label on a positional argument | callee's parameter name | a warning | core/operators/precedence |
| 12 | default-set/members (ruled) | a bare standard name, no `{*}` line | nothing (undeclared) | names it, suggests `{*} := pcrec` / `pcrec.NAME` | default-set/members |
| — | exempt (stated) | a label set twice; a callee's parameter / a named argument's name; own-name USE in a body (recursion, under construction) | | not reuse | bindings, label-variables |
| — | retired | bare-label-clash; `pcrec.label.hidden`; bare-name-conditions "both" rows | | no case | pattern, warnings, conditions/form |
IS THERE ONE GENERAL RULE? Yes, but not the brief's "a name is written once": labels are written many times (row "exempt":
one label, many settings). The general form the documents already carry in pieces is: "In any scope a name has ONE
MEANING: one kind, and one introduction; a binding, macro, parameter or spread name is introduced once, a label is one
label however often it is set; a name introduced inside another definition is that definition's." Rows 1-9 are its
(inner kind x outer kind) cells, row 7 is not a row but a SCOPE-EXTENT fact (a binding's own name is in scope in its
body), row 12 is its zero-outer case (no meaning at all). Row 10 is the same rule one namespace over (path members);
row 11 is the only member that is NOT a scope clash (callee names are out of scope by ruling) and rightly a warning.
ONE-OFFS beside their siblings: (i) rows 2/6/7 give three message shapes for the same cell (GEN-4); (ii) rows 8 and 9
overlap row 6 with their own messages and no first-match order (GEN-6); (iii) "in scope" is read four ways: "where it
is written" (no-shadowing), "over the whole program, before its own line as after" (statements), "inside its hole
only" (a hole's binding), "in its body for name clashes only" (binding-names-own-group) — consistent as stated, but
the LABEL's scope for row 5 ("where a label of its name is set") has no extent sentence: is `/${ x := /\w/ ; x }/ ..
[x = /\d+/]` (the hole BEFORE the setting) row 5? (seen, for grid: the root concept).
IS A DECLARED TABLE THE RIGHT HOME? Yes (the owner's standing preference for first-match row tables over dispersed
if-then sentences). One piece, say core/diagnostics/name-clash (or a table inside core/operators/bindings), columns:
inner kind | outer kind | ruling(s) that found it | message (ruled / reading) | relaxable by. First-match order settles
GEN-4 and GEN-6: 1 `[A = A]` (label-rhs message) > 8 two spreads > 9 two heads > 4 unmarked parameter > `{*}` outer
(named-import hint) > 2/7 label over binding > 5 binding over label > 6 generic. The errors row then cites the table
once instead of carrying three clauses; per-piece sentences keep only their examples.
UNLOCKS, each with its trigger:
- U1 (now; trigger met): the bindings bullet's "Examples name a parameter `x`, not `rx`" is no longer a convention but
  a consequence (`rx` is a `{*}` name): delete it or restate as "so `rx` is never a parameter".
- U2 (now): predfix150's SHADOW150 check ("every printed program binding a family name ... uses no member of that
  family through the name", core_details.md:4558) has lost its subject: its successor is a NEGATIVE sweep, no program
  line or reading in ALL SIX files binds, parameterises or labels a `{*}` name (would have caught GEN-3).
- U3 (now): parked/ideas/label-hygiene ("the macro-variable problem") loses its binding half: callee names are out of
  the caller's scope and no name is reused, so classic macro capture cannot occur for bindings; what stays parked is
  label collisions only (labels set twice stay legal). One sentence in the parked piece.
- U4 (when the table is built): row 8 (two-spreads) becomes row 6's (spread, spread) cell, and default-set's "a
  compile error, not the two-spreads error" turns into a row order instead of a sentence.
- U5 (the diagnostics/spelling step, D26 tier): one message template "`N` is already a <kind> here (<where>): rename
  <the new one>" + per-row hints (B(A), the mark, named imports, no overloading) replaces six reading-tier wordings.
- U6 (spread-names-yield's own trigger, "the first test suite that hits a spread-name clash"): its population is now
  bindings and parameters too (GEN-5); the relaxation it describes is exactly a per-column relaxation of row 6.
WHAT A LATER RELAXATION ("It's a ruling that can be relaxed") NEEDS RECORDED TODAY (none of it is; the precedent is
parked/ideas/placed-path-name's "Relaxing later changes no answer; it only makes some errors legal: the lines ..."):
- R1 the FLIP SET by row: relaxing no-shadowing alone flips only what rests on it alone — binding/parameter over a
  binding, macro name, `{*}` name or enclosing parameter, and same-scope redefinition (GEN-6 (b)); it does NOT flip
  rows 2, 3, 5, 7 (one-label-rule, clash-spread-names, one-kind-per-name, binding-names-own-group are separate rulings).
  Record per row which ruling(s) found it (the table's "relaxable by" column).
- R2 one cell is undecided under relaxation: a symbol `->a` over an outer binding `a` (`a := …`, `S(->a) := [a = /\d/]
  …`). Today it is no-shadowing's error; relaxed, is the body's `[a = …]` one-label-rule's error (a binding `a` in
  scope) or exempt by the A1 reading ("a symbol is the label its body sets, not a binding there")? Record the cell.
- R3 the renamed lines: 47 `date` to `ymd` (rename.py, RENAME1203B) plus the one new error line "A parameter reusing a
  binding" (core.md bindings); relaxation needs no revert (renames stay legal: monotone), only the error line flips.
- R4 the restored semantics: the reversed sentence ("an inner binding or parameter of any name, a provided one
  included, hides the outer one inside its scope") lives only in core_details.md:3975 (history) and the record; a
  relaxation must also decide own-name scope (binding-names-own-group says "for name clashes only"; with shadowing back,
  what the inner name MEANS at the own-name boundary is binding-own-name, under construction).
Recommendation: one parked piece parked/ideas/shadowing-relaxed (trigger: a user or pasted-helper program the ban
refuses and a rename cannot fix cheaply) carrying R1-R4, and the table piece with the "relaxable by" column.

## PROBED-AND-HELD

- Fold census, base files (core.md, library.md, parked.md), section-aware grep (skipping `history:`) for shadow, hide/hides/hidden, inner one, label.hidden, named like, naming-pass, wins, override, local name, rename, reuse, relax: every base hit read; UNAFFECTED, each for one reason: "wins"/"override" hits (core.md:21-22, 368, 1166, 1177, 1197, 2309, 2452, 2758; library.md:236, 255, 302, 319-320, 332, 342, 348, 413, 420) are option/flag/label-flow precedence, not name scope; "hide"/"hidden" hits (core.md:664, 909, 957-961; library.md:44-56 `hide(x)`, 934; parked.md:195, 366) are path visibility (walls, lists) or the macro NAMED `hide`; core.md:2395 metadata `index`/`label` "would hide them: a compile error" agrees with the ban (listed as family row 10, GEN-7); core.md:3537-3540 "named entries override `*`" is within one binding list (no reuse across statements); core.md:1570/1587 and library.md:562 (`hits` label) already the one-label-rule error; parked.md:207-210 (label-hygiene) "no hiding is left" agrees; parked.md:663-665 (namespace-node) restated by the fold, agrees; core.md:1712 "His `date` is printed `ymd`" the fold's own note; core.md:3054-3058, 3091, 3592-3596, 3739 the fold's new text (GEN-4/6 aside). AFFECTED base: core.md:3546-3547, 3597, parked.md:678-683 (GEN-5); core.md:3369, 3435 (GEN-6).
- Fold census, details files: every non-history hit on the reversed-rule phrases ("inner one", "ordinary scoping", "shadow rule", "may be shadowed", "may shadow", "stays as written"): 4556 and 4558 (default-set readings) carry the fold's REVERSED markers (the inner stale "[... no-shadowing pending]" marker on 4558 is a kept older marker, the stacking convention: held); 3940 naming-pass line marked REVERSED; 3954 marked SUPERSEDED; 3955-3959, 4013 new readings agree; 2342/1282 (no-bare-field-reference "it might shadow a binding") are his 2026-11-15 words, a quote: UNAFFECTED; 4587 default-imports' rejected option (b) "the user's definitions shadowing": a rejected-candidate line, UNAFFECTED. AFFECTED: 5 rulings lines (GEN-1), 2105 and 4813 (GEN-2).
- Printed programs (base, all three files) reusing a first-level/as-today/family/`sys` name (61 names from default-set's table + its readings list) as a binding, macro parameter or label: 2 hits, both UNAFFECTED (core.md:1587 is the `[hits = …]` error line itself; library.md:285 `atomic(X) := …` is the provided definition "in a library file"). Minimum witness: the whole printed-line population of the three base files (every line carrying WHOLE or "modes: a compile error"). Seen, for ex: none beyond these.
- Printed lines where a macro parameter reuses a binding of the same line: 2 hits, core.md:3074 (the fold's new error line: correct) and core.md:3210 (`A2(l := ->x)`, a named argument, not a binding: false positive). Printed lines where a binding's or plain parameter's body sets a label of its own name: 7 hits, all the ruled `year := /(?<year>\d{4})/` example; 2 hits `R(l, v) := /${[l = v]}xx/`, label-needs-mark's own error lines (held). Labels set over a same-named inner label (`[x = …(?<x>…)…]`): 0 printed.
- `see:`/inline cites the fold added: bindings bullet → lib/builtin/pattern (binding-names-own-group's ruling and readings live there: lands on the whole piece); default-set bullet → core/operators/bindings (no-shadowing's home: lands); errors row places column + core/operators/bindings, core/modules/default-set (both carry the rows: land); label-variables new bullet, no cite needed; parked namespace-node no cite. 5 of 5 held.
- Record-tail readings the fold restated (recursive own name not shadowing; callee names out of scope; symbol as parameter; one label set twice; library file own names): stated at core/operators/bindings and label-variables, matching the record's DISCUSSION/RULING entries (word-level quotes: for rul).
- Seen, for grid: the LABEL's scope extent for one-kind-per-name (hole binding written BEFORE the label setting) and whether the evidence grid counts SAME-scope redefinition (GEN-6 (b)).
- Seen, for rul: the record's no-shadowing ruling quotes and the "Asked" scope lines (not re-checked word for word here).
CRITIC COMPLETE
