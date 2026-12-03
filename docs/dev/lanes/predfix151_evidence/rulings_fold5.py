#!/usr/bin/env python3
r"""rulings_fold5.py -- lane predfix151: the rulings file item R-4 (label-rhs-binding RULED: a label may not be SET
to the name of a binding in scope), folded after rulings_fold4.py and the `pcrec.names.spread` rename (run once;
R-4 was missed at first and folded last). Run from the worktree root: python3 -I -B <this file>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import details_fold_lib as L  # noqa: E402
rep, add = L.rep, L.add
RL = '2026-12-02 OWNER RULING — label-rhs-binding: a label may not be SET to the name of a binding in scope'
blk = open(os.path.join(L.ROOT, 'docs/design/plan_row_bodies/COND-FAMILY.md'), encoding='utf-8').read()
b = blk[blk.index('### ' + RL):]; b = b[:b.index('\n### ', 5)]
k = b.index('His words, verbatim:') + len('His words, verbatim:'); k = b.index('"', k) + 1
import re
HL = '"' + b[k:re.compile(r'"\.?\s+Class:').search(b, k).start()].replace('\n', ' ') + '"'
MARK = ' (contradicted pending label-rhs-binding)'
ERR = 'it says "write B(A): the placed binding is read as A"'
def hist(tag, what): add(tag, 'history', '- 2026-12-02 (lane predfix151, R-4; record "%s"): %s' % (RL, what))

# ---- core/labels/paths/argument-default ----
rep('core', "- The shorthand label is on the spot where the body places the template, as a written one would be (core/principles/label-names-spot). Written out, `B(A)` is `B([A = A])` for every body, for the read through `A.d` (his sentence; the lines \"Written out\" and \"Alone first, written out\").",
    "- The shorthand label is on the spot where the body places the template, as a written one would be (core/principles/label-names-spot). Ruled (label-rhs-binding): the shorthand reads through the PLACED BINDING under its own name, with no label set; the written-out `B([A = A])` is no longer its meaning and is a compile error, a label set to the name of a binding in scope (%s; the line \"Written out\")." % ERR)
rep('core', "through the call's label both are refused now, the written one by the place (the line \"From outside\"); written out, `[pub = B([A = A])]`, the label `A` is the caller's own name of the place's level: through the call's label `pub.p.h` reads it, by the body's name (the line \"From outside, written out\"; core/labels/rule/caller-label; core/labels/rule/gates, a level and its names).",
    "through the call's label it is refused (the line \"From outside\"); through the call's label the body's own name reads the place, `pub.p.h`, and the shorthand adds no level (the lines \"From outside, the body's path\" and \"From outside, both names\"; core/labels/rule/caller-label; core/labels/rule/gates, a level and its names).")
rep('core', "- Pending label-rhs-binding: by the letter of bare-label-clash and own-name recursion (lib/builtin/pattern), the written-out `[A = A]` is both the clash and recursion; the lines written out with it keep their answers, each marked.",
    "- With no label ever set to a binding's name, the clash rule (bare-label-clash, lib/builtin/pattern) keeps only names that enter scope from outside the definition (the manager's reading); the names `{*}` spreads are bindings (clash-spread-names, core/modules/default-set), so a label set to one is this error too. Own-name recursion is unchanged where no binding of the name exists (the manager's reading).")
W1 = "Written out: WHOLE `3xx` HOLDS, `7xx` FAILS / SEARCHED `7xx 3xx` `3xx`@4 / FIND-ALL `3xx 7xx 4xx` [`3xx`@0, `4xx`@8] (`B([A = A]) & (A.d: <5)`, A := `/(?<d>\\d)/`, B(x) := `/${x}xx/`)" + MARK
rep('core', W1, "Written out: modes: a compile error (`B([A = A]) & (A.d: <5)`, A := `/(?<d>\\d)/`, B(x) := `/${x}xx/`: a label set to `A`, the name of a binding in scope (label-rhs-binding): %s)" % ERR.split('says ')[1].strip('"').join('""'))
rep('core', "\nAlone first, written out: WHOLE `3-7` FAILS, `7-3` HOLDS / SEARCHED `7-3 3-7` `7-3`@0 / FIND-ALL `7-3 3-7 1-2 9-9` [`7-3`@0, `1-2`@8] (`B([A = A]) & (A.d: <5)`, B(x) := `/${x}-${[p = x]}/`, A := `/(?<d>\\d)/`)" + MARK, "")
OUT1 = "From outside, written out, through the call's label: modes: a compile error (`[pub = B([A = A])] & (pub.A.h: <5)`, A := `/(?<h>\\d)/`, B(x) := `/${[p = x]}xx/`: `pub.A.h`: no label `A` is reached from `pub`: through the call the place's level is named `p` (core/labels/rule/gates, a level and its names): write `pub.p.h`)" + MARK
OUT2 = "From outside, written out, the full path: WHOLE `3xx` HOLDS, `7xx` FAILS / SEARCHED `7xx 3xx` `3xx`@4 / FIND-ALL `3xx 7xx 4xx` [`3xx`@0, `4xx`@8] (`[pub = B([A = A])] & (pub.p.h: <5)`, A := `/(?<h>\\d)/`, B(x) := `/${[p = x]}xx/`)" + MARK
OUT3 = "From outside, written out, both names: modes: a compile error (`[pub = B([A = A])] & (pub.p.A.h: <5)`, A := `/(?<h>\\d)/`, B(x) := `/${[p = x]}xx/`: `pub.p.A.h`: no label `A` is reached from `pub.p`: the caller's `A` adds no level (core/labels/rule/gates, a level and its names): write `pub.p.h`)" + MARK
NEW2 = "From outside, the body's path: WHOLE `3xx` HOLDS, `7xx` FAILS / SEARCHED `7xx 3xx` `3xx`@4 / FIND-ALL `3xx 7xx 4xx` [`3xx`@0, `4xx`@8] (`[pub = B(A)] & (pub.p.h: <5)`, A := `/(?<h>\\d)/`, B(x) := `/${[p = x]}xx/`)"
NEW3 = "From outside, both names: modes: a compile error (`[pub = B(A)] & (pub.p.A.h: <5)`, A := `/(?<h>\\d)/`, B(x) := `/${[p = x]}xx/`: `pub.p.A.h`: no label `A` is reached from `pub.p`: the shorthand adds no level (core/labels/rule/gates, a level and its names): write `pub.p.h`)"
for tag in ('core/labels/paths/argument-default', 'core/labels/paths/shorthand-outside'):
    t = L.T['core']; a = t.index('[%s]' % tag); z = t.index('\n### ', a)
    pc = t[a:z]
    for o, n in ((OUT1 + '\n', ''), (OUT2, NEW2), (OUT3, NEW3)):
        assert pc.count(o) == 1, (tag, o[:50]); pc = pc.replace(o, n)
    L.T['core'] = t[:a] + pc + t[z:]
# ---- core/labels/paths/shorthand-outside ----
rep('core', "- Written out, `[pub = B([A = A])]`, the label `A` is the caller's own text, written as the whole argument: it\n  is the caller's name of the place's level (core/labels/rule/gates, a level and its names); through the call's label `pub` the path\n  passes the place's gate `p`, `pub.p.h`, like `Y.c.p.h` (core/labels/rule/caller-label; the second and third lines).",
    "- Through the call's label `pub` the path passes the place's gate `p`, `pub.p.h`, like `Y.c.p.h`, and the shorthand\n  adds no level (core/labels/rule/caller-label; core/labels/rule/gates, a level and its names; the second and third lines). The\n  written-out `[pub = B([A = A])]` is a compile error (ruled, label-rhs-binding: core/labels/paths/argument-default).")
X_OLD = "From a binding\n that uses the caller, written out: WHOLE `3xx!` HOLDS, `7xx!` FAILS / SEARCHED `7xx! 3xx!` `3xx!`@5 / FIND-ALL `3xx! 7xx! 4xx!` [`3xx!`@0, `4xx!`@10] (`X & (X.A.h: <5)`, A := `/(?<h>\\d)/`, B(x) := `/${[p = x]}xx/`, X := `[pub = B([A = A])] .. \"!\"`)" + MARK
rep('core', X_OLD, "From a binding that uses the caller, written out: WHOLE `3xx!` HOLDS, `7xx!` FAILS / SEARCHED `7xx! 3xx!` `3xx!`@5 / FIND-ALL `3xx! 7xx! 4xx!` [`3xx!`@0, `4xx!`@10] (`X & (X.A.h: <5)`, A := `/(?<h>\\d)/`, B(x) := `/${[p = x]}xx/`, X := `[pub = B([A = A])] .. \"!\"`) (a compile error under label-rhs-binding; no shorthand spelling keeps these answers: held for the manager)")
# ---- core/labels/rule/caller-label ----
rep('core', "`pub.p.h` for `[pub = B([A = A])]` (core/labels/paths/shorthand-outside)", "`pub.p.h` for `[pub = B(A)]` (core/labels/paths/shorthand-outside)")
# ---- core/labels/export table, core/labels/paths, syntax-summary ----
rep('core', "| `[=A]`, read `[A = A]` | public, under its own name (a reading; contradicted pending label-rhs-binding) |",
    "| `[=A]`, the placed binding A under its own name, no label set | public, under its own name (a reading; label-rhs-binding) |")
rep('core', "- His `[=year]` is read as `[year = year]`, the part label named for the binding it holds (a reading; a\n  placeholder spelling, core/spellings/placeholders); it is the short way to export a part under its own name\n  (`pub := [=A] .. \"!\"` gives `pub.A.h`; a reading, run as `[A = A]`; contradicted pending label-rhs-binding).",
    "- His `[=year]` is the placed binding `year` under its own name, no label set (a reading of label-rhs-binding; a\n  placeholder spelling, core/spellings/placeholders); it is the short way to export a part under its own name\n  (`pub := [=A] .. \"!\"` gives `pub.A.h`; a reading, its answers those of the run as `[A = A]` before label-rhs-binding).")
rep('core', "(his `[=year]`, read as `[year = year]`)", "(his `[=year]`, the placed binding under its own name, no label set)")
# ---- errors index (the clash row; the piece is at its 40-line cap) ----
rep('core', "and a binding in scope (it names `pattern(x)` or a rename; ruled, bare-label-clash);",
    "and a binding in scope (it names `pattern(x)` or a rename; ruled, bare-label-clash); a label set to the name of a binding in scope, `B([A = A])` (%s; ruled, label-rhs-binding);" % ERR)
rep('core', "| lib/builtin/pattern, core/labels/numbers, lib/builtin/options/names,", "| lib/builtin/pattern, core/labels/paths/argument-default, core/labels/numbers, lib/builtin/options/names,")
# ---- default-set: the R-5 bullet names the error ----
rep('core', "so setting a label of its name is a compile error (`[range = …]` under `{*} := pcrec`)", "so setting a label of its name is the label-rhs-binding compile error (`[range = …]` under `{*} := pcrec`)")
# ---- lib/builtin/pattern ----
rep('library', " Whether it reaches the right-hand side of a label slot, the written-out shorthand `[A = A]` (core/labels/paths/argument-default), is pending label-rhs-binding.",
    " A label SET to the name of a binding in scope (`[A = A]`) is a compile error before any clash (ruled, label-rhs-binding: core/labels/paths/argument-default), so the clash keeps only names entering scope from outside the definition, and own-name recursion is unchanged where no binding of the name exists (the manager's readings).")
# ---- details ----
for tag, why in (('core/labels/paths/argument-default', 'RULED (a fourth option, his proposal): setting a label whose name is a binding in scope is a compile error; the shorthand reads through the placed binding under its own name, no label set; the written-out lines respelled or dropped'),
                 ('core/labels/paths', 'RULED: `[=year]` is the placed binding under its own name, not a setting'),
                 ('lib/builtin/pattern', 'RULED: a label set to a binding\'s name is a compile error, so the clash keeps only names from outside the definition; own-name recursion unchanged where no binding of the name exists'),
                 ('core/modules/default-set', 'RULED: the error spread names meet under clash-spread-names'),
                 ('core/labels/export', 'RULED: the four-forms row `[=A]` restated as the placed binding under its own name')):
    add(tag, 'rulings', '- 2026-12-02 %s (record: "%s"); %s' % (HL, RL, why))
for tag in ('core/labels/paths/shorthand-outside', 'core/diagnostics/errors', 'core/labels/rule/caller-label', 'core/spellings/syntax-summary'):
    add(tag, 'rulings', '- 2026-12-02 %s (record: "%s"); applied here: the written-out `[A = A]` is a compile error' % (HL, RL))
add('core/labels/paths/argument-default', 'readings', '- (R-4 of lane predfix151) the manager\'s four readings of label-rhs-binding — (1) the shorthand reads through the placed binding, no label set: SUPPORTED, the lines "The caller\'s read through the shorthand" and "Alone first" re-run equal; (2) `[=A]` the placed binding under its own name: STATED (core/labels/paths, core/labels/export), not run; (3) the clash keeps only names from outside: STATED; (4) own-name recursion unchanged where no binding exists: STATED. The line "From a binding that uses the caller, written out" (`X.A.h` HOLDS) has no shorthand respelling with its answers (the shorthand is protected: "From a binding that uses the caller, the shorthand" is a compile error): HELD, reported, line kept and marked.')
hist('core/labels/paths/argument-default', 'the bullets "Written out, `B(A)` is `B([A = A])` for every body …", "… written out, `[pub = B([A = A])]`, the label `A` is the caller\'s own name of the place\'s level …" and "Pending label-rhs-binding: …" restated; the line "Written out" now the compile error; "Alone first, written out" and "From outside, written out, through the call\'s label" dropped (their shorthand respellings are the lines "Alone first" and "From outside"); "From outside, written out, the full path" and "… both names" respelled `[pub = B(A)]`, answers equal (re-run)')
hist('core/labels/paths/shorthand-outside', 'the bullet "Written out, `[pub = B([A = A])]`, the label `A` is the caller\'s own text, written as the whole argument …" restated; the lines as in argument-default (one dropped, two respelled); "From a binding that uses the caller, written out" kept, marked held (no respelling keeps its answers)')
hist('core/labels/rule/caller-label', '`[pub = B([A = A])]` respelled `[pub = B(A)]`')
hist('core/labels/export', 'the table row "`[=A]`, read `[A = A]` … (a reading; contradicted pending label-rhs-binding)" restated')
hist('core/labels/paths', 'the bullet "His `[=year]` is read as `[year = year]` … contradicted pending label-rhs-binding" restated')
hist('core/spellings/syntax-summary', '"(his `[=year]`, read as `[year = year]`)" restated')
hist('core/diagnostics/errors', 'the clash row gains the label-rhs-binding error')
hist('lib/builtin/pattern', 'the clash bullet\'s clause "Whether it reaches the right-hand side of a label slot … is pending label-rhs-binding" restated as ruled')
L.save()
print('rulings_fold5.py: done')
