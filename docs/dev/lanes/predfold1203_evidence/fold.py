#!/usr/bin/env python3
r"""fold.py -- lane predfold1203: the manager's readings of one-label-rule and bare-name-in-hole tested and folded,
the 2026-12-03 record entries cited at every tag they name, the sweep's outcome recorded. Run once at the cut
f6015320e, from the worktree root (it refuses a second run: every replacement must match its stated count)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import details_fold_lib as L  # noqa: E402
rep, add, T = L.rep, L.add, L.T
NGB = '2026-12-03 OWNER RULING — named-group-binding-name: no (a named group in rx text is not covered by label-rhs-binding)'
DIS = '2026-12-03 OWNER DISCUSSION — named-group-binding-name: reservations (legality depends on the spelling of the label setting)'
OLR = "2026-12-03 OWNER RULING — one-label-rule: yes (a label may not share a binding's name in scope, however it is set; named-group-binding-name reversed)"
BNH = '2026-12-03 OWNER RULING — bare-name-in-hole: agree (a bare label in a pattern-position hole is its pattern)'
EV = 'docs/dev/lanes/predfold1203_evidence/predfold1203_model.py'
HIST = '- 2026-12-03 (lane predfold1203; records "%s" and "%s"): ' % (OLR, BNH)

# ---------------- base: core.md ----------------
# the statements sentence on `pcrec.label.hidden` (reading (2) of one-label-rule: the one case left)
rep('core', "so it fires on a label written in the definition against a\n  binding of the same name, and for binding names on a library adding one under `{*} := sys.import(…)`\n  (core/modules/all-symbols) (a reading",
    "so it fires on a label written in the definition against a\n  binding of the same name whose scope does not reach the label's setting, a hole's own binding its one case\n  today (set in the binding's scope, a `{*} := sys.import(…)` name included, it is the one-label-rule compile error;\n  core/modules/all-symbols) (a reading")
# the warnings row
rep('core', "| `pcrec.label.hidden` | a label written in the definition against a binding of the same name; a binding name a library adds under `{*} := sys.import(…)` (a reading, core/operators/statements) |",
    "| `pcrec.label.hidden` | a label written in the definition against a binding of the same name whose scope does not reach the label's setting, a hole's own binding; set where the binding is in scope (a name a library adds under `{*} := sys.import(…)` included) it is the compile error instead, one-label-rule (a reading, core/operators/statements) |")
# the pattern hole and the value hole
rep('core', "- `/xxx${/foo/}yyy/` is `/xxx(?:foo)yyy/`; a quantifier after the hole applies to the whole inserted pattern.",
    "- `/xxx${/foo/}yyy/` is `/xxx(?:foo)yyy/`; a quantifier after the hole applies to the whole inserted pattern.\n- A bare label in the hole is its pattern, `/${x}/` as `x` (ruled, bare-name-in-hole: lib/builtin/pattern, the line\n  \"A bare label in a hole\").")
rep('core', "- `$y` in a hole reads the LABEL, as everywhere; PCRE's capture is `\\k<y>` in rx text.",
    "- `$y` in a hole reads the LABEL, as everywhere; PCRE's capture is `\\k<y>` in rx text. A bare label `${x}` is its\n  pattern, not its text (ruled, bare-name-in-hole: lib/builtin/pattern).")

# ---------------- base: library.md (lib/builtin/pattern) ----------------
rep('library', "A label SET to the name of a binding in scope (`[A = A]`) is a compile error before any clash (ruled, label-rhs-binding: core/labels/paths/argument-default), so the clash keeps only names entering scope from outside the definition, and own-name recursion is unchanged where no binding of the name exists (the manager's readings).",
    "A label SET to the name of a binding in scope, however set (`[A = A]`, `(?<A>…)`, `(?<:A>…)`), is a compile error before any clash (ruled, label-rhs-binding and one-label-rule: core/labels/paths/argument-default), so the clash keeps only a binding whose scope does not reach the label's setting, a hole's own binding its one case today (`[x = /\\d+/] .. \",\" .. /${ x := /\\w/ ; x }/`), and own-name recursion is unchanged where no binding of the name exists (the manager's readings).")
rep('library', "in the other hole positions (a count, a class member, an option) a bare label is a compile error naming `$x` (the manager's reading).",
    "in the other hole positions (a count, a class member, an option) a bare label is a compile error, a pattern being no value those positions take (the manager's reading); the message cannot offer `$x` there, a read being under construction in a count, not stated in a class member and the option hole's own compile error (core/holes/value/other-positions). The lines \"A bare label in a hole\", \"Its text in a hole\".")
rep('library', "The same text: WHOLE `12,345` FAILS, `12,12` HOLDS / SEARCHED `a 12,345 7,7` `7,7`@9 / FIND-ALL `1,2 3,3 45,6` [`3,3`@4] (`[x = /\\d+/] .. \",\" .. $x` is `(?<x>\\d+),\\k<x>`)\n",
    "The same text: WHOLE `12,345` FAILS, `12,12` HOLDS / SEARCHED `a 12,345 7,7` `7,7`@9 / FIND-ALL `1,2 3,3 45,6` [`3,3`@4] (`[x = /\\d+/] .. \",\" .. $x` is `(?<x>\\d+),\\k<x>`)\n"
    "A bare label in a hole: WHOLE `12,345` HOLDS, `12,12` HOLDS / SEARCHED `a 12,345 7,7` `12,345`@2 / FIND-ALL `1,2 3,3 45,6` [`1,2`@0, `3,3`@4, `45,6`@8] (`[x = /\\d+/] .. \",\" .. /${x}/` is `(?<x>\\d+),(?:\\d+)`)\n"
    "Its text in a hole: WHOLE `12,345` FAILS, `12,12` HOLDS / SEARCHED `a 12,345 7,7` `7,7`@9 / FIND-ALL `1,2 3,3 45,6` [`3,3`@4] (`[x = /\\d+/] .. \",\" .. /${$x}/` is `(?<x>\\d+),\\k<x>`)\n")

# ---------------- details: citations at every tag the record names ----------------
NGB_ITEM = '- 2026-12-03 "named-group-binding-name: no" (record: "%s"); RULED, then REVERSED the same day by one-label-rule (next item)' % NGB
OLR_ITEM = '- 2026-12-03 "one-label-rule: yes." (record: "%s"); RULED: setting a label whose name is a binding in scope is a compile error however it is set (`[x = …]`, `(?<x>…)`; `(?<:x>…)` alike, the manager\'s reading)' % OLR
DIS_ITEM = '- 2026-12-03 (class: DISCUSSION) "named-group-binding-name: I admit I have reservations about this one. It means the behavior depends on how you spell the label setting" (record: "%s"); answered by one-label-rule, ruled the same day (next item)' % DIS
BNH_ITEM = '- 2026-12-03 "bare-name-in-hole: agree. the label would be a pattern in the hole" (record: "%s"); RULED: in a pattern-position hole a bare label is its pattern (lib/builtin/pattern)' % BNH
for tag in ('core/modules/default-set', 'core/diagnostics/errors'):
    add(tag, 'rulings', NGB_ITEM); add(tag, 'rulings', OLR_ITEM)
add('core/principles/meaning-not-spelling', 'rulings', DIS_ITEM)
add('core/principles/meaning-not-spelling', 'rulings', OLR_ITEM.replace('(next item)', ''))
for tag in ('core/holes/pattern', 'core/holes/value'):
    add(tag, 'rulings', BNH_ITEM)
rep('core_details', 'slugs: argument-default binding-as-label shorthand-is-callers both-uses pair-twice-alone nested-made\n',
    'slugs: argument-default binding-as-label shorthand-is-callers both-uses pair-twice-alone nested-made named-group-binding-name one-label-rule\n')
rep('library_details', 'slugs: bare-label-pattern bare-label-clash label-rhs-binding\n', 'slugs: bare-label-pattern bare-label-clash label-rhs-binding bare-name-in-hole\n')

# ---------------- details: the readings tested (argument-default) ----------------
OLD_NGB = [l for l in T['core_details'].split('\n') if l.startswith('- (named-group-binding-name, SUPERSEDED by one-label-rule')]
OLD_OLR = [l for l in T['core_details'].split('\n') if l.startswith('- (one-label-rule, the manager\'s readings, UNTESTED')]
assert len(OLD_NGB) == 1 and len(OLD_OLR) == 1
rep('core_details', '\n' + OLD_NGB[0], ''); rep('core_details', '\n' + OLD_OLR[0], '')
add('core/labels/paths/argument-default', 'readings', OLD_NGB[0].replace('(named-group-binding-name, SUPERSEDED by one-label-rule; its readings (1)-(3) withdrawn as moot) (named-group-binding-name, the manager\'s readings, UNTESTED; for the next fold lane)',
    '[WITHDRAWN as moot: named-group-binding-name REVERSED by one-label-rule, 2026-12-03; never tested] (named-group-binding-name, the manager\'s readings)'))
add('core/labels/paths/argument-default', 'readings',
    '- (one-label-rule, the manager\'s readings; tested by lane predfold1203, %s READINGS1203, NAMEGRID1203, SWEEP1203) '
    '(1) the error names the binding and offers a rename or naming the imports — UNTESTABLE: no build, and no sentence or ruling gives the message for a named group or a spread name; the one message stated is label-rhs-binding\'s "write B(A): the placed binding is read as A" (core/diagnostics/errors); kept a reading. '
    '(2) bare-label-clash keeps a case only where a label and a binding of one name meet without the label being set in that binding\'s scope — SUPPORTED, and a case REMAINS, constructible, not printed: a hole\'s own binding, its scope the hole (core/operators/statements, `${ d := /\\d/ ; d .. "-" .. d }`; "an inner binding … hides the outer one inside its scope", core/operators/bindings), against a label set outside the hole: `[x = /\\d+/] .. "," .. /${ x := /\\w/ ; x }/` is the clash compile error (pattern position, bare-name-in-hole). The other candidates leave none: a top-level binding declared after the label (a program\'s bindings are its namespace, in scope throughout: none printed otherwise), a library binding\'s labels read from a `{*}` program (written in the library\'s definition, not the program\'s: label-reference), a body\'s parameter (in scope over the whole body, so a label the body sets of its name is the one-label-rule error). No question for the owner: the rule keeps a case. '
    '(3) the label-only group `(?<:x>…)` is covered alike — SUPPORTED by the documents\' words, no run (a compile error): "It is to rx text what `[x = A]` is to the expression level: a label, no capture" and "it is a label under every label rule" (core/labels/label-only-group), with his "however the label is set" (the asked statement of one-label-rule). '
    '(4) a name a later release adds can break a `{*}` program through a named group too — SUPPORTED by the record: clash-spread-names ("a name a later release adds can so break a `{*}` program", core/modules/default-set) with one-label-rule\'s "however the label is set"; e.g. a program `/(?<items>\\d+)/ & (items: <5)` under `{*} := pcrec` is legal today and a compile error once a release adds `items` to the first level (hand-worked). '
    'The SWEEP: no printed program of core.md, library.md or parked.md sets a label, by any spelling (`[x = …]`, `(?<x>…)`, `(?<:x>…)`, `(?P<x>…)`, `(?\'x\'…)`, a sent `->x`), named like a first-level name of core/modules/default-set\'s table or a binding of the same line: 0 hits, so no answer moves; the 4 prose sites that set such a label are ABOUT the error (argument-default\'s `(?<count>…)` and `[count = …]`, default-set\'s `[range = …]` and `(?<range>…)`), and call-prefix\'s printed `[hits = …]` line is the error itself.' % EV)
add('core/labels/paths/argument-default', 'evidence', '%s READINGS1203, NAMEGRID1203 (the grid by spelling: `[x = …]`, `(?<x>…)`, `(?<:x>…)`), SWEEP1203' % EV)
add('core/labels/paths/argument-default', 'history', HIST + 'the two readings items of the direct folds, written after the `evidence:` line, moved into `readings:`: named-group-binding-name\'s marked withdrawn as moot, one-label-rule\'s replaced by its tested verdicts; slugs named-group-binding-name and one-label-rule placed here.')

# ---------------- details: lib/builtin/pattern ----------------
rep('library_details', '- PLAN (r151 F11) a bare label in pattern position, site by site (this lane\'s drafts of the manager\'s readings, UNTESTED): in a hole `${x}` UNDECIDED',
    '- PLAN (r151 F11) a bare label in pattern position, site by site (this lane\'s drafts of the manager\'s readings, UNTESTED): in a hole `${x}` UNDECIDED [RULED 2026-12-03 by bare-name-in-hole: its pattern]')
OLD_BNH = [l for l in T['library_details'].split('\n') if l.startswith('- (bare-name-in-hole) the run:')]
assert len(OLD_BNH) == 1
rep('library_details', '\n' + OLD_BNH[0], '')
add('lib/builtin/pattern', 'readings',
    '- (bare-name-in-hole, the run told with the question) `[x = /\\d+/] .. "," .. /${x}/`, `${x}` as `(?:\\d+)` — SUPPORTED as run: printed as the line "A bare label in a hole", its contrast `${$x}` as "Its text in a hole" (python3 -I re, the regex built from the program text; %s HOLE1203), equal to the record\'s run.' % EV)
add('lib/builtin/pattern', 'readings',
    '- (bare-name-in-hole, the manager\'s reading told with the question) in the other hole positions (a count `{${x}}`, a class member, an option `(?${x})`) a bare label is a compile error naming `$x` — NOT SUPPORTED as worded, RESTATED: the compile error stands where a sentence decides it, a count hole\'s "A member that is not a count (text, a negative number) is a compile error" (core/holes/count) and an option hole\'s "several values, no value, or a value outside the set are compile errors" (core/holes/option), and a reading for a class member ("hole values are text", core/holes/class); but the message cannot offer `$x`: "A read `$y` in a count position is under construction; in a class member or a range end its meaning is not stated; in an option position it is the option hole\'s compile error" (core/holes/value/other-positions). No run (compile-time verdicts).')
add('lib/builtin/pattern', 'readings',
    '- (one-label-rule applied, this lane) the clash bullet\'s "the clash keeps only names entering scope from outside the definition" (R-4 of lane predfix151, reading (3), STATED) — NOT SUPPORTED after one-label-rule: a name entering from outside (a `{*}` spread name) is in scope where the label is set, so the setting is the error first; RESTATED: the clash keeps only a binding whose scope does not reach the setting, a hole\'s own binding (the one-label-rule readings at core/labels/paths/argument-default).')
add('lib/builtin/pattern', 'evidence', '%s HOLE1203 (python3 -I re, the lines "A bare label in a hole", "Its text in a hole"), NAMEGRID1203 (the hole as a read kind)' % EV)
add('lib/builtin/pattern', 'history', HIST + 'the hole bullet\'s other positions restated (the reading NOT SUPPORTED as worded); the clash bullet restated by one-label-rule (`(?<A>…)`, `(?<:A>…)`; a hole\'s own binding the one case left); two printed lines, "A bare label in a hole" and "Its text in a hole"; the F11 PLAN\'s hole cell marked RULED; the bare-name-in-hole item written after `evidence:` moved into `readings:` with its verdict; slug bare-name-in-hole placed.')

# ---------------- details: the other touched entries ----------------
add('core/holes/pattern', 'history', HIST.replace('records "%s" and "%s"' % (OLR, BNH), 'record "%s"' % BNH) + 'a bullet: a bare label in the hole is its pattern.')
add('core/holes/value', 'history', HIST.replace('records "%s" and "%s"' % (OLR, BNH), 'record "%s"' % BNH) + 'the `$y` bullet gains: a bare label `${x}` is its pattern, not its text.')
add('core/holes/value', 'readings', '- (bare-name-in-hole) a bare label `${x}` is its pattern, the hole a pattern hole — SUPPORTED as run (%s HOLE1203: `${x}` and `${$x}` answer differently, as `x` and `$x`).' % EV)
add('core/modules/default-set', 'history', HIST.replace('records "%s" and "%s"' % (OLR, BNH), 'records "%s" and "%s"' % (NGB, OLR)) + 'the two rulings items cited here (the direct folds restated this piece\'s clash-spread-names bullet without them).')
add('core/diagnostics/errors', 'history', HIST.replace('records "%s" and "%s"' % (OLR, BNH), 'records "%s" and "%s"' % (NGB, OLR)) + 'the two rulings items cited here (the direct folds restated the clash row without them).')
add('core/principles/meaning-not-spelling', 'history', HIST.replace('records "%s" and "%s"' % (OLR, BNH), 'records "%s" and "%s"' % (DIS, OLR)) + 'his reservation and the ruling it led to, cited here (one-label-rule applies this principle to how a label is set).')
add('core/operators/statements', 'readings', '- (one-label-rule applied, lane predfold1203) `pcrec.label.hidden` fires only where a binding\'s scope does not reach the label\'s setting, a hole\'s own binding its one case today; a label set where a binding of its name is in scope, a name a library adds under `{*} := sys.import(…)` included, is the compile error — the manager\'s reading restated (it said the warning fires "for binding names on a library adding one under `{*} := sys.import(…)`"); no run (a compile-time verdict).')
add('core/operators/statements', 'history', HIST.replace('records "%s" and "%s"' % (OLR, BNH), 'record "%s"' % OLR) + 'the `pcrec.label.hidden` sentence until then: "so it fires on a label written in the definition against a binding of the same name, and for binding names on a library adding one under `{*} := sys.import(…)` (core/modules/all-symbols)".')
add('core/diagnostics/warnings', 'readings', '- (one-label-rule applied, lane predfold1203) the row `pcrec.label.hidden`: its second case, a binding name a library adds under `{*} := sys.import(…)`, is the one-label-rule compile error where the label is set in the binding\'s scope; the warning keeps a hole\'s own binding — restated (core/operators/statements).')
add('core/diagnostics/warnings', 'history', HIST.replace('records "%s" and "%s"' % (OLR, BNH), 'record "%s"' % OLR) + 'the row `pcrec.label.hidden` until then: "a label written in the definition against a binding of the same name; a binding name a library adds under `{*} := sys.import(…)` (a reading, core/operators/statements)".')
add('core/conditions/form', 'readings', '- (one-label-rule applied, lane predfold1203, a DRAFT reading) the table\'s "both" rows (left of `:` the placement; on the value side the clash compile error) now reach only a label and a binding that meet where the binding\'s scope does not reach the label\'s setting, a hole\'s own binding; a label set where the binding is in scope is the one-label-rule compile error first, so the grid cell "both x left of `:`" (`/(?<h>\\d)x/ & (h: <5)`, h := `/z/` in scope), run as the placement by lane predfix151, is now that compile error (%s NAMEGRID1203; no printed line).' % EV)
add('core/conditions/form', 'history', HIST.replace('records "%s" and "%s"' % (OLR, BNH), 'record "%s"' % OLR) + 'a draft reading: the "both" rows after one-label-rule (no base text moved).')
L.save()
print('fold.py: done')
