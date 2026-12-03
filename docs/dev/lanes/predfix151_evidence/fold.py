#!/usr/bin/env python3
r"""fold.py -- lane predfix151: the BASE edits for review r151's ruled dispositions (run once at the cut 36aeb4c3a,
before details_fold.py). Every replacement must match exactly the stated number of times, else the run stops
unchanged. Run from the worktree root: python3 -I -B <this file>"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
DP = os.path.join(ROOT, 'docs', 'design', 'predicates')
T = {n: open(os.path.join(DP, n + '.md'), encoding='utf-8').read() for n in ('core', 'library', 'parked')}
def rep(f, old, new, n=1):
    c = T[f].count(old)
    if c != n: sys.exit('fold.py: %s: expected %d, found %d: %r' % (f, n, c, old[:90]))
    T[f] = T[f].replace(old, new)
WRIT = 'a label written in the definition (a part label or a named group; the manager\'s reading of the ruled words)'

# ---- lib/builtin/pattern ----
rep('library', 'in pattern position a bare name that is a label of the definition, with no binding of\n  that name in scope,',
    'in pattern position a bare name that is %s, with no binding of\n  that name in scope,' % WRIT)
rep('library', '- Ruled (bare-label-clash): a bare name that is both a label of the definition and a binding in scope is a compile\n  error naming `pattern(x)` or a rename (core/diagnostics/errors).',
    '- Ruled (bare-label-clash): a bare name that is both %s and a binding in scope is a compile\n  error naming `pattern(x)` or a rename (core/diagnostics/errors). Whether it reaches the right-hand side of a label slot, the written-out shorthand `[A = A]` (core/labels/paths/argument-default), is pending label-rhs-binding.' % WRIT)
rep('library', """- A bare label is PCRE's subroutine call `(?&x)` in effect: it places the pattern, not the text, with the flags in
  force where the group is written, and a `::` inside it stays inside it (core/patterns/no-go-back). The placed copy
  sets no labels, as PCRE discards a call's captures: label the placement to read anything (the manager's reading;
  the line "Labels inside a placed copy").
""", """- A bare label shares three things with PCRE's subroutine call `(?&x)`: it places the pattern, not the text; the flags in force where the group is written come along; a `::` inside it stays inside it (core/patterns/no-go-back). Unlike PCRE's call, an explicit flag in force where it is used reaches it (the line "No flag at the group"), and two groups of one name give the union of their patterns, where PCRE's call takes the first group (the manager's reading; PCRE's runs: the details entry).
- The labels inside the placed copy come with it, behind its gate, nameless until labelled: a bare label is the one-step path, so core/labels/paths/placed-part applies (the manager's reading). A read never passes that gate and a direct setting beside it is read (core/labels/rule/gate-beside-optional), so a bare `d` reads the group's own setting (the lines "Labels inside a placed copy", "A label read beside the copy"); to read the copy's, label it, `[y = x]` and `y.d` (a reading, not run).
- A bare label nested in a group that is itself placed (`[d = /\\d/] .. [r = d .. "-" .. d] .. r`) is resolved statically, its pattern written in, never a call, so `r` stays self-contained; a cycle of labels (`[x = "a" .. y?] .. [y = "b" .. x?]`) and a bare label used before its group are recursion, "recursion: under construction", never illegal (the manager's readings).
""")
rep('library', """compile error. The line "Own name, the meaning to come".
""", """compile error. The line "Own name, the meaning to come". Its edges, for when it is built (PCRE's runs: the details entry): inside a lookbehind PCRE refuses it at compile time (`(?<x>a(?<=(?&x))?b)`, the lookbehind not limited); left recursion (`(?<x>(?&x)a|b)`) is PCRE's run-time error "nested recursion at the same subject position", for which the modes have no error channel; a binding naming itself (`A := "a" .. A? .. "b"`) is not stated (binding-own-name, to ask when recursion's meaning is built).
""")
rep('library', "d is the group's setting, never the copy's `5`)\n",
    "d is the group's setting, never the copy's `5`)\n"
    "A label read beside the copy: WHOLE `37` HOLDS, `73` FAILS / SEARCHED `73 37` `37`@3 / FIND-ALL `37 73 41` [`37`@0, `41`@6] "
    "(`[x = /(?<d>\\d)/] .. x & (d: <5)`: the bare `d` reads the group's setting, the copy's sits behind its gate; PCRE's `(?<x>(?<d>\\d))(?&x)` sets d the same)\n")

# ---- lib/builtin/export, lib/builtin/import (F5) ----
rep('library', "read through it (`lib.rx.digit`; the manager's reading, now the ruled mechanism).",
    "read through it (`lib.rx.digit`; the reading inside (a), taken with it).")
rep('library', "stays a module: `lib.rx.digit`\n  reads through it (ruled, namespace-construction: lib/builtin/export).",
    "stays a module: `lib.rx.digit`\n  reads through it (the reading inside namespace-construction (a), taken with it: lib/builtin/export).")

# ---- core/modules/map (F5) ----
rep('core', "- A member whose value is a module stays a module, so a path reads through it (`lib.rx.digit`); how a library\n  builds one: ruled, namespace-construction (lib/builtin/export).",
    "- A member whose value is a module stays a module, so a path reads through it (`lib.rx.digit`; the reading inside\n  namespace-construction (a), taken with it); how a library builds one: ruled, namespace-construction (lib/builtin/export).")

# ---- core/labels/flow (F7) ----
rep('core', "itself, recursively, never a label outside set after (lib/builtin/pattern",
    "itself, recursively, never a name outside it, with x set only after (lib/builtin/pattern")

# ---- core/modules/default-set (F2, F3) ----
rep('core', "In pattern position\n  a bare name that is a label of the definition and a binding in scope, one this line brings included, is the\n  compile error",
    "In pattern position\n  a bare name that is %s and a binding in scope, one this line brings included (a reading, pending clash-spread-names), is the\n  compile error" % WRIT)

# ---- core/modules/all-symbols (F3) ----
rep('core', "later can start a warning in a program that used `{*}` (a reading).",
    "later can start a warning, or in pattern position the clash error (core/modules/default-set; pending\n  clash-spread-names), in a program that used `{*}` (a reading).")

# ---- core/diagnostics/errors (F2, F8) ----
rep('core', "a bare name in pattern position both a label of the definition and a binding in scope (it names",
    "a bare name in pattern position both a label written in the definition (a part label or a named group; the manager's reading) and a binding in scope (it names")
rep('core', 'is one: "recursion: under construction" (lib/builtin/pattern).',
    'is one: "recursion: under construction", and so are a cycle of labels and a bare label used before its group (the manager\'s readings) (lib/builtin/pattern).')

# ---- core/spellings/syntax-summary (F2) ----
rep('core', "except in pattern position a\n     label of the definition with no binding of its name:",
    "except in pattern position a\n     label written in the definition (a part label or a named group; the manager's reading) with no binding of its name:")

# ---- core/conditions/form (pending bare-name-conditions) ----
rep('core', "- A label named twice in one condition is a compile error, `$h` and `h` alike (`($h: <5, h: >2)`: a reading).\n",
    "- Pending bare-name-conditions (asked): a bare name on the value side that is only a label, and a label's own name inside its own setting, left of `:` or on the value side (`[x = /\\d/ & (x: <5)]`). His read: \"a bare label is a placement now only in a condition left of :.\", his placement the group as labelled where it is set.\n"
    "- A label named twice in one condition is a compile error, `$h` and `h` alike (`($h: <5, h: >2)`: a reading).\n")

# ---- F1: core/labels/paths, the four-forms table, the written-out lines ----
rep('core', "(`pub := [=A] .. \"!\"` gives `pub.A.h`; a reading, run as `[A = A]`).",
    "(`pub := [=A] .. \"!\"` gives `pub.A.h`; a reading, run as `[A = A]`; contradicted pending label-rhs-binding).")
rep('core', "| `[=A]`, read `[A = A]` | public, under its own name (a reading) |",
    "| `[=A]`, read `[A = A]` | public, under its own name (a reading; contradicted pending label-rhs-binding) |")
rep('core', "- To read a placement other than the last, label the uses (core/labels/paths/binding-prefix).\n",
    "- To read a placement other than the last, label the uses (core/labels/paths/binding-prefix).\n"
    "- Pending label-rhs-binding: by the letter of bare-label-clash and own-name recursion (lib/builtin/pattern), the written-out `[A = A]` is both the clash and recursion; the lines written out with it keep their answers, each marked.\n")
MARK = ' (contradicted pending label-rhs-binding)'
def mark_lines(tag):
    m = re.search(r'^### .*\[' + re.escape(tag) + r'\].*$', T['core'], re.M)
    e = T['core'].find('\n### ', m.end()); seg = T['core'][m.start():e]
    out, n = [], 0
    for l in seg.split('\n'):
        if '[A = A]' in l and (' WHOLE ' in l or ': modes: ' in l) and not l.startswith('- '):
            l = l + MARK; n += 1
        out.append(l)
    T['core'] = T['core'][:m.start()] + '\n'.join(out) + T['core'][e:]
    return n
n = mark_lines('core/labels/paths/argument-default') + mark_lines('core/labels/paths/shorthand-outside')
if n != 9: sys.exit('fold.py: %d written-out lines marked, expected 9' % n)

# ---- parked: F12 (b), (c), (d) ----
PK = """
### Recursion as one property of a definition   [parked/ideas/recursion-kinds]   parked 2026-12-02
Recursion as one property of a definition, classed bounded (unrollable, regular) or subject-dependent (the VM's), however it is spelled: an own name, a cycle of labels, a binding naming itself.
Trigger: the first `json` member that nests.
Source: a critic's general form on the bare-label rulings, disposed PLAN by the predicate manager (the details entry).
see: lib/builtin/pattern core/diagnostics/errors
- Today every spelling is "recursion: under construction" (lib/builtin/pattern); a binding naming itself is not
  stated (binding-own-name, to ask when recursion's meaning is built).
modes: n/a (parked: not in the language)

### A namespace is one map node, however built   [parked/ideas/namespace-node]   parked 2026-12-02
A namespace as one map node however it is built (a file re-exported, a map-valued export, a literal), with its edges: two libraries' files of one name, import cycles, a library `rx` hiding pcrec's.
Trigger: the first library with two sub-namespaces sharing a helper.
Source: a critic's general form on namespace-construction, disposed PLAN by the predicate manager (the details entry).
see: core/modules/map lib/builtin/export lib/builtin/import parked/ideas/namespace-in-file
- core/modules/map's member "whose value is a module stays a module" already makes a map-valued export a one-file
  sub-namespace for pattern-valued members, partly meeting parked/ideas/namespace-in-file's trigger (the critic's
  reading, not asked).
- Unstated today: two libraries with a file of one name, an import cycle, a library binding `rx` that hides
  pcrec's `rx` without a word.
modes: n/a (parked: not in the language)

### Where the skip-in-a-literal warning fires   [parked/ideas/skip-warning-site]   parked 2026-12-02
Where `pcrec.skip.literal` fires: per literal or per use, on a library literal a user places alone, and whether a user's warning selector reaches a library's literal.
Trigger: the first library literal carrying `(*SKIP)`.
Source: a critic's reach question on rx-skip-scope, disposed PLAN by the predicate manager (the details entry).
see: core/diagnostics/warnings core/patterns/literals lib/builtin/warn
- The warning row as ruled (rx-skip-scope (a)): a literal holding a bare `(*SKIP)` placed inside a larger program
  (core/diagnostics/warnings); its site and reach are not stated.
modes: n/a (parked: not in the language)
"""
T['parked'] = T['parked'].rstrip('\n') + '\n' + PK
for n_, t in T.items():
    open(os.path.join(DP, n_ + '.md'), 'w', encoding='utf-8').write(t)
print('fold.py: done')
