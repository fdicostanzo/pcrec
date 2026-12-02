#!/usr/bin/env python3
r"""fold2.py -- lane predfix150's BASE-file edits for R-1 (point-scope RULED: confined; record "2026-12-02 OWNER RULING
— point-scope: confined (a `::` acts only within the operand it is written in)"), run once after fold.py. It replaces
the OPEN marks and the attempt-wide/global readings of fold.py (EXAMPLES-1/GENFORM-1, EXAMPLES-2/GENFORM-3) with the
ruling. Run from the worktree root: python3 -I -B <this file>
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
DP = os.path.join(ROOT, 'docs', 'design', 'predicates')
EDITS = {'core.md': [], 'parked.md': []}
def E(f, old, new): EDITS[f].append((old, new))

# ---- core/patterns/no-go-back
E('core.md',
"`A :: B` is `A .. B` with PCRE's `(*SKIP)` at the point: a rejection that backtracks across it retries no earlier choice of the attempt (a reading); a search resumes after it.\n",
"`A :: B` is `A .. B` with PCRE's `(*SKIP)` at the point, acting only within the operand it is written in: a rejection across it retries no earlier choice there; a search resumes after it.\n")
E('core.md',
"""- What it cuts (the manager's reading, run): every choice made earlier in this attempt, alternatives of an enclosing
  `|` not yet tried included, on ANY rejection that backtracks across the point, B's or a later `&` operand's or
  condition's: `"a" :: "c" | "ab"` never tries `"ab"` once `a` has passed the point (the line "A later
  alternative"; the `&` pair: core/filters/and).
- OPEN (point-scope, asked; the manager's marking): a point inside `^A` or `!^A`, inside `atomic(…)`, in a loop, or
  in a binding or argument spliced into a body. There PCRE's `(*SKIP)` acts on the enclosing attempt; the lines "In
  a loop", "Two points" and "Inside atomic" print PCRE's answer, the scope open.
- A bare `(*SKIP)` in rx text is admitted with the same meaning (core/patterns/literals); `(*COMMIT)`,""",
"""- Ruled (point-scope: confined): a point acts only within the operand it is written in, a binding's or argument's
  own pattern, a lookaround, `atomic(…)`, one pass of a loop; written directly in a sequence, on that sequence.
  Every composition (binding, hole, argument, array lift) confines its points, as PCRE confines a point in a called
  subroutine: one that fires fails its operand at this start, with no skip (the line "A binding"). An operand of
  `&` or `|` confines it too (the manager's readings: core/filters/and; the line "A later alternative").
- A bare `(*SKIP)` in rx text is admitted with the same meaning (core/patterns/literals), acting within its literal
  (a reading); `(*COMMIT)`,""")
E('core.md',
"""  `A :: B & C` is `(A :: B) & C` (the manager's reading).""",
"""  `A :: B & C` is `(A :: B) & C` (the manager's reading), the point confined to the left operand.""")
E('core.md',
"""A later alternative: WHOLE `ab` FAILS, `ac` HOLDS / SEARCHED `xab` FAILS / FIND-ALL `ab ac` [`ac`@3] (`"a" :: "c" | "ab"`; with `..` for `::`: WHOLE `ab` HOLDS, SEARCHED `xab` `ab`@1, FIND-ALL [`ab`@0, `ac`@3])
In a loop: WHOLE `aax` FAILS / SEARCHED `aax bx` FAILS / FIND-ALL `aax bx` [] (`(/\\w/ :: "")+ .. "x"`: PCRE's answer, scope open; with `..` for `::`: FIND-ALL [`aax`@0, `bx`@4])
Two points: WHOLE `abc` HOLDS, `abdc` FAILS / SEARCHED `abdc` FAILS / FIND-ALL `abdc abc` [`abc`@5] (`/\\w/ :: /\\w/ :: "c"`: PCRE's answer, scope open; with `..` for the second `::`: SEARCHED `abdc` `bdc`@1)
Inside atomic: WHOLE `abc` HOLDS, `abbc` FAILS / SEARCHED `abbc` `bbc`@1 / FIND-ALL `abbc abc` [`bbc`@1, `abc`@5] (`atomic(/\\w\\w/ :: "") .. "c"`: PCRE's answer, scope open: the point in a completed atomic part is inert; without `atomic`: SEARCHED `abbc` FAILS)
""",
"""A binding: WHOLE `abc` HOLDS / SEARCHED `xabc` `abc`@1 / FIND-ALL `abc ac` [`abc`@0, `ac`@4] (`p | /abc/`, p := `/a|ab/ :: "c"`: confined, as without the point; spliced globally WHOLE `abc` FAILS, FIND-ALL [`ac`@4])
A later alternative: WHOLE `ab` HOLDS, `ac` HOLDS / SEARCHED `xab` `ab`@1 / FIND-ALL `ab ac` [`ab`@0, `ac`@3] (`"a" :: "c" | "ab"`: the point confined to `"a" :: "c"`, as without it; spliced globally WHOLE `ab` FAILS, FIND-ALL [`ac`@3])
Two points: WHOLE `abc` HOLDS, `abdc` FAILS / SEARCHED `abdc` FAILS / FIND-ALL `abdc abc` [`abc`@5] (`/\\w/ :: /\\w/ :: "c"`: one sequence, the later point decides where the search resumes, a reading; with `..` for the second `::`: SEARCHED `abdc` `bdc`@1)
""")

# ---- core/filters/and: the qualification of fold.py withdrawn; the confined reading and the `(A :: B) & C` table
E('core.md',
"""- `&` is symmetric for whether a program holds (in WHOLE, or without a point `::` in the left operand: a rejection
  by Q crosses P's point, the manager's reading, the two lines below) and left to right for what is reported: P's
  first path with every path of Q, then P's next; so the order decides which labels and, with a lazy operand, which
  stretch are reported.""",
"""- `&` is symmetric for whether a program holds and left to right for what is reported: P's first path with every
  path of Q, then P's next; so the order decides which labels and, with a lazy operand, which stretch are reported.
- A point `::` inside an operand acts only within it (point-scope, core/patterns/no-go-back): a rejection by the other
  operand fails that start with no skip, so the symmetry holds with a point too (the manager's reading; the table).""")
E('core.md',
"""A point in the left operand: WHOLE `bb` HOLDS, `abbc` FAILS / SEARCHED `abbc` FAILS / FIND-ALL `abbc bb` [`bb`@5] (`/\\w\\w/ :: /c?/ & "bb"`: `"bb"` rejects the stretch `ab`, the rejection crosses the point and the search resumes at 2; with `..` for `::`: SEARCHED `abbc` `bb`@1)
The operands swapped: WHOLE `bb` HOLDS, `abbc` FAILS / SEARCHED `abbc` `bb`@1 / FIND-ALL `abbc bb` [`bb`@1, `bb`@5] (`"bb" & /\\w\\w/ :: /c?/`)
""",
"""| `(A :: B) & C` | WHOLE `bb` | SEARCHED `abbc` | FIND-ALL `abbc xbb` |
|---|---|---|---|
| `(/\\w\\w/ :: /c?/) & "bb"`, confined | HOLDS | `bb`@1 | [`bb`@1, `bb`@6] |
| `"bb" & (/\\w\\w/ :: /c?/)`, swapped | HOLDS | `bb`@1 | [`bb`@1, `bb`@6] |
| `/\\w\\w/ .. /c?/ & "bb"`, no point | HOLDS | `bb`@1 | [`bb`@1, `bb`@6] |
| `(/\\w\\w/ :: /c?/) & "bb"` spliced globally, not the rule | HOLDS | FAILS | [] |
""")

# ---- core/patterns/lookaround
E('core.md',
"""- In a filter operand a lookaround that can reach outside the stretch is the compile error (core/filters/operand-context).
see: core/filters/operand-context
""",
"""- In a filter operand a lookaround that can reach outside the stretch is the compile error (core/filters/operand-context).
- A point `::` inside a lookaround acts only within it (point-scope): it cuts the lookaround's own choices, never the
  outer search's, so a negative lookahead tries every inner path its points leave (the manager's reading).
see: core/filters/operand-context
""")
E('core.md',
"""WHOLE `1234` HOLDS (l = `4`, f = `1`), `4321` FAILS / SEARCHED `4321 1234` `1234`@5 (l = `4`, f = `1`) / FIND-ALL `1234 4321 77` [`1234`@0] (`/(?=\\d*(?<l>\\d)\\b)(?<f>\\d)\\d*/ & (l: > $f)`)
""",
"""WHOLE `1234` HOLDS (l = `4`, f = `1`), `4321` FAILS / SEARCHED `4321 1234` `1234`@5 (l = `4`, f = `1`) / FIND-ALL `1234 4321 77` [`1234`@0] (`/(?=\\d*(?<l>\\d)\\b)(?<f>\\d)\\d*/ & (l: > $f)`)
A point inside: WHOLE `x` HOLDS / SEARCHED `xabc` `x`@0 / FIND-ALL `xabc` [`x`@0, `a`@1, `b`@2, `c`@3] (`"x" .. ^(/a|ab/ :: "c") | /./`: confined, the lookahead fails and `/./` takes `x`; spliced globally SEARCHED `xabc` `b`@2)
""")

# ---- core/patterns/atomic
E('core.md',
"""  colon run, reserved: the manager's reading) are ideas (parked).""",
"""  colon run, reserved: the manager's reading) are ideas (parked). A point inside `atomic(…)` acts only within it
  (point-scope; the line "A point inside").""")
E('core.md',
"""A part label over an expression in an argument: WHOLE `25` FAILS, `13` HOLDS / SEARCHED `25` FAILS / FIND-ALL `25 13` [`13`@3] (`atomic([ab = ([b = /(?<l>\\d\\d)/] | [a = /(?<l>\\d)\\d/])]) & (ab.l: <20)`)
""",
"""A part label over an expression in an argument: WHOLE `25` FAILS, `13` HOLDS / SEARCHED `25` FAILS / FIND-ALL `25 13` [`13`@3] (`atomic([ab = ([b = /(?<l>\\d\\d)/] | [a = /(?<l>\\d)\\d/])]) & (ab.l: <20)`)
A point inside: WHOLE `abc` FAILS, `a` HOLDS / SEARCHED `xab` `a`@1 / FIND-ALL `ab abc` [`a`@0, `a`@3] (`atomic(/a|ab/ :: "c") | "a"`: confined, the atomic part fails and `"a"` is tried; spliced globally WHOLE `a` FAILS, FIND-ALL [])
""")

# ---- core/operators/bindings, core/holes/pattern
E('core.md',
"""- A name may be shadowed: an inner binding or parameter of any name, a provided one included, hides the outer one
  inside its scope (ordinary scoping; the documents' examples name a pattern parameter `x`, not `rx`).
""",
"""- A name may be shadowed: an inner binding or parameter of any name, a provided one included, hides the outer one
  inside its scope (ordinary scoping; the documents' examples name a pattern parameter `x`, not `rx`).
- A point `::` in a binding's body or an argument acts only within it wherever it is used (point-scope, ruled;
  core/patterns/no-go-back, the line "A binding").
""")
E('core.md',
"""- `/xxx${/foo/}yyy/` is `/xxx(?:foo)yyy/`; a quantifier after the hole applies to the whole inserted pattern.
""",
"""- `/xxx${/foo/}yyy/` is `/xxx(?:foo)yyy/`; a quantifier after the hole applies to the whole inserted pattern.
- A point `::` in the inserted pattern acts only within it (point-scope, ruled), as in a called subroutine, not in
  `(?:X)` (the manager's reading of the group form; core/patterns/no-go-back).
""")

# ---- parked/ideas/skip-fail under point-scope
E('parked.md',
"""A library name for "Y except inside X", PCRE's skip-fail idiom `X(*SKIP)(*FAIL)|Y`, written today as `X :: !^"" | Y`.
""",
"""A library name for "Y except inside X", PCRE's skip-fail idiom `X(*SKIP)(*FAIL)|Y`, written today only inside one rx literal.
""")
E('parked.md',
"""- It needs nothing new: `!^""` never matches, so every X found is skipped whole and Y is tried only outside it (the
  run: words outside quotes, the details entry). The name (`outside(X, Y)` is a placeholder) and its module are
  open; it inherits point-scope (core/patterns/no-go-back) once X or Y is an argument.
""",
"""- Inside one literal it needs nothing new: `/"[^"]*"(*SKIP)(?!)|\\w+/` finds the words outside quotes, the point
  acting within its literal, on the literal's own alternatives (the run: the details entry). The language spelling
  `X :: !^"" | Y` is NOT the idiom: the point is confined to its `|` operand (point-scope; the manager's reading),
  so Y still matches inside X at later starts. The name (`outside(X, Y)` a placeholder), its module and whether it
  is native are open.
""")

def main():
    for f, eds in EDITS.items():
        p = os.path.join(DP, f); t = open(p, encoding='utf-8').read()
        for old, new in eds:
            n = t.count(old)
            if n != 1: sys.exit('fold2.py: %s: %d matches for %r' % (f, n, old[:90]))
            t = t.replace(old, new)
        open(p, 'w', encoding='utf-8').write(t)
        print('fold2.py: %s: %d edits' % (f, len(eds)))
if __name__ == '__main__': main()
