#!/usr/bin/env python3
"""fold.py -- lane predfold1202h: the base-file edits (core.md, library.md, parked.md), run ONCE at the cut c66447a16.

Each edit is an exact replacement that must match once; run from the worktree root: python3 -I -B <this file>.
The late 2026-12-02 rulings: rx-skip-scope (a); bare-label-pattern; bare-label-clash; the manager's readings
("bare labels are effectively subroutine calls", (1) and (3); (2) superseded); own-name recursion (under
construction); namespace-construction; review r150 RULING-9 (the label's domain).
"""
import os
ROOT = os.getcwd()
DP = os.path.join(ROOT, 'docs/design/predicates')
T = {n: open(os.path.join(DP, n + '.md'), encoding='utf-8').read() for n in ('core', 'library', 'parked')}

def rep(n, old, new):
    c = T[n].count(old)
    assert c == 1, (n, c, old[:90])
    T[n] = T[n].replace(old, new, 1)

def head(n, tag, old_date, new_date='2026-12-02'):
    import re
    m = [l for l in T[n].split('\n') if l.startswith('### ') and ('[%s]' % tag) in l]
    assert len(m) == 1 and m[0].endswith(old_date), (tag, m)
    rep(n, m[0] + '\n', m[0][:-len(old_date)] + new_date + '\n')

L = '`/"[^"]*"(*SKIP)(?!)|\\w+/`'
# ---- 1. rx-skip-scope (a): literals, no-go-back, the warning row ----
rep('core', """  written in rx text, the same meaning (core/patterns/no-go-back).
see: core/holes/insert core/holes/no-hole
WHOLE `a b` HOLDS, `ab` FAILS / SEARCHED `xa b` `a b`@1 / FIND-ALL `c a b ab` [`c`@0, `a b`@2] (`/a b|c/`)
The ampersand is text: WHOLE `x&y` HOLDS, `ab` FAILS / SEARCHED `1 ab&cd x&y` `ab&cd`@2 / FIND-ALL `1 ab&cd x&y` [`ab&cd`@2, `x&y`@8] (`/[a-z]+&[a-z]+/`)
""", """  written in rx text, the same meaning (core/patterns/no-go-back). Ruled (rx-skip-scope): it is PCRE's own inside
  its literal and confined at the literal's edge; a literal holding one placed inside a larger program draws the
  warning "the skip in this literal stops at its edge" (`pcrec.skip.literal`, core/diagnostics/warnings). The lines
  "Rx text" spell the fail `(?!)`, PCRE's `(*FAIL)`, which a larger program refuses (the subset above).
see: core/holes/insert core/holes/no-hole
WHOLE `a b` HOLDS, `ab` FAILS / SEARCHED `xa b` `a b`@1 / FIND-ALL `c a b ab` [`c`@0, `a b`@2] (`/a b|c/`)
The ampersand is text: WHOLE `x&y` HOLDS, `ab` FAILS / SEARCHED `1 ab&cd x&y` `ab&cd`@2 / FIND-ALL `1 ab&cd x&y` [`ab&cd`@2, `x&y`@8] (`/[a-z]+&[a-z]+/`)
Rx text, the literal alone: WHOLE `hello` HOLDS / SEARCHED `"hi" x` `x`@5 / FIND-ALL `say "hello world" now` [`say`@0, `now`@18] (`L`, L := %s: PCRE's own skip-fail idiom)
Rx text, an operand: WHOLE `hello` HOLDS / SEARCHED `"hi" x` `hi`@1 / FIND-ALL `say "hello world" now` [`say`@0, `hello`@5, `world`@11, `now`@18] (`L | "zz"`, L := %s: confined at L's edge, with the warning; unconfined, rx-skip-scope's option (b), spliced globally: WHOLE `hello` HOLDS, SEARCHED `"hi" x` `x`@5, FIND-ALL [`say`@0, `now`@18])
""" % (L, L))
rep('core', """- A bare `(*SKIP)` in rx text is admitted with the same meaning (core/patterns/literals), acting within its literal:
  inside it PCRE's own, the literal's whole pattern its scope, its own `|` not confining it; the literal, an operand,
  confines it at its edge (the manager's reading; rx-skip-scope open). So `/"[^"]*"(*SKIP)(*FAIL)|\\w+/` alone,
  FIND-ALL `say "hello world" now` [`say`@0, `now`@18]; `/"[^"]*"(*SKIP)(?!)|\\w+/ | "x"` finds every word.
  `(*COMMIT)`, `(*PRUNE)` and the rest stay parked (parked/ideas/atomic).
""", """- Ruled (rx-skip-scope): a bare `(*SKIP)` in rx text has the same meaning (core/patterns/literals): PCRE's own
  inside its literal, the literal's whole pattern its scope, its own `|` not confining it; confined at the
  literal's edge, with the warning `pcrec.skip.literal` where the literal is placed inside a larger program (the
  lines "Rx text", core/patterns/literals). `(*COMMIT)`, `(*PRUNE)` and the rest stay parked (parked/ideas/atomic).
""")
head('core', 'core/diagnostics/warnings', '2026-11-22')
rep('core', """| `pcrec.class.join` | `[^${c}]` with two or more different values: it points at `[^${join(c)}]` | a reading (core/holes/negated-class) |
""", """| `pcrec.class.join` | `[^${c}]` with two or more different values: it points at `[^${join(c)}]` | a reading (core/holes/negated-class) |
| `pcrec.skip.literal` | a literal holding a bare `(*SKIP)` placed inside a larger program: "the skip in this literal stops at its edge" | rx-skip-scope (core/patterns/literals) |
""")
rep('parked', "program: as an operand it is confined at its edge (core/patterns/no-go-back; rx-skip-scope open).",
    "program: as an operand it is confined at its edge (core/patterns/no-go-back; ruled, rx-skip-scope).")

# ---- 2. bare-label-pattern + bare-label-clash; 3. own-name recursion; 4. the manager's readings ----
head('library', 'lib/builtin/pattern', '2026-12-01')
rep('library', "`pattern(x)` is the static pattern of the group the label x names, inserted where it is used; it reads no match, so it is a compile-time value.\n",
    "`pattern(x)` is the static pattern of the group the label x names, inserted where it is used; a bare label in pattern position means it; it reads no match: a compile-time value.\n")
rep('library', """- For a part label `[x = A]` (no group in rx text) the pattern is A's (a reading).
- It stands out of the first build (the draft's reading).
""", """- For a part label `[x = A]` (no group in rx text) the pattern is A's (a reading).
- Ruled (bare-label-pattern): in pattern position a bare name that is a label of the definition, with no binding of
  that name in scope, is `pattern(x)`; the same text is `$x` (core/values/reads). The lines "A bare label", "The
  same text".
- Ruled (bare-label-clash): a bare name that is both a label of the definition and a binding in scope is a compile
  error naming `pattern(x)` or a rename (core/diagnostics/errors).
- A bare label is PCRE's subroutine call `(?&x)` in effect: it places the pattern, not the text, with the flags in
  force where the group is written, and a `::` inside it stays inside it (core/patterns/no-go-back). The placed copy
  sets no labels, as PCRE discards a call's captures: label the placement to read anything (the manager's reading;
  the line "Labels inside a placed copy").
- Ruled, UNDER CONSTRUCTION (own-name recursion): inside `[x = …x…]` the inner bare `x` is x itself, recursively
  (PCRE's `(?<x>…(?&x)…)`); for now the diagnostic "recursion: under construction", never "illegal"
  (core/diagnostics/under-construction). The clash rule applies unchanged: a binding x in scope as well is the
  compile error. The line "Own name, the meaning to come".
- It stands out of the first build (the draft's reading).
""")
rep('library', """Under another flag: WHOLE `ab,AB` HOLDS, `AB,ab` HOLDS, `ab,ac` FAILS / SEARCHED `x ab,AB` `ab,AB`@2 / FIND-ALL `ab,AB AB,Ab` [`ab,AB`@0, `AB,Ab`@6] (`/(?i)(?<x>ab),(?-i)${pattern(x)}/`)
""", """Under another flag: WHOLE `ab,AB` HOLDS, `AB,ab` HOLDS, `ab,ac` FAILS / SEARCHED `x ab,AB` `ab,AB`@2 / FIND-ALL `ab,AB AB,Ab` [`ab,AB`@0, `AB,Ab`@6] (`/(?i)(?<x>ab),(?-i)${pattern(x)}/`)
A bare label: WHOLE `12,345` HOLDS, `12,12` HOLDS / SEARCHED `a 12,345 7,7` `12,345`@2 / FIND-ALL `1,2 3,3 45,6` [`1,2`@0, `3,3`@4, `45,6`@8] (`[x = /\\d+/] .. "," .. x` is `(?<x>\\d+),(?:\\d+)`)
The same text: WHOLE `12,345` FAILS, `12,12` HOLDS / SEARCHED `a 12,345 7,7` `7,7`@9 / FIND-ALL `1,2 3,3 45,6` [`3,3`@4] (`[x = /\\d+/] .. "," .. $x` is `(?<x>\\d+),\\k<x>`)
Labels inside a placed copy: WHOLE `12,345` HOLDS (d = `2`) / SEARCHED `x12,345` `12,345`@1 (d = `2`) / FIND-ALL `12,345 7,8` [`12,345`@0, `7,8`@7] (`/(?<x>(?<d>\\d)+),/ .. x` is `(?<x>(?<d>\\d)+),(?&x)`: d is the group's setting, never the copy's `5`)
Own name, the meaning to come (under construction): WHOLE `aabb` HOLDS, `aab` FAILS / SEARCHED `xaaabbb` `aaabbb`@1 / FIND-ALL `ab aabb aab` [`ab`@0, `aabb`@3, `ab`@9] (`[x = "a" .. x? .. "b"]` is `(?<x>a(?&x)?b)`; today the diagnostic "recursion: under construction")
""")
head('core', 'core/values/reads', '2026-11-23')
rep('core', """- PCRE's capture (its value for the name: core/labels/labels-vs-captures) is `\\k<y>` inside rx text; where a `$` reads, the form
  that reads the capture is still to be spelled (core/spellings/placeholders).
""", """- PCRE's capture (its value for the name: core/labels/labels-vs-captures) is `\\k<y>` inside rx text; where a `$` reads, the form
  that reads the capture is still to be spelled (core/spellings/placeholders).
- In pattern position `$x` is the label's text and a bare label `x` its pattern (ruled, bare-label-pattern:
  lib/builtin/pattern; the line "The same text" there).
""")
head('core', 'core/labels/backreferences', '2026-11-18')
rep('core', """- Under `(?J)` the backreference reads PCRE's first set group of the name.
""", """- Under `(?J)` the backreference reads PCRE's first set group of the name.
- Outside rx text the same text is `$x`, and a bare label `x` places its pattern instead (ruled, bare-label-pattern:
  core/values/reads, lib/builtin/pattern).
""")
rep('core', """  it, by the shadow rule (the inner name wins, core/operators/bindings): legal, and not the two-spreads error;
  `pcrec.label.hidden` only where its own case applies, a label hidden (the manager's reading).
""", """  it, by the shadow rule (the inner name wins, core/operators/bindings): legal, and not the two-spreads error;
  `pcrec.label.hidden` only where its own case applies, a label hidden (the manager's reading). In pattern position
  a bare name that is a label of the definition and a binding in scope, one this line brings included, is the
  compile error naming `pattern(x)` or a rename (ruled, bare-label-clash: lib/builtin/pattern).
""")
rep('core', """| `pattern($x)` (it names `pattern(x)`); a bare numeral""",
    """| `pattern($x)` (it names `pattern(x)`); a bare name in pattern position both a label of the definition and a binding in scope (it names `pattern(x)` or a rename; ruled, bare-label-clash); a bare numeral""")
rep('core', """- UNDER CONSTRUCTION is a class of its own: the meaning is defined, the build is not there (core/diagnostics/under-construction).
""", """- UNDER CONSTRUCTION is a class of its own: the meaning is defined, the build is not there (core/diagnostics/under-construction); a label's own name inside its definition, `[x = …x…]`, is one: "recursion: under construction" (lib/builtin/pattern).
""")
rep('core', """  draws a warning (`pcrec.label.hidden`), and `$x` still reaches the label. Since label-reference only the labels a
""", """  draws a warning (`pcrec.label.hidden`), and `$x` still reaches the label; in pattern position a bare label with no
  binding of its name is `pattern(x)`, and with one the compile error (ruled, lib/builtin/pattern). Since label-reference only the labels a
""")
rep('core', """     symbol or reference argument its callee's head declares) and a BINDING elsewhere (core/conditions/form,
     core/operators/bindings/reference; the slot list, the manager's).
""", """     symbol or reference argument its callee's head declares) and a BINDING elsewhere, except in pattern position a
     label of the definition with no binding of its name: `pattern(x)` (ruled, lib/builtin/pattern) (core/conditions/form, core/operators/bindings/reference; the slot list, the manager's).
""")
rep('core', "- Left of `:` a bare name, a `$`-marked group number (`$1`, `$0`) or a label path is a label; on the value side a bare name is a binding and a label is read `$x`.\n",
    "- Left of `:` a bare name, a `$`-marked group number (`$1`, `$0`) or a label path is a label; on the value side a bare name is a binding and a label is read `$x`; in pattern position a bare label is its pattern (lib/builtin/pattern).\n")
rep('core', """  In a rule sentence a lone capital (`P`, `X`) stands for a pattern written in place (a reading).
With its source:""", """  In a rule sentence a lone capital (`P`, `X`) stands for a pattern written in place (a reading).
- Such a bare name in pattern position places the label's pattern, `pattern(x)` (ruled, bare-label-pattern:
  lib/builtin/pattern).
With its source:""")
head('core', 'core/labels/flow', '2026-11-27')
rep('core', """- The exception (ruled): what a separately defined piece reads INSIDE itself is its own settings only
""", """- A label's own name inside its definition (ruled, under construction): in `[x = …x…]` the inner bare `x` is x
  itself, recursively, never a label outside set after (lib/builtin/pattern, the line "Own name, the meaning to come").
- The exception (ruled): what a separately defined piece reads INSIDE itself is its own settings only
""")

# ---- 5. namespace-construction ----
head('library', 'lib/builtin/export', '2026-12-01')
rep('library', """see: core/modules/export lib/builtin/options/names
module: pcrec.sys
defined: native (a compile-time effect on the file's names)
""", """see: core/modules/export lib/builtin/options/names parked/ideas/namespace-in-file
module: pcrec.sys
defined: native (a compile-time effect on the file's names)
""")
rep('library', """- A compile-time effect: a call standing alone as a statement (core/operators/statements).
modes: n/a (a selection over the file's names; no matching involved)
""", """- A compile-time effect: a call standing alone as a statement (core/operators/statements).
- Ruled (namespace-construction (a)): a sub-namespace is a file of its own, imported and re-exported,
  `rx := sys.import("rx"); sys.export("rx")`; an exported binding whose value is a module stays a module and paths
  read through it (`lib.rx.digit`; the manager's reading, now the ruled mechanism). An inline namespace literal and
  export into a namespace are parked (parked/ideas/namespace-in-file).
modes: n/a (a selection over the file's names; no matching involved)
""")
head('library', 'lib/builtin/import', '2026-11-19')
rep('library', """- A loaded library's definitions that cannot be formed are compile errors, used or not (core/operators/statements);
""", """- A member whose value is a module, a file the library imported and re-exported, stays a module: `lib.rx.digit`
  reads through it (ruled, namespace-construction: lib/builtin/export).
- A loaded library's definitions that cannot be formed are compile errors, used or not (core/operators/statements);
""")
head('core', 'core/modules/map', '2026-12-01')
rep('core', """- An infinite key is under construction (core/diagnostics/under-construction).
""", """- An infinite key is under construction (core/diagnostics/under-construction).
- A member whose value is a module stays a module, so a path reads through it (`lib.rx.digit`); how a library
  builds one: ruled, namespace-construction (lib/builtin/export).
""")
rep('parked', """- Its shape (a search mode, a function or a filter), its name and its module are open.
modes: n/a (parked: not in the language)
""", """- Its shape (a search mode, a function or a filter), its name and its module are open.
modes: n/a (parked: not in the language)

### A sub-namespace written in one file   [parked/ideas/namespace-in-file]   parked 2026-12-02
A library building a sub-namespace inside one file, by an inline namespace literal or by exporting into a namespace; today a sub-namespace is a file of its own, re-exported.
Trigger: the first library that wants a sub-namespace in one file.
Source: namespace-construction, its options (b) and (c), parked by his ruling (the details entry).
see: lib/builtin/export lib/builtin/import core/modules/map
- (b) an inline namespace literal, `rx := { digit := /\\d/; repeat(x, min) := … }`: `{}` in a third role, the `_`
  privacy and sibling rules inside. His lean, for when the trigger fires: "probably (b) later".
- (c) export into a namespace: `sys.export("digit", into := "rx")`.
- No match answer moves under (a), (b) or (c) (as asked).
modes: n/a (parked: not in the language)
""")

# ---- 6. review r150 RULING-9 (a DOC nit) ----
rep('core', "  Ruled (domain-context): a match with any surrounding text, never the stretch alone, so a lookaround reaching outside\n",
    "  Ruled (domain-context): the label's domain is taken over a match with any surrounding text, never the stretch alone, so a lookaround reaching outside\n")

for n, t in T.items():
    open(os.path.join(DP, n + '.md'), 'w', encoding='utf-8').write(t)
print('fold.py: base edits applied')
