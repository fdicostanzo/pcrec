#!/usr/bin/env python3
r"""fold.py -- lane predfix150's BASE-file edits (review r150 dispositions), run once at the cut 93715b1c4.

Every edit is an exact replacement that must match once; the script refuses to run twice (the first old text is
gone). Details-file edits are details_fold.py's. Run from the worktree root: python3 -I -B <this file>
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
DP = os.path.join(ROOT, 'docs', 'design', 'predicates')
EDITS = {'core.md': [], 'library.md': [], 'parked.md': []}
def E(f, old, new): EDITS[f].append((old, new))

# ---- core/patterns/no-go-back: EXAMPLES-1/GENFORM-1, EXAMPLES-2/GENFORM-3, RULING-6/GENFORM-2/4/5, RULING-7, EXAMPLES-3
E('core.md',
"`A :: B` is `A .. B` with PCRE's `(*SKIP)` at the point: once A has matched up to it, if B rejects, nothing before the point is retried; a search resumes after it.\n",
"`A :: B` is `A .. B` with PCRE's `(*SKIP)` at the point: a rejection that backtracks across it retries no earlier choice of the attempt (a reading); a search resumes after it.\n")
E('core.md',
"""  (his example below, the condition a sequence operand, core/conditions/in-sequence).
- A bare `(*SKIP)` in rx text""",
"""  (his example below, the condition a sequence operand, core/conditions/in-sequence).
- What it cuts (the manager's reading, run): every choice made earlier in this attempt, alternatives of an enclosing
  `|` not yet tried included, on ANY rejection that backtracks across the point, B's or a later `&` operand's or
  condition's: `"a" :: "c" | "ab"` never tries `"ab"` once `a` has passed the point (the line "A later
  alternative"; the `&` pair: core/filters/and).
- OPEN (point-scope, asked; the manager's marking): a point inside `^A` or `!^A`, inside `atomic(…)`, in a loop, or
  in a binding or argument spliced into a body. There PCRE's `(*SKIP)` acts on the enclosing attempt; the lines "In
  a loop", "Two points" and "Inside atomic" print PCRE's answer, the scope open.
- A bare `(*SKIP)` in rx text""")
E('core.md',
"""- It does not by itself push a program onto the VM: the search restarts at the point (the manager's reading,
  core/principles/all-dfa; not tested here).""",
"""- It does not by itself push a program onto the VM: the search restarts at the point, and within an attempt it
  cuts paths by their order, as an atomic group does (the manager's reading, core/principles/all-dfa; not tested here).""")
E('core.md',
"Without it: WHOLE `x` HOLDS / SEARCHED `a7x x` `x`@2 / FIND-ALL `a3x a7x x` [`3x`@1, `x`@6, `x`@8] (`/(?:(?<=a)(?<h>\\d))?x/ & (h ?: <5)`)\n",
"Without it: WHOLE `x` HOLDS / SEARCHED `a7x x` `x`@2 / FIND-ALL `a3x a7x x` [`3x`@1, `x`@6, `x`@8] (`/(?:(?<=a)(?<h>\\d))?x/ .. (h ?: <5)`)\n")
E('core.md',
"""Into A's choices, without it: WHOLE `abc` HOLDS / SEARCHED `xabc` `abc`@1 / FIND-ALL `abc abc` [`abc`@0, `abc`@4] (`/a|ab/ .. "c"`)
""",
"""Into A's choices, without it: WHOLE `abc` HOLDS / SEARCHED `xabc` `abc`@1 / FIND-ALL `abc abc` [`abc`@0, `abc`@4] (`/a|ab/ .. "c"`)
A later alternative: WHOLE `ab` FAILS, `ac` HOLDS / SEARCHED `xab` FAILS / FIND-ALL `ab ac` [`ac`@3] (`"a" :: "c" | "ab"`; with `..` for `::`: WHOLE `ab` HOLDS, SEARCHED `xab` `ab`@1, FIND-ALL [`ab`@0, `ac`@3])
In a loop: WHOLE `aax` FAILS / SEARCHED `aax bx` FAILS / FIND-ALL `aax bx` [] (`(/\\w/ :: "")+ .. "x"`: PCRE's answer, scope open; with `..` for `::`: FIND-ALL [`aax`@0, `bx`@4])
Two points: WHOLE `abc` HOLDS, `abdc` FAILS / SEARCHED `abdc` FAILS / FIND-ALL `abdc abc` [`abc`@5] (`/\\w/ :: /\\w/ :: "c"`: PCRE's answer, scope open; with `..` for the second `::`: SEARCHED `abdc` `bdc`@1)
Inside atomic: WHOLE `abc` HOLDS, `abbc` FAILS / SEARCHED `abbc` `bbc`@1 / FIND-ALL `abbc abc` [`bbc`@1, `abc`@5] (`atomic(/\\w\\w/ :: "") .. "c"`: PCRE's answer, scope open: the point in a completed atomic part is inert; without `atomic`: SEARCHED `abbc` FAILS)
""")

# ---- core/filters/and: EXAMPLES-2/GENFORM-3 (the symmetry sentence qualified, the pair)
E('core.md',
"""- `&` is symmetric for whether a program holds and left to right for what is reported: P's first path with every
  path of Q, then P's next; so the order decides which labels and, with a lazy operand, which stretch are reported.""",
"""- `&` is symmetric for whether a program holds (in WHOLE, or without a point `::` in the left operand: a rejection
  by Q crosses P's point, the manager's reading, the two lines below) and left to right for what is reported: P's
  first path with every path of Q, then P's next; so the order decides which labels and, with a lazy operand, which
  stretch are reported.""")
E('core.md',
"""see: core/holes/in-filter
WHOLE `1` HOLDS, `12` FAILS / SEARCHED `a12 1` `1`@1 / FIND-ALL `12 3` [`1`@0, `2`@1, `3`@3] (`/\\d+/ & /^\\d$/`)
""",
"""see: core/holes/in-filter
WHOLE `1` HOLDS, `12` FAILS / SEARCHED `a12 1` `1`@1 / FIND-ALL `12 3` [`1`@0, `2`@1, `3`@3] (`/\\d+/ & /^\\d$/`)
A point in the left operand: WHOLE `bb` HOLDS, `abbc` FAILS / SEARCHED `abbc` FAILS / FIND-ALL `abbc bb` [`bb`@5] (`/\\w\\w/ :: /c?/ & "bb"`: `"bb"` rejects the stretch `ab`, the rejection crosses the point and the search resumes at 2; with `..` for `::`: SEARCHED `abbc` `bb`@1)
The operands swapped: WHOLE `bb` HOLDS, `abbc` FAILS / SEARCHED `abbc` `bb`@1 / FIND-ALL `abbc bb` [`bb`@1, `bb`@5] (`"bb" & /\\w\\w/ :: /c?/`)
""")

# ---- core/operators/precedence: RULING-3 + GENFORM-8 (the `?::` lexing, the parenthesised spelling)
E('core.md',
"""- Tokens are read longest first, no spacing rule: `..`, `::`, `?:` are one token each; three or more dots or colons
  are a compile error (core/patterns/sequence, core/patterns/no-go-back; the manager's reading).""",
"""- Tokens are read longest first, no spacing rule: `..`, `::`, `?:` one token each; three or more dots or colons a
  compile error; `A?::B` is `A`, `?:`, `:`, `B`, an error naming `(A?) :: B` (readings; colon-lexing open).""")

# ---- core/patterns/atomic bullet 3: RULING-2
E('core.md',
"""  point and resumes after it (core/patterns/no-go-back); the other backtracking verbs and a stronger verb (a longer
  colon run, reserved) are ideas (parked).""",
"""  point and resumes after it (core/patterns/no-go-back); the other backtracking verbs and a stronger verb (a longer
  colon run, reserved: the manager's reading) are ideas (parked).""")

# ---- core/conditions/form/optional-general: GENFORM-6 (control kept), GENFORM-7 (a match is a path)
E('core.md',
"""  the values it holds in some match of the pattern, conditions excluded (core/conditions/form/optional-entry).""",
"""  the values it holds in some match of the pattern, conditions excluded (core/conditions/form/optional-entry); a
  match is a path (core/model/match): a label set only on a later path counts (the manager's reading).""")
E('core.md',
""""A `~` operand"). The domain is the definition's own, never its use site's
  (core/principles/binding-fixed).""",
""""A `~` operand"). The domain is the definition's own, never its use site's
  (core/principles/binding-fixed). The pattern's own control stays (the point `::`, atomic, possessive): only its
  conditions are removed (the manager's reading; the line "A point in the domain pattern").""")
E('core.md',
"""No text lets the label be set: WHOLE `x` FAILS, `3x` FAILS / SEARCHED `a7x x` FAILS / FIND-ALL `a3x a7x x` [] (`/\\b(?:(?<=a)(?<h>\\d))?x\\b/ & (h ?: <5)`: the domain is empty, the manager's reading; `pcrec.test.never`)
""",
"""No text lets the label be set: WHOLE `x` FAILS, `3x` FAILS / SEARCHED `a7x x` FAILS / FIND-ALL `a3x a7x x` [] (`/\\b(?:(?<=a)(?<h>\\d))?x\\b/ & (h ?: <5)`: the domain is empty, the manager's reading; `pcrec.test.never`)
A point in the domain pattern: WHOLE `x` FAILS, `11qx` FAILS / SEARCHED `11qx x` FAILS / FIND-ALL `11qx x` [] (`/(?:1|11(?<h>q))?/ :: "x" .. (h ?: "q")`: the point kept, no path sets h, the domain is empty, `pcrec.test.never`; with `..` for `::` the domain is `q`: WHOLE `x` HOLDS, `11qx` HOLDS)
""")

# ---- core/modules/default-set: predfold1202g's note (a program's own binding hides a `{*}` name)
E('core.md',
"""- `sys.eval` is used only under `sys.options.on("eval")` (lib/builtin/eval).
""",
"""- `sys.eval` is used only under `sys.options.on("eval")` (lib/builtin/eval).
- A program's own binding or parameter named like a name the line brings (`date := …`, a parameter `text`) hides
  it, by the shadow rule (the inner name wins, core/operators/bindings): legal, and not the two-spreads error;
  `pcrec.label.hidden` only where its own case applies, a label hidden (the manager's reading).
""")

# ---- core/diagnostics/errors row 1: RULING-2 marks, RULING-3 `?::`
E('core.md',
"three or more dots, `...` (it names `..`); three or more colons (reserved for a stronger verb) | core/operators/statements, core/patterns/sequence, core/patterns/no-go-back |",
"three or more dots, `...` (it names `..`; a reading); three or more colons (reserved for a stronger verb; a reading); `A?::B`, read `?:` then `:` (it names `(A?) :: B`; a reading, colon-lexing open) | core/operators/statements, core/patterns/sequence, core/patterns/no-go-back, core/operators/precedence |")

# ---- core/spellings/placeholders: RULING-2
E('core.md',
"| the SEQUENCE operator `..` (ruled, no spacing rule); it cannot begin an operand; `...` a compile error | core/patterns/sequence |",
"| the SEQUENCE operator `..` (ruled, no spacing rule); it cannot begin an operand; `...` a compile error (a reading) | core/patterns/sequence |")
E('core.md',
"a run of three or more colons reserved for a stronger verb; `(*COMMIT)`",
"a run of three or more colons reserved for a stronger verb (a reading); `(*COMMIT)`")

# ---- core/spellings/syntax-summary Patterns bullet: RULING-2
E('core.md',
"`..` the sequence (`...` a\n  compile error; no spacing rule)",
"`..` the sequence (`...` a\n  compile error, a reading; no spacing rule)")

# ---- library.md lib/builtin/enumerate displays: EXAMPLES-4 (`..` as an elision -> `…`)
E('library.md', "[`0`, `1`, .., `9`]", "[`0`, `1`, …, `9`]")
E('library.md', "[`a0`, `a1`, .., `a9`, `b0`, .., `b9`]", "[`a0`, `a1`, …, `a9`, `b0`, …, `b9`]")
E('library.md', "`enumerate(/\\d/)` is [`0`, .., `9`].", "`enumerate(/\\d/)` is [`0`, …, `9`].")

# ---- library.md lib/structural/sort: the OBSERVATION's reading (a pattern where an array is expected)
E('library.md',
"""- The array is its own type: comparing it with one value is not a silent choice of some or every.
""",
"""- The array is its own type: comparing it with one value is not a silent choice of some or every.
- A pattern given where an array is expected is the array of its TOP-LEVEL alternatives (index-by-kind, his "via its
  top level alterations"): `sort(/a|ab/, by := "length", order := "desc") :: "c"`; `/(?:a|ab)/` and `/x(?:a|ab)/`
  are arrays of one; reordering rx-text alternatives renumbers their numbered groups, so a sort over rx text reads
  its labels by name only (the manager's readings, run).
""")

# ---- parked.md parked/ideas/atomic: RULING-5, RULING-2, GENFORM-9 (the cut-scope ladder)
E('parked.md',
"### Atomic: not backtracked into once matched, and its spelling   [parked/ideas/atomic]   parked 2026-11-19\n",
"### Atomic: not backtracked into once matched, and its spelling   [parked/ideas/atomic]   parked 2026-12-02\n")
E('parked.md',
"""It returned with domain-context as a "don't go back" operator, now in the language: the no-go-back point `::`, PCRE's `(*SKIP)` (core/patterns/no-go-back), not atomic. Atomic stays here as it was; `(*COMMIT)`, `(*PRUNE)` and a stronger verb (a run of three or more colons, reserved) are parked with it.
""",
"""It returned with domain-context as a "don't go back" operator, now in the language: the no-go-back point `::`, PCRE's `(*SKIP)` (core/patterns/no-go-back), not atomic. Atomic itself is in the language (core/patterns/atomic); the other verbs stay here: `(*COMMIT)`, `(*PRUNE)`, `(*THEN)` and a stronger verb (a run of three or more colons, reserved: the manager's reading), all parked.
- THE CUT-SCOPE LADDER (critics' general form; PLAN): how much a rejection abandons, weakest first; "longer is
  stronger" leaves room for colon runs only above `::`, one colon being the condition.
| rung | abandons | the search goes on at | spelling |
|---|---|---|---|
| possessive `x++`, atomic | backtracking into the part | the same attempt, before the part | in the language |
| `(*THEN)` | the enclosing alternative | its next alternative | none (parked) |
| `(*PRUNE)` | this start | the next start | none (parked) |
| `(*SKIP)` | this start and the text before the point | the point | `::` (in the language) |
| `(*COMMIT)` | the whole search | nowhere: no match | none (parked); a colon run, reserved |
- In Perl 6 (Raku) the colons are cuts of other rungs: `::` there fails the enclosing alternation, the `(*THEN)`
  rung (parked here), while pcrec's `::` is `(*SKIP)` (SUSPECTED, from knowledge, not run). Trigger for the ladder: the owner
  asks for `(*COMMIT)` or `(*PRUNE)` (parked), `(*THEN)` or "fail this alternative"; tell him the Raku difference then.
""")
# ---- parked.md: a new piece, the skip-fail idiom (EXAMPLES-1 + GENFORM-1, PLAN)
E('parked.md',
"""- `every`'s item-form `?:` line: lib/counting/every.
modes: n/a (parked: not in the language)
""",
"""- `every`'s item-form `?:` line: lib/counting/every.
modes: n/a (parked: not in the language)

### "Y except inside X": the skip-fail idiom as a library name   [parked/ideas/skip-fail]   parked 2026-12-02
A library name for "Y except inside X", PCRE's skip-fail idiom `X(*SKIP)(*FAIL)|Y`, written today as `X :: !^"" | Y`.
Trigger: a program asking for "not inside quotes" or "not inside comments" (a reading).
Source: a critic's unlock on the no-go-back point (EXAMPLES-1 with GENFORM-1), disposed PLAN by the predicate manager (the details entry).
see: core/patterns/no-go-back core/patterns/lookaround/ahead
- It needs nothing new: `!^""` never matches, so every X found is skipped whole and Y is tried only outside it (the
  run: words outside quotes, the details entry). The name (`outside(X, Y)` is a placeholder) and its module are
  open; it inherits point-scope (core/patterns/no-go-back) once X or Y is an argument.
modes: n/a (parked: not in the language)
""")

def main():
    for f, eds in EDITS.items():
        p = os.path.join(DP, f); t = open(p, encoding='utf-8').read()
        for old, new in eds:
            n = t.count(old)
            if n != 1: sys.exit('fold.py: %s: %d matches for %r' % (f, n, old[:90]))
            t = t.replace(old, new)
        open(p, 'w', encoding='utf-8').write(t)
        print('fold.py: %s: %d edits' % (f, len(eds)))
if __name__ == '__main__': main()
