#!/usr/bin/env python3
"""predfold1202d: the document edits as applied (a record; run ONCE from the worktree root on the launch tree
195549592, then add_rulings.py --apply; one hand rewrap after it: the errors piece's UNDER CONSTRUCTION bullet joined onto one line, the new `see:` line having made the piece 41 lines (L7 cap 40); not re-runnable on the delivered tree: every edit asserts it hits once)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import every1202d as EV  # noqa: E402
DP = 'docs/design/predicates/'
F = {f: open(DP + f, encoding='utf-8').read() for f in ('core.md', 'library.md', 'core_details.md', 'library_details.md')}
def sub(f, old, new):
    assert F[f].count(old) == 1, (f, old[:70], F[f].count(old)); F[f] = F[f].replace(old, new)
def after_entry(f, tag, line):
    """append `line` at the end of the details entry `tag` (before the next `## `)."""
    t = F[f]; i = t.index('\n## %s — ' % tag) + 1; j = t.find('\n## ', i)
    j = len(t.rstrip('\n')) if j < 0 else j
    seg = t[i:j].rstrip('\n'); F[f] = t[:i] + seg + '\n' + line + t[i + len(t[i:j].rstrip('\n')):]
D = '2026-12-02'
RULE = '2026-12-02 OWNER RULING — source-terms-diagnostics: agree'
CONC = '2026-12-02 OWNER — diagnostics must speak the source (concern); asked as source-terms-diagnostics'
M6 = "2026-12-02 OWNER RULING (on main's side, via M-6) — zero-count-accept: width; zero-count-lookbehind CLOSED by it"
MARK = "2026-12-02 OWNER — \"It's fine\" (the join observation); the sequence mark reopened (OPEN, no decision)"
JOIN = '2026-12-02 OWNER — lookarounds at a sequence join (observation); answered from the record'
MGR = "2026-12-02 MANAGER — predfold1202c merged; `eval` settled into `pcrec`"
CONCERN = ("In the early days of C++, particularly around template programming, the error codes produced were gibberish at "
    "best. This was because they went through so many rewrites and translations that the error it produced in the "
    "underlying language were not related to the source code that produced them visually. I do have concerns with "
    "regard to errors in the predicate language. If you were to sequence two stretches of patterns that themselves were "
    "the result of manipulations like intersection, and that sequence produced an unmatchable pattern, we would have to "
    "produce an error message that was meaningful to the source while still conveying what the error message was")
rec = ' '.join(open('docs/design/plan_row_bodies/COND-FAMILY.md', encoding='utf-8').read().split())
assert CONCERN in rec

# ---- item 1: the principle piece, its links ----
PIECE = '''### Diagnostics speak the source (the manager's name)   [core/principles/source-terms-diagnostics]   ruled 2026-12-02
Every error and warning speaks the program's source, never the lowered form: where each part came from, the parts that conflict, and the chain of operations that made them.
see: core/diagnostics/errors core/diagnostics/warnings
- His words: "source-terms-diagnostics: agree", on the principle as asked: "every error and warning speaks the
  program's SOURCE, never the lowered form", in three points.
- (1) "ORIGIN SURVIVES EVERY REWRITE: each piece of the compiled pattern keeps where it came from (the binding, the
  line, the operation that made it: intersection, sequence, hole)"; the point goes on "sent to main as a graph-form
  requirement (every node keeps its source origin through closure, intersection, minimisation)": a requirement on
  main's graph form, main's to build, not a rule of this language.
- (2) "NAME THE CONFLICTING PARTS, not the result: on a combination that cannot match, the compiler searches the
  smallest set of source parts that still cannot match together and names those", the asked sketch: "line 5: A ...
  /c/ can never match / A requires the next character to be 'b' (the (?=b) in A's first side, line 2) / /c/ begins
  with 'c' (line 5)".
- (3) "THE CHAIN OF OPERATIONS, not the compiler's steps ("A, an intersection of X (line 1) and Y (line 2),
  sequenced with B (line 4)")".
- Points 2 and 3 are a direction: "the message wording settled at build" (the asked statement's words).
- His concern behind it (the C++ template errors, a message meaningful to the source): its details entry.

'''
sub('core.md', '\n## The model   [core/model]\n', '\n' + PIECE.rstrip('\n') + '\n\n## The model   [core/model]\n')
sub('core.md', '''### Compile errors   [core/diagnostics/errors]   reading 2026-11-27
A program whose meaning is refused is a compile error, and no setting disables one; what is only probably a mistake is a warning instead (core/diagnostics/warnings).
needs: core/values/functions core/operators/statements core/modules/conflicts
''', '''### Compile errors   [core/diagnostics/errors]   reading 2026-11-27
A program whose meaning is refused is a compile error, and no setting disables one; what is only probably a mistake is a warning instead (core/diagnostics/warnings).
needs: core/values/functions core/operators/statements core/modules/conflicts
see: core/principles/source-terms-diagnostics
''')
sub('core.md', 'see: lib/builtin/warn lib/builtin/options parked/ideas/warning-rows parked/ideas/severity-table\n',
    'see: lib/builtin/warn lib/builtin/options parked/ideas/warning-rows parked/ideas/severity-table core/principles/source-terms-diagnostics\n')
ENTRY = '''## core/principles/source-terms-diagnostics — Diagnostics speak the source
slugs: source-terms-diagnostics
rulings:
- %s (class: DISCUSSION, a concern) "%s" (record: "%s")
rejected:
readings:
- point 1 is a requirement on main's graph form, not a rule of this language: main's block (P-79 in docs/dev/pred/to_main.md, [GRAPH-FORM]), sent as "every node keeps its source origin through closure, intersection, minimisation" — SUPPORTED by the record (the ruled statement says "sent to main as a graph-form requirement"); the manager's brief names it main's block.
- points 2 and 3 are a direction, the message wording settled at build — SUPPORTED by the record (the asked statement's own words).
- the existing diagnostic pieces checked against it (report only, no meaning moved): lane predfold1202d's report, section WHAT MOVED, lists each whose stated trigger or message is in lowered terms.
evidence: docs/dev/lanes/predfold1202d_evidence/ predfold1202d_model.py PRINCIPLE1202D.
history:
- %s (lane predfold1202d): a new principle piece, the ruling folded; core/diagnostics/errors and core/diagnostics/warnings point at it with `see:` (decided before it, so not `by:`, the r141 C13 precedent).
''' % (D, CONCERN, CONC, D)
sub('core_details.md', '\n## core/model/match — What a match is\n', '\n' + ENTRY + '\n## core/model/match — What a match is\n')
for tag in ('core/diagnostics/errors', 'core/diagnostics/warnings'):
    after_entry('core_details.md', tag, '- %s (lane predfold1202d; record "%s"): `see: core/principles/source-terms-diagnostics` added; no row, cell or status moved.' % (D, RULE))

# ---- item 2: `eval` into `pcrec` ----
sub('library.md', '`pcrec.assert`, `pcrec.json` as `rx` (settled by the manager from default-imports (a)); `eval` its own module\n(lib/builtin/eval); ',
    '`pcrec.assert`, `pcrec.json` as `rx` (settled by the manager from default-imports (a)); `pcrec.eval` the same\n(lib/builtin/eval, settled by the manager from the same ruling); ')
sub('library.md', 'an opaque filter, effectively a callout, that only a named module would provide.\nmodule: eval\n',
    'an opaque filter, effectively a callout, that only the explicit module `pcrec.eval` would provide.\nmodule: pcrec.eval\n')
sub('library.md', 'only as the explicit module `eval`, with a\n  budget, never by default.',
    'only as the explicit module `pcrec.eval` (`eval`\n  under `{*} := pcrec`), with a budget, never by default.')
sub('core.md', '`pcrec.rx`, told under default-imports, and `pcrec.math`, `pcrec.assert`, `pcrec.json` likewise, settled by the\n  manager;',
    '`pcrec.rx`, told under default-imports, and `pcrec.math`, `pcrec.assert`, `pcrec.json`, `pcrec.eval` likewise, settled by the\n  manager;')
sub('core.md', '(`pcrec.math.add`, `math.add` under the line; settled by the manager from default-imports (a)).\n',
    '(`pcrec.math.add`, `math.add` under the line; settled by the manager from default-imports (a)). So does `eval`\n  (`pcrec.eval`, settled by the manager the same way).\n')
after_entry('library_details.md', 'lib/builtin/eval', '- %s (lane predfold1202c\'s successor predfold1202d): `module: eval` became `module: pcrec.eval`; the statement\'s "a named module" and the bullet\'s "the explicit module `eval`" now name `pcrec.eval` (one module tree, `pcrec` the only predeclared name, as `rx`, `math`, `assert`, `json` did; SETTLED by the manager from default-imports (a), record "%s"); the opt-in it names is unchanged; no printed answer moved.' % (D, MGR))
after_entry('core_details.md', 'core/modules/default-set', '- %s (lane predfold1202d): `eval` lives in `pcrec` as `math`, `assert`, `json` do (`pcrec.eval`), the SETTLED item folded (record "%s"); no printed program names `eval`.' % (D, MGR))
after_entry('core_details.md', 'core/operators/statements', '- %s (lane predfold1202d): `pcrec.eval` named with `pcrec.math`, `pcrec.assert`, `pcrec.json` (record "%s").' % (D, MGR))

# ---- item 3: every's item form with `?:` (run: every1202d.py; EVERY1202D re-runs it) ----
rx = EV.item_rx(EV.SHAPES[0], EV.SETS[0][1]); got = EV.modes_line(rx, *EV.SUBJ)
assert got == EV.ref_line(EV.SHAPES[0], EV.SETS[0][1], *EV.SUBJ)
LINE = 'The item form, `?:`: %s (`/(?:(?<d>\\d)?${(d ?: "7")},)+/`)' % got
sub('library.md', '- Through a part used alone, `every(@n.d, S)` is a compile error, as `some`\'s (array-gate; core/labels/rule/one-path).\n',
    '- Through a part used alone, `every(@n.d, S)` is a compile error, as `some`\'s (array-gate; core/labels/rule/one-path).\n'
    '- With `?:` the item form answers as `every` wherever d\'s domain meets S (the line "The item form, `?:`"): a\n'
    '  pass that sets nothing holds it. Where the domain meets S nowhere the item never holds (`pcrec.test.never`), and
  `every` still holds where no pass sets d.\n')
sub('library.md', '(`/(?:(?<d>\\d)${(d: "7")},)*x/`)\n', '(`/(?:(?<d>\\d)${(d: "7")},)*x/`)\n' + LINE + '\n')
after_entry('library_details.md', 'lib/counting/every', '- %s (lane predfold1202d; review docs/dev/reviews/2026-12-02-r142-predfold1202b.md GENFORM-7, "Also a line in `every`\'s piece on its item-form `?:` equivalence", QUEUED by record "%s"): a bullet and the line "The item form, `?:`"; run (predfold1202d_model.py EVERY1202D): the item form `${(d ?: S)}` through libpcre2 against `every` by its definition, every string to length 6 on `7`, `1`, `,`, `x`, four loop shapes: S = `"7"` and `<5` 0 differing; S = `"x"` (the domain meets it nowhere) differs where a pass sets nothing.' % (D, MGR))

# ---- item 4: history lines only ----
after_entry('core_details.md', 'core/holes/count', '- %s (lane predfold1202d; record "%s"): history only, no sentence moves. Main\'s ruling: inside a lookbehind a `{0}` section vanishes before the bounded check (accepted by width, beyond PCRE2). A count hole filled with 0 gives the text of a written 0 (`x{0}`, the line "The count value zero"), so a variable 0 and a written 0 behave alike (his stated concern met); zero-count-lookbehind is closed by it with no rule of ours.' % (D, M6))
after_entry('core_details.md', 'core/principles/meaning-not-spelling', '- %s (lane predfold1202d; record "%s"): cited (the entry tags this piece); history only: the manager\'s lean to meaning, withdrawn on his concern, is not needed: a filled 0 is a written 0 (core/holes/count).' % (D, M6))
after_entry('core_details.md', 'core/patterns/sequence', '- %s (lane predfold1202d): history only, no meaning moves. Record "%s": the join answer accepted (no change; record "%s"); the sequence mark reopened (OPEN, no decision): one character wanted, `...` stays in force until he decides; the slug sequence-mark is an owner question left.' % (D, MARK, JOIN))

for f, t in F.items(): open(DP + f, 'w', encoding='utf-8').write(t)
print('applied; the every line:', LINE)
