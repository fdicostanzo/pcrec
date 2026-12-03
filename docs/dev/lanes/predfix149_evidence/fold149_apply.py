#!/usr/bin/env python3
"""fold149_apply.py -- lane predfix149: review r149's ruled dispositions applied to the predicate documents, and the
three record entries in range cited at their tags. A RECORD of the edits as applied (each asserts it hit once): not
re-runnable on the delivered tree. Run once from the worktree root: python3 -I -B <this file>."""
import re
DP = 'docs/design/predicates/'
T = {f: open(DP + f, encoding='utf-8').read() for f in ('core.md', 'library.md', 'parked.md', 'core_details.md', 'library_details.md', 'parked_details.md')}
def sub(f, old, new):
    assert T[f].count(old) == 1, (f, T[f].count(old), old[:80])
    T[f] = T[f].replace(old, new)

MGR = '2026-12-02 MANAGER — review r149 (predfold1202d + predfix148): dispositions ruled'
PROP = '2026-12-02 OWNER PROPOSALS — namespaces as sets of bindings; a bare label as pattern(label); sub-namespaces under pcrec'
DISC = '2026-12-02 OWNER DISCUSSION — nested namespaces; a path as a pattern value'
REV = 'review docs/dev/reviews/2026-12-02-r149-predfold1202d.md'
HIST = '- 2026-12-02 (lane predfix149, %s %%s; the predicate manager\'s dispositions, record "%s"): ' % (REV, MGR)

# ---------------- core.md ----------------
# RULING-2: the two statements in domain words
sub('core.md', 'The optional entry is the general case: `?:` says that absent parts may be any value their group could match, on a label',
    'The optional entry is the general case: `?:` says that absent parts may be any value of their domain, on a label')
sub('core.md', '`?:` is legal on a joint left part and on a computed value: their absent parts may be any value their groups could match, the absent case',
    '`?:` is legal on a joint left part and on a computed value: their absent parts may be any value of their domains, the absent case')
sub('core.md', '- "Any value their group could match" is the label\'s DOMAIN, ruled (absent-domain): the values it holds in some\n  match of the pattern',
    '- "Any value their group could match" (the general form as first put) is the label\'s DOMAIN, ruled (absent-domain):\n  the values it holds in some match of the pattern')
# GENFORM-4 (FIX-NOW) + EXAMPLES-1 (DOC)
sub('core.md', '''- The pattern is the FINAL pattern of the definition holding the condition: every `&` pattern operand, `~` and
  lookaround applied, conditions excluded (the manager's reading, told to him, from his "applying a lookaround over
  a pattern to get the final pattern. ultimately, thats what the intersection operation is"). So a second `&`
  operand or a `~` narrows the domain as a lookaround does, and each answers as the plain spelling
  `/(?:(?<h>[5-9]))?x/` (the lines "A second `&` operand", "A `~` operand"). The domain is the definition's own,
  never its use site's (core/principles/binding-fixed).''',
'''- The pattern is the DOMAIN PATTERN: the final pattern of the definition holding the condition (core/model/modes'
  sense, conditions included) with its conditions removed, every `&` pattern operand, `~` and lookaround applied
  (the manager's reading, told to him, from his "applying a lookaround over a pattern to get the final pattern.
  ultimately, thats what the intersection operation is"). So a second `&` operand or a `~` narrows the domain as a
  lookaround does, and each of the two lines answers as the plain spelling `/(?:(?<h>[5-9]))?x/` (the lines "A
  second `&` operand", "A `~` operand"). The domain is the definition's own, never its use site's
  (core/principles/binding-fixed).''')
sub('core.md', ': h holds `5` to `9` in the final pattern; `pcrec.test.never`)', ': h holds `5` to `9` in the domain pattern; `pcrec.test.never`)')
# RULING-1 (FIX-NOW): the identity at core/conditions/defaults
sub('core.md', r'''- `?:` is shorthand for a default inside the set: `(h ?: <5)` answers as `(h = "0": <5)`, any value of h's domain in
  the set serving (core/conditions/form/optional-general; the domain: core/conditions/form/optional-entry).''',
r'''- `?:` is shorthand for a default inside the set: `(h ?: S)` answers as `(h = v: S)`, v any value of h's domain in S
  (`"0"` for `<5` on `/(?<h>\d)?x/`); with none it never holds (core/conditions/form/optional-general; the domain:
  core/conditions/form/optional-entry).''')
# RULING-4 (DOC)
sub('core.md', '''  requirement (every node keeps its source origin through closure, intersection, minimisation)": a requirement on
  main's graph form, main's to build, not a rule of this language.''',
'''  requirement (every node keeps its source origin through closure, intersection, minimisation)". The manager's
  reading: KEEPING the origin is main's to build, a requirement on its graph form; NAMING the origin in a message is
  this principle's.''')
# GENFORM-6: the hole bullet points at the general sentence
sub('core.md', '''  never hold beside its neighbour draws the can-never-match warning where the compiler can decide it (the manager's
  reading: the warning names pieces known at compile time; core/diagnostics/warnings).''',
'''  never hold beside its neighbour draws the can-never-match warning where the compiler can decide it (the manager's
  reading: the warning names pieces known at compile time; the general rule: core/diagnostics/warnings).''')
# GENFORM-2 (DOC): one vocabulary (a combination of the count holes' values; a copy is what one combination makes)
sub('core.md', '| a count (a quantifier bound) | core/holes/count | one copy of the literal per combination | every copy removed (a reading) |',
    '| a count (a quantifier bound) | core/holes/count | one copy of the literal per combination | no combination: the literal never matches (a reading) |')
sub('core.md', 'several values make one copy of the literal per combination, first hole slowest, an illegal copy removed whole.',
    'several values make one copy of the literal per combination, first hole slowest, the copy of an illegal combination removed whole.')
sub('core.md', 'In a count position zero values remove every copy: that literal never matches, with the can-never-match warning.',
    'In a count position zero values leave no combination: that literal never matches, with the can-never-match warning naming the empty hole.')
sub('core.md', 'a hole of zero values or all members removed (pattern, class, range end)',
    'a hole of zero values or all members removed (pattern, count, class, range end)')
# GENFORM-3 + GENFORM-10 (DOC) and GENFORM-6 (DOC): warnings
sub('core.md', '''  fire draws `pcrec.warn.unused` (the manager's reading, lib/builtin/options/names); `warn.error(…)` makes
  the selected warnings errors.
''', '''  fire draws `pcrec.warn.unused` (the manager's reading, lib/builtin/options/names); `warn.error(…)` makes
  the selected warnings errors.
- Every row's text follows core/principles/source-terms-diagnostics: it names the written parts that cause it and,
  where the cause is a narrowing (an `&` operand, a `~`, a lookaround, a `label:` set), the narrowing part (the
  manager's reading; the wording at build).
- A warning on a compile-time fact fires where the compiler decides the fact; one it cannot decide is not given, so a
  stronger compiler adds firings and never changes an answer (the manager's reading; the precedent: the refusal by
  ability, core/conditions/form/optional-edges). Under `warn.error` acceptance then depends on the compiler's reach,
  and `pcrec.warn.unused` fires by it too (the manager's reading, told to him).
''')
sub('core.md', 'one that can never fail; at any polarity |',
    'one that can never fail; at any polarity; it names the parts that fix the outcome, a narrowing part included (an `&` operand, a `~`, a loop\'s re-setting) |')
# GENFORM-3 (DOC) in errors; the piece is at its 40-line cap, so its last bullet is joined onto one line
sub('core.md', '''- Four candidates whose only ground was "probably a mistake" are warnings: an empty search, a test that can never
  pass, a nullable hit argument, the `$x & S` form.''',
'''- Every row's text follows core/principles/source-terms-diagnostics: it names the written parts and the operations that made them, never the lowered form (the manager's reading; the wording at build).
- Four candidates whose only ground was "probably a mistake" are warnings: an empty search, a test that can never pass, a nullable hit argument, the `$x & S` form.''')
# EVAL-1 (i)-(iii) (DOC)
sub('core.md', '`options.on("vm")` until the VM unit lands (it says the unit is required); `options.on("eval")` likewise until its unit | lib/builtin/pattern, core/labels/numbers, lib/builtin/options/names, lib/builtin/options/restrictions |',
    '`options.on("vm")` until the VM unit lands (it says the unit is required); `options.on("eval")` until its unit lands, the same text (the manager\'s reading) | lib/builtin/pattern, core/labels/numbers, lib/builtin/options/names, lib/builtin/options/restrictions, lib/builtin/eval |')

# ---------------- library.md ----------------
sub('library.md', '`eval(…)`, an rx built at match time from a text, is an idea on record: an opaque filter, effectively a callout, that only the explicit module `pcrec.eval` would provide.',
    '`eval(…)`, an rx built at match time from a text, is an idea on record: an opaque filter, effectively a callout, usable only under the switch `options.on("eval")`.')
sub('library.md', '''- The output would stop being self-contained (it links a pcrec runtime): only as the explicit module `pcrec.eval`, with
  a budget, never by default. The name comes with `{*} := pcrec`; USING it needs `options.on("eval")`, as the `vm`
  switch does: "on" is accepted only once its unit lands, until then a compile error naming the option (the
  manager's reading).''',
'''- The output would stop being self-contained (it links a pcrec runtime): with a budget, never by default. The name
  comes with `{*} := pcrec`; USING it needs `options.on("eval")`, as the `vm` switch does: "on" is accepted only once
  its unit lands, until then the compile error saying the unit is required, `vm`'s text (the manager's reading).''')

# ---------------- parked.md ----------------
sub('parked.md', '''- UNLOCK: per-part D inside `math.*`. TRIGGER: the first refusal by ability a real program meets
  (core/conditions/form/optional-edges' compile error asking for an explicit default); that refusal's remedy, how an
  explicit default is written inside a computed value, is not yet stated (queued for the spellings pass).''',
'''- UNLOCK: per-part D inside `math.*`. TRIGGER: the spellings pass stating how an explicit default is written inside
  a computed value (queued), the remedy core/conditions/form/optional-edges' refusal by ability asks for; until then
  that refusal's remedy, how an explicit default is written inside a computed value, is not yet stated.''')
sub('parked.md', '''- UNLOCK: one compile-time "values of an expression" analysis serving `?:` and the four warnings on one fact:
  `pcrec.test.never`, `pcrec.test.always`, `pcrec.match.never` (a `label:` set alternative meeting no value) and
  `pcrec.default.unused` (generalised, a reading: a default or `?:` on a left part that can never be absent). TRIGGER: the first of them
  built. Its block: label-domain (docs/dev/pred/building_blocks.md).''',
'''- UNLOCK: one compile-time "values of an expression" analysis whose result per label is a pair (presence, domain):
  whether it can be absent where read, and its values. The domain serves `?:`, `pcrec.test.never`,
  `pcrec.test.always` and `pcrec.match.never` (a `label:` set alternative meeting no value); the presence serves
  `pcrec.default.unused` (generalised, a reading: a default or `?:` on a left part that can never be absent) and
  `pcrec.label.unset` (a set never holds absence: core/principles/no-absence). TRIGGER: the first of them built. Its
  block: label-domain (docs/dev/pred/building_blocks.md).''')
sub('parked.md', 'TRIGGER: default-set\'s own, or the first `!` over a joint or a computed value.',
    'TRIGGER: default-set\'s own, or the first `!` identity a joint or a computed value needs (a rewrite, a printed\n  equivalence) that the per-presence case split cannot state.')

# ---------------- details: readings restated ----------------
sub('core_details.md', '- `(h ?: <5)` = `(h = "0": <5)` — SUPPORTED (docs/dev/lanes/predfold1202b_evidence/predfold1202b_model.py OPTIONAL1202B; the line "The default inside the set").',
    '- `(h ?: <5)` = `(h = "0": <5)` on a pattern whose domain holds `0` (`/(?<h>\\d)?x/`) — SUPPORTED (docs/dev/lanes/predfold1202b_evidence/predfold1202b_model.py OPTIONAL1202B; the line "The default inside the set"; on a domain without `0` they part: docs/dev/lanes/predfix148_evidence/predfix148_model.py IDENT148; docs/dev/lanes/predfix149_evidence/predfix149_model.py IDENT149).')
sub('core_details.md', '- every copy removed: that literal never matches, with the can-never-match warning (the manager\'s) — UNTESTED (warning).',
    '- every combination illegal: that literal never matches, with the can-never-match warning naming its count holes and their values (the manager\'s) — UNTESTED (warning).')
sub('core_details.md', '- `match.never` (an inserted pattern\'s edge that can never hold; a product with every copy removed)',
    '- `match.never` (an inserted pattern\'s edge that can never hold; a literal whose count holes\' every combination is illegal)')
sub('core_details.md', '- point 1 is a requirement on main\'s graph form, not a rule of this language: main\'s block (P-79',
    '- point 1, the manager\'s reading: KEEPING the origin is a requirement on main\'s graph form, main\'s block (P-79')
sub('core_details.md', ' — SUPPORTED by the record (the ruled statement says "sent to main as a graph-form requirement"); the manager\'s brief names it main\'s block.',
    ' — SUPPORTED by the record (the ruled statement says "sent to main as a graph-form requirement"); the manager\'s brief names it main\'s block. NAMING the origin in a message stays this principle\'s (review r149 RULING-4; before: "not a rule of this language").')
WALK = '''- the diagnostic pieces walked against it (lane predfold1202d's check, review r149 GENFORM-3's walk; each restated or pending):
- `pcrec.match.never`'s count cause, core/holes/count, core/holes/zero-values/count and core/holes/insert's count cell, in the words of the count holes' combinations — restated (lanes predfix148, predfix149).
- `pcrec.case.fixed`, `pcrec.search.empty`, `pcrec.anchor.whole` — restated (lane predfix148).
- `pcrec.test.never` where the fixed outcome comes from a narrowing (a second `&` operand, a `~`, a loop's re-setting), and every warning row — restated (lane predfix149: the general sentence in core/diagnostics/warnings and the row's own clause).
- every errors row — restated (lane predfix149: the general sentence in core/diagnostics/errors; each row already names a written form).
- core/holes/resolve's compile error, a side that "has no automaton ... cannot be formed into one pattern" (the line "A side that is not regular, under an explicit `i`") — pending: wording at build (the source fact: a text written twice, unbounded).
- lib/counting/count's refusal "where it would cost more states than the budget allows" — pending: wording at build (it already names the `exactly` / `at_least` / `at_most` form; the budget has no source unit).
- "an infinite or over-budget rx" (lib/builtin/enumerate, core/values/functions) and core/conditions/form/optional-edges' "cannot decide the absent case within the budget" — pending: wording at build.'''
sub('core_details.md', '- the existing diagnostic pieces checked against it (report only, no meaning moved): lane predfold1202d\'s report, section WHAT MOVED, lists each whose stated trigger or message is in lowered terms.', WALK)
sub('library_details.md', 'an IDEA; only as an explicit MODULE ("requires module \'eval\'" otherwise) with a BUDGET;',
    'an IDEA; with a BUDGET;')
sub('library_details.md', 'USING it needs `options.on("eval")`, as the `vm` switch does, "on" a compile error naming the option until its unit lands;',
    'USING it needs `options.on("eval")`, as the `vm` switch does, "on" the compile error saying the unit is required, `vm`\'s text, until its unit lands;')

# ---------------- details: a field item appended to an entry ----------------
FIELDS = ('slugs', 'rulings', 'rejected', 'readings', 'evidence', 'history')
def add(f, tag, fld, item):
    t = T[f]; m = re.search(r'^## ' + re.escape(tag) + ' — .*$', t, re.M); assert m, tag
    e = t.find('\n## ', m.end()); e = len(t) if e < 0 else e
    seg = t[m.start():e]
    k = seg.find('\n%s:' % fld); assert k >= 0, (tag, fld)
    nxt = [x for x in (seg.find('\n%s:' % g, k + 1) for g in FIELDS[FIELDS.index(fld) + 1:]) if x > k]
    end = min(nxt) if nxt else len(seg.rstrip('\n'))
    seg = seg[:end].rstrip('\n') + '\n' + item + seg[end:]
    T[f] = t[:m.start()] + seg + t[e:]

P_Q = {1: '1. not sure we covered this but namespace is a set of bindings.',
       2: '2. somehow, a namespace binding can refer to other bindings.',
       3: '3. if a binding ever refers to a pattern label, then it refers to that pattern label as if pattern(label) had been written around it.',
       4: '4.  for eval and maybe others, we could stick them into sub namespaces like how rx is in its own namespace. i feel that eval is too controversial to have be a first level pcrec symbol. first level bindings from pcrec should be pretty commonly used. not sure what qualifies. even import and options might be in a sub binding like sys. i don\'t want to over organize but am concerned that the default from {*} := pcrec will take in too much'}
def prop(n, note): return '- 2026-12-02 (class: PROPOSALS, none a ruling) "%s" (record: "%s"); %s' % (P_Q[n], PROP, note)
D_Q = {1: '1. a namespace binding can refer to other namespaces. so pcrec.rx.random is pcrec namespace refering to rx namespace refering to random binding. i don\'t know the details on how that is constructed. labels are grouped by patterns. bindings are provided by exporting them. i\'m not sure how the rx namespace is created specifically. do they all have to be in the same file? probably. alternatively you can export into another namespace. idk.',
       2: '2. the point was that (illustrative:) Y := pcrec.isodate.year only works when Y produces a pattern- not a label to a placement which pcrec.isodate.year would not be'}
def disc(n, note): return '- 2026-12-02 (class: DISCUSSION) "%s" (record: "%s"); %s' % (D_Q[n], DISC, note)
NOMEANING = 'cited, no meaning moved'
add('core_details.md', 'core/modules/map', 'rulings', prop(1, 'the manager\'s check: mostly stated (a module is a map; a program a namespace of effects and bindings); "set" against the map\'s written order the one difference; %s.' % NOMEANING))
add('core_details.md', 'core/modules/map', 'rulings', disc(1, 'the manager\'s answer: a GAP, no spelling writes a namespace of macros inline in one file (a map literal\'s entries are labelled values, not bindings); queued as namespace-construction (not asked); %s.' % NOMEANING))
add('core_details.md', 'core/principles/namespace-at-reference', 'rulings', prop(2, 'the manager\'s check: stated by this principle (a member\'s body resolves where it is written); %s.' % NOMEANING))
add('core_details.md', 'core/modules/names', 'rulings', prop(3, 'the manager\'s check: NEW; today a bare name outside a label slot is a binding and a name only a label there is a compile error (`pattern(x)` is written explicitly, lib/builtin/pattern); queued as bare-label-pattern (not asked); %s.' % NOMEANING))
for tag in ('core/modules/default-set', 'core/modules/default-set/members'):
    add('core_details.md', tag, 'rulings', prop(4, 'the manager\'s check: NEW, a first-level criterion for `pcrec` and sub-namespaces (`eval` kept out of `{*}`\'s reach); queued as pcrec-first-level (not asked); %s.' % NOMEANING))
add('library_details.md', 'lib/builtin/eval', 'rulings', prop(4, 'queued as pcrec-first-level (not asked); the switch\'s home and scope (review r149 EVAL-1 (ii), (iv)) HELD behind it; %s.' % NOMEANING))
add('library_details.md', 'lib/builtin/pattern', 'rulings', prop(3, 'the manager\'s run of what it would give: `/(?<x>\\d+),/ ... x` = `(?:(?<x>\\d+),)(?:\\d+)`; today `pattern(x)` is written explicitly; queued as bare-label-pattern (not asked); %s.' % NOMEANING))
add('library_details.md', 'lib/builtin/pattern', 'rulings', disc(2, 'the manager\'s answer: ruled already by part-of-argument (core/labels/paths/placed-part); the case left is a BARE label inside one definition (bare-label-pattern); %s.' % NOMEANING))
add('core_details.md', 'core/labels/paths/placed-part', 'rulings', disc(2, 'the manager\'s answer: already ruled here (part-of-argument): `Y := isodate.year` gives Y the part\'s pattern, a fresh placement, never a reference into isodate\'s placement; %s.' % NOMEANING))
for tag in ('lib/builtin/import', 'lib/builtin/export'):
    add('library_details.md', tag, 'rulings', disc(1, 'the manager\'s answer: a sub-namespace can be a file bound and re-exported (the manager\'s reading, tested in lib/builtin/export\'s readings); inline construction queued as namespace-construction (not asked); %s.' % NOMEANING))
add('library_details.md', 'lib/builtin/export', 'readings',
    '- a sub-namespace as a file bound and re-exported, "`rx := import("rx")` then `export(rx)`" (the manager\'s reading, record "%s") — SUPPORTED in the spelling `export("rx")`: lib/builtin/import binds a file\'s exports as a map to a name, this piece exports a binding by its name, and `.` reaches a member\'s field (core/modules/map; `pcrec.rx.digit`, core/modules/default-set); NOT SUPPORTED as written: a selector is a set of NAMES, and a bare `rx` there is the bound map, as a pattern the alternation of its members (core/modules/map), so it selects the names its members\' patterns match, not `rx` (lane predfix149; no matching involved).' % DISC)
MGR_ITEMS = {
    ('core_details.md', 'core/conditions/defaults'): 'the identity qualified as at core/conditions/form/optional-entry (RULING-1, FIX-NOW)',
    ('core_details.md', 'core/conditions/form/optional-general'): 'the domain\'s pattern named apart, "the domain pattern", "final pattern" keeping core/model/modes\' sense (GENFORM-4, FIX-NOW); the statement in domain words (RULING-2); "each of the two lines" (EXAMPLES-1)',
    ('core_details.md', 'core/diagnostics/warnings'): 'a general sentence: a compile-time fact\'s warning fires where the compiler decides the fact, a stronger compiler adds firings and never changes answers, and under `warn.error` acceptance then depends on the compiler\'s reach (the manager\'s reading, TOLD; GENFORM-6); the source-terms sentence (GENFORM-3)',
    ('library_details.md', 'lib/builtin/eval'): 'one refusal text, `vm`\'s; "explicit module" dropped (EVAL-1 (i)-(iii)); eval\'s option home and scope HELD behind pcrec-first-level (EVAL-1 (ii), (iv))'}
for (f, tag), what in MGR_ITEMS.items():
    add(f, tag, 'rulings', '- 2026-12-02 (class: MANAGER, no owner words) review r149\'s dispositions ruled, all as proposed: %s (record: "%s")' % (what, MGR))

# ---------------- details: history ----------------
H = {
 ('core_details.md', 'core/conditions/defaults'): ('RULING-1', 'the shorthand bullet qualified by the domain, as at core/conditions/form/optional-entry (before: "`(h ?: <5)` answers as `(h = "0": <5)`, any value of h\'s domain in the set serving"; sibling statements by grep: 7 lines name `h = "0"`, 2 restated here, the rest already qualified, a printed line on `/(?<h>\\d)?x/`, or history). No printed line moves.'),
 ('core_details.md', 'core/conditions/form/optional-general'): ('RULING-1, RULING-2, GENFORM-4, EXAMPLES-1', 'the statement says "any value of their domain" (before: "any value their group could match", the rejected wording on a scan); the domain\'s pattern named "the domain pattern", the final pattern with its conditions removed (before: "the FINAL pattern of the definition ... conditions excluded", colliding with core/model/modes\' final pattern, conditions included); "each of the two lines answers as the plain spelling" (before: "each answers as", read as general: an operand narrowing a sibling group leaves h\'s domain whole); the printed line "A second `&` operand" says "in the domain pattern" (before: "in the final pattern"; its answers unchanged); the readings item on the `"0"` identity scoped to a domain holding `0`.'),
 ('core_details.md', 'core/conditions/form/optional-edges'): ('RULING-2', 'the statement says "any value of their domains" (before: "any value their groups could match"). No printed line moves.'),
 ('core_details.md', 'core/principles/source-terms-diagnostics'): ('RULING-4, GENFORM-3, GENFORM-10', 'point (1) marked the manager\'s reading: keeping the origin main\'s to build, naming it this principle\'s (before: "a requirement on main\'s graph form, main\'s to build, not a rule of this language"); the walk of the diagnostic pieces moved here from lane predfold1202d\'s report as readings, each restated or pending (before: a pointer to that report).'),
 ('core_details.md', 'core/diagnostics/errors'): ('GENFORM-3, EVAL-1', 'a general sentence: every row\'s text follows core/principles/source-terms-diagnostics (the last bullet joined onto one line to keep the piece at its 40-line cap); the `eval` clause marked the manager\'s reading, "the same text" as `vm`\'s, its piece lib/builtin/eval added (before: "`options.on("eval")` likewise until its unit", unmarked). Its home in lib/builtin/options/restrictions (EVAL-1 (ii)) is HELD behind pcrec-first-level.'),
 ('core_details.md', 'core/diagnostics/warnings'): ('GENFORM-2, GENFORM-3, GENFORM-6', 'two general sentences: every row follows source-terms-diagnostics, a narrowing named; a compile-time fact\'s warning fires where the compiler decides it, and the `warn.error` consequence (the manager\'s reading, told); `pcrec.test.never` names the parts that fix the outcome; `pcrec.match.never`\'s zero-values list gains "count" (before: "(pattern, class, range end)"). No answer moves.'),
 ('core_details.md', 'core/holes/pattern'): ('GENFORM-6', 'the edge bullet points at the general sentence in core/diagnostics/warnings (before: "core/diagnostics/warnings" alone).'),
 ('core_details.md', 'core/holes/insert'): ('GENFORM-2', 'the count row\'s zero-values cell in the words of combinations (before: "every copy removed (a reading)").'),
 ('core_details.md', 'core/holes/count'): ('GENFORM-2, RULING-5', 'the statement says "the copy of an illegal combination removed whole" (before: "an illegal copy removed whole"); the reading of the every-combination bullet restated (before: "every copy removed: ...").'),
 ('core_details.md', 'core/holes/zero-values/count'): ('GENFORM-2', 'the statement says "zero values leave no combination", the warning "naming the empty hole" (before: "zero values remove every copy", the warning unqualified). The printed line is unchanged.'),
 ('library_details.md', 'lib/builtin/eval'): ('EVAL-1 (i), (iii)', 'the statement and bullet drop "the explicit module `pcrec.eval`" (the opt-in is the switch); the refusal is `vm`\'s text, "the unit is required" (before: "a compile error naming the option"); the 2026-11-14 reading drops "only as an explicit MODULE ("requires module \'eval\'" otherwise)".'),
 ('parked_details.md', 'parked/ideas/absent-set'): ('GENFORM-8, GENFORM-9', 'the values-of-an-expression unlock\'s result is (presence, domain) per label, `pcrec.label.unset` listed beside `pcrec.default.unused` (before: "the four warnings on one fact"); the (Q, D) trigger restated as the problem it solves (before: "the first `!` over a joint or a computed value", a program legal today); the `math.*` trigger is the spellings-pass item (before: "the first refusal by ability a real program meets").'),
}
for (f, tag), (ids, what) in H.items():
    add(f, tag, 'history', HIST % ids + what)

for f, t in T.items(): open(DP + f, 'w', encoding='utf-8').write(t)
print('applied')
