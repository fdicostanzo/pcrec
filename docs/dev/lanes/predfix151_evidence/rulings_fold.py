#!/usr/bin/env python3
r"""rulings_fold.py -- lane predfix151: the manager's rulings file items R-1 (bare-name-conditions RULED) and R-2
(the told statement on `?:` and `$h` WITHDRAWN), folded after fold.py and details_fold.py (run once). Each
replacement must match the stated count. Run from the worktree root: python3 -I -B <this file>"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import details_fold_lib as L  # noqa: E402
T = L.T
rep, add = L.rep, L.add
RB = '2026-12-02 OWNER RULING — bare-name-conditions: agree with the table'
RQ = '2026-12-02 MANAGER — `(x: …)` vs `($x: …)`: a told statement WITHDRAWN (`?:` is legal on `$h`)'
HISB = '"bare name conditions: agree with your table. please provide an example that illustrates the difference between (x: ...) and ($x: ...)"'
HISQ = '"or is it now allowed as its a pattern not a placement?"'
P = 'docs/dev/lanes/predfix151_evidence/predfix151_model.py'
def hist(tag, items, rec, what): add(tag, 'history', '- 2026-12-02 (lane predfix151, %s; record "%s"): %s' % (items, rec, what))

# ---------------- R-1: base ----------------
rep('core', "- Left of `:` a bare name, a `$`-marked group number (`$1`, `$0`) or a label path is a label; on the value side a bare name is a binding and a label is read `$x`; in pattern position a bare label is its pattern (lib/builtin/pattern).",
    "- Left of `:` a bare name, a `$`-marked group number (`$1`, `$0`) or a label path is a label; on the value side a bare name is a binding, or a label's pattern (below), and a label's text is read `$x`; in pattern position a bare label is its pattern (lib/builtin/pattern).")
rep('core', re.search(r'- Pending bare-name-conditions \(asked\):[^\n]*\n', T['core']).group(0),
    "- Ruled (bare-name-conditions), his table: left of `:` a bare label is the PLACEMENT, the group where it is set, its text tested; a name only a binding there is a compile error; a name both is the placement; a label's own name inside `[x = …]` is its own placement, as the condition written outside (`[x = /\\d/ & (x: <5)]` as `[x = /\\d/] & (x: <5)`). On the value side a bare name only a label is its PATTERN, a binding its value, both the clash compile error, the label's own name recursion (under construction). The lines \"A label's pattern on the value side\", \"Its text on the value side\".\n")
rep('core', "### The condition form   [core/conditions/form]   ruled 2026-11-22", "### The condition form   [core/conditions/form]   ruled 2026-12-02")
rep('core', "WHOLE `10:15` HOLDS, `9:15` FAILS, `10:45` FAILS / SEARCHED `9:15 10:15` `10:15`@5 / FIND-ALL `10:15 9:15 11:20` [`10:15`@0, `11:20`@11] (`/(?<h>\\d{1,2}):(?<m>\\d\\d)/ & (h: >= 10, m: <30)`)\n",
    "WHOLE `10:15` HOLDS, `9:15` FAILS, `10:45` FAILS / SEARCHED `9:15 10:15` `10:15`@5 / FIND-ALL `10:15 9:15 11:20` [`10:15`@0, `11:20`@11] (`/(?<h>\\d{1,2}):(?<m>\\d\\d)/ & (h: >= 10, m: <30)`)\n"
    "A label's pattern on the value side: WHOLE `75` HOLDS, `88` HOLDS, `38` FAILS / SEARCHED `17 75 88` `75`@3 / FIND-ALL `75 38 66 95` [`75`@0, `66`@6, `95`@9] (`/(?<h>\\d)(?<s>[5-9])/ & (h: s)`: h's text in s's pattern, `[5-9]`)\n"
    "Its text on the value side: WHOLE `75` FAILS, `88` HOLDS, `38` FAILS / SEARCHED `17 75 88` `88`@6 / FIND-ALL `75 38 66 95` [`66`@6] (`/(?<h>\\d)(?<s>[5-9])/ & (h: $s)`: h's text equal to s's)\n")
rep('core', "(lib/builtin/pattern, the line \"Own name, the meaning to come\").\n",
    "(lib/builtin/pattern, the line \"Own name, the meaning to come\"); left of `:` inside its own setting it is its own placement, as the condition written outside (ruled, bare-name-conditions: core/conditions/form).\n")
rep('core', "in pattern position a bare label with no\n  binding of its name is `pattern(x)`, and with one the compile error (ruled, lib/builtin/pattern).",
    "in pattern position and on the value side of `:` a bare label with no\n  binding of its name is `pattern(x)`, and with one the compile error (ruled, lib/builtin/pattern; the value side: bare-name-conditions).")
rep('core', "except in pattern position a\n     label written in the definition (a part label or a named group; the manager's reading) with no binding of its name:",
    "except in pattern position and on the value side of `:` a\n     label written in the definition (a part label or a named group; the manager's reading) with no binding of its name:")
rep('core', "a bare name in pattern position both a label written in the definition",
    "a bare name in pattern position or on the value side of `:` both a label written in the definition")
rep('library', "the same text is `$x` (core/values/reads). The lines \"A bare label\", \"The\n  same text\".",
    "the same text is `$x` (core/values/reads); on the value side of `:` the same (ruled, bare-name-conditions: core/conditions/form). The lines \"A bare label\", \"The\n  same text\".")

# ---------------- R-2: base (value-left) ----------------
rep('core', "A read on the left: WHOLE `3x` HOLDS, `x` FAILS, `7x` FAILS / SEARCHED `7x 3x` `3x`@3 / FIND-ALL `3x x 7x` [`3x`@0] (`/(?<h>\\d)?x/ & ($h: <5)`, as `(h: <5)`)\n",
    "A read on the left: WHOLE `3x` HOLDS, `x` FAILS, `7x` FAILS / SEARCHED `7x 3x` `3x`@3 / FIND-ALL `3x x 7x` [`3x`@0] (`/(?<h>\\d)?x/ & ($h: <5)`, as `(h: <5)`)\n"
    "`?:` on the label: WHOLE `x` HOLDS, `3x` HOLDS, `7x` FAILS / SEARCHED `7x x 3x` `x`@1 / FIND-ALL `x 3x 7x` [`x`@0, `3x`@2, `x`@6] (`/(?<h>\\d)?x/ & (h ?: <5)`)\n"
    "`?:` on its text: WHOLE `x` HOLDS, `3x` HOLDS, `7x` FAILS / SEARCHED `7x x 3x` `x`@1 / FIND-ALL `x 3x 7x` [`x`@0, `3x`@2, `x`@6] (`/(?<h>\\d)?x/ & ($h ?: <5)`: absent, h's domain `\\d` meets `<5`)\n"
    "`:` on the label or its text: WHOLE `x` FAILS, `3x` HOLDS, `7x` FAILS / SEARCHED `7x x 3x` `3x`@5 / FIND-ALL `x 3x 7x` [`3x`@2] (`/(?<h>\\d)?x/ & (h: <5)`; `($h: <5)` alike)\n")
rep('core', "- His observation, \"it suggests $h could go there which is also new\": the `$h` form, the line below (a reading).\n",
    "- His observation, \"it suggests $h could go there which is also new\": the `$h` form, the line below (a reading).\n"
    "- `?:` on a `$` read (the manager's reading where this piece meets core/conditions/form/optional-edges, told): `($h ?: S)` answers as `(h ?: S)`, a `$` read a value whose absent part ranges over h's domain; the label form's alone: a default (`h = v`, core/conditions/defaults), a path into it, the array `@h` (the lines \"`?:` on the label\", \"`?:` on its text\").\n")

# ---------------- details ----------------
for tag, why in (('core/conditions/form', 'RULED as the corrected table, his vocabulary: left of `:` the placement (its text tested), a binding-only name an error, both the placement, the own name inside `[x = …]` its own placement; on the value side a label-only name its pattern, a binding its value, both the clash error, the own name recursion (under construction); the example he asked for printed (the lines "A label\'s pattern on the value side" and "Its text on the value side", printed)'),
                 ('lib/builtin/pattern', 'RULED: on the value side of `:` a bare name only a label is its pattern, both the clash compile error, the own name recursion (under construction); left of `:` the label is the placement (core/conditions/form)'),
                 ('core/labels/flow', 'RULED: a label\'s own name left of `:` inside its own setting is its own placement, as the condition written outside; on the value side, recursion (under construction)')):
    add(tag, 'rulings', '- 2026-12-02 %s (record: "%s"); %s' % (HISB, RB, why))
for tag, why in (('core/conditions/form/value-left', 'the manager\'s answer: yes, allowed; the told statement (only the label form tells unset from set) WITHDRAWN: `($h ?: S)` answers as `(h ?: S)`, a `$` read a value (this piece) with its absent part over h\'s domain (optional-edges); the label form\'s alone: a default, paths, `@h` (the lines "`?:` on the label" and "`?:` on its text", printed)'),
                 ('core/conditions/form/optional-edges', 'the manager\'s answer: `?:` on a `$` read is legal, as on any computed value, the absent case over the label\'s domain (stated at core/conditions/form/value-left)'),
                 ('core/conditions/defaults', 'the manager\'s answer: a default (`h = v`) stays the label form\'s alone, the labelling `=` (no line moved here)')):
    add(tag, 'rulings', '- 2026-12-02 (class: QUESTION) %s (record: "%s"); %s' % (HISQ, RQ, why))
rep('library_details', 'the value side and the own-name cells are asked as bare-name-conditions, pending', 'the value side and the own-name cells were asked as bare-name-conditions, ruled the same day (the item below)')
rep('core_details', 'marked pending bare-name-conditions in the piece', 'marked pending bare-name-conditions, then ruled the same day (the item below)')
add('core/conditions/form', 'readings', '- the bare-name grid (a bare name only a label, only a binding, both, a label\'s own name inside its setting; left of `:` and on the value side), every cell decided by bare-name-conditions — RUN (%s NAMEGRID151: the value-side lines by python3 -I re over enumerated match ends; "both" on the value side moved from the binding (with `pcrec.label.hidden`) to the clash compile error).' % P)
add('core/conditions/form/value-left', 'readings', '- `($h ?: S)` answers as `(h ?: S)` (the manager\'s reading of the ruled optional-edges with this piece) — RUN (%s OPTDOLLAR151: python3 -I re over enumerated match ends, the absent case derived as the intersection of h\'s domain `\\d` with `<5`, nonempty).' % P)
hist('core/conditions/form', 'R-1', RB, 'status date 2026-11-22 to 2026-12-02; the bullet "Pending bare-name-conditions (asked)" replaced by the ruled table; the value-side sentence (before: "on the value side a bare name is a binding and a label is read `$x`") gains a label\'s pattern; two lines')
hist('core/labels/flow', 'R-1', RB, 'the own-name bullet gains its case left of `:`')
hist('lib/builtin/pattern', 'R-1', RB, 'the bare-label-pattern bullet gains the value side of `:`')
hist('core/operators/statements', 'R-1', RB, 'the shadow sentence: "in pattern position and on the value side of `:`" (before: "in pattern position")')
hist('core/spellings/syntax-summary', 'R-1', RB, 'exception 2: "in pattern position and on the value side of `:`" (before: "in pattern position")')
hist('core/diagnostics/errors', 'R-1', RB, 'the clash row: "in pattern position or on the value side of `:`" (before: "in pattern position")')
hist('core/conditions/form/value-left', 'R-2', RQ, 'a bullet on `?:` over a `$` read and three lines (the record\'s table with the row `($h ?: <5)`)')
L.save()
print('rulings_fold.py: done')
