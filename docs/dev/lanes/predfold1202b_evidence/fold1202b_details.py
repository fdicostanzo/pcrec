#!/usr/bin/env python3
"""fold1202b_details.py -- lane predfold1202b: the details-file edits (core_details.md, library_details.md) for the six
folded entries, beyond the 11 items predfix141_evidence/add_rulings.py --apply adds. Applied ONCE on the tree after
the base edits and add_rulings; every field edit asserts its entry exists (a missing field is created in order).
Kept as the record of the edit; re-running it on the delivered tree would add the lines twice."""
import re
import re
P = 'docs/design/predicates/'
T = {}
def rd(f):
    if f not in T: T[f] = open(f, encoding='utf-8').read()
    return T[f]
def sub(f, old, new):
    t = rd(f); n = t.count(old); assert n == 1, (f, n, old[:90]); T[f] = t.replace(old, new)
CORE, LIB, CD, LD, BB = P + 'core.md', P + 'library.md', P + 'core_details.md', P + 'library_details.md', 'docs/dev/pred/building_blocks.md'
FIELDS = ('slugs:', 'rulings:', 'rejected:', 'readings:', 'evidence:', 'history:')
def entry_span(f, tag):
    t = rd(f); m = re.search(r'^## ' + re.escape(tag) + ' — ', t, re.M); assert m, tag
    e = t.find('\n## ', m.end()); e = len(t) if e < 0 else e + 1
    return m.start(), e
def field_add(f, tag, field, line):
    """append `line` at the end of `field`'s block in tag's details entry (before the next field header)."""
    s, e = entry_span(f, tag); t = rd(f); body = t[s:e].split('\n')
    i = [k for k, l in enumerate(body) if l.startswith(field)]
    if not i:
        later = FIELDS[FIELDS.index(field) + 1:]
        k = next((k for k, l in enumerate(body) if any(l.startswith(x) for x in later)), None)
        if k is None: k = len(body) - 1 if body[-1] == '' else len(body)
        body.insert(k, field); i = [k]
    assert len(i) == 1, (tag, field)
    j = i[0] + 1
    while j < len(body) and not any(body[j].startswith(x) for x in FIELDS) and not body[j].startswith('## ') and body[j] != '':
        j += 1
    body.insert(j, line); T[f] = t[:s] + '\n'.join(body) + t[e:]
def slug_add(f, tag, slug):
    s, e = entry_span(f, tag); t = rd(f); seg = t[s:e]
    m = re.search(r'^slugs:(.*)$', seg, re.M); assert m, tag
    new = 'slugs:' + (m.group(1).rstrip() + ' ' if m.group(1).strip() else ' ') + slug
L = 'lane predfold1202b'
def hist(f, tag, line): field_add(f, tag, 'history:', '- 2026-12-01 (%s): %s' % (L, line))
R_EXP = '2026-12-01 OWNER RULING — export-choice: an explicit `pcrec.export(...)`; "everything" is a selector; `_` bindings always removed'
R_EV = '2026-12-01 OWNER — `pcrec.everything` is a filter matching everything, usable wherever wanted'
R_CG = '2026-12-01 OWNER RULING — condition-group and number-in-loop CLOSED by later rulings (yes)'
R_OG = '2026-12-01 OWNER RULING — optional-general: (a), refined: `?:` = absent parts may be any value their group could match, decided once at compile time'
R_RX = '2026-12-01 OWNER — "pcrec.rx ?" answered; nested-binding-list: agree, lower priority'
EV = 'docs/dev/lanes/predfold1202b_evidence/predfold1202b_model.py'
for tag in ('lib/builtin/export', 'lib/builtin/options/names', 'lib/builtin/warn'):
    field_add(LD, tag, 'rulings:', '- 2026-12-01 (class: RULING) "pcrec.everything is just a filter that matches everything in my mind so use where wanted" (record: "%s")' % R_EV)
for tag in ('core/modules/binding-list', 'core/modules/all-symbols'):
    field_add(CD, tag, 'rulings:', '- 2026-12-01 (class: RULING) "nested-binding-list: agree. but lower priority" (record: "%s")' % R_RX)
field_add(CD, 'core/modules/default-set', 'rulings:', '- 2026-12-01 (class: QUESTION) "pcrec.rx ?" (record: "%s"); answered by the manager under default-imports (told, he did not object)' % R_RX)
for tag in ('lib/rx/classes', 'lib/rx/repeat'):
    field_add(LD, tag, 'rulings:', '- 2026-12-01 (class: QUESTION) "pcrec.rx ?" (record: "%s"); the manager\'s answer, told: the rx parts live in `pcrec`' % R_RX)
    hist(LD, tag, '`module: rx` became `module: pcrec.rx` (one module tree, `pcrec` the only predeclared name; record "%s").' % R_RX)
slug_add(CD, 'core/modules/binding-list', 'nested-binding-list')
# export
field_add(LD, 'lib/builtin/export', 'rejected:', '- (b) the `_` rule alone (every public binding exported); (c) all public by default, `export` narrowing — by owner ruling — export-choice (a): his helpers-then-`jsonl` library shape would need every helper named `_A`.')
field_add(LD, 'lib/builtin/export', 'readings:', '- the export selector is the selector family\'s member, matched whole over the file\'s names, one selecting no name a compile error — SUPPORTED (%s EXPORT1202B: the grid of selectors over a file\'s names; a model of the reading, consistency only).' % EV)
field_add(LD, 'lib/builtin/export', 'readings:', '- no `export(…)` exports nothing, and importing from it is a compile error naming the file — UNTESTABLE (no matching involved; stated by the model\'s grid row, not derived).')
field_add(LD, 'lib/builtin/export', 'readings:', '- the worked example, helpers then one encapsulating binding (`jsonl`) exported alone — SUPPORTED (%s EXPORT1202B: `export("jsonl")` exports `jsonl` only).' % EV)
field_add(LD, 'lib/builtin/export', 'readings:', '- `export("_x")`: the selector matches a name, `_` removal leaves nothing; whether that is an error (it selected nothing exportable) is NOT STATED (a question left; the model prints it as UNDECIDED).')
hist(LD, 'lib/builtin/export', 'export-choice ruled (a) with his two additions, `pcrec.everything` and the automatic `_` removal: open to ruled; `module: ?` to `module: pcrec`; the statement before: "Is a library file\'s export written `export(names)`, a set of names selecting among its public names, or is the `_` rule alone (every public binding exported) the export?"')
field_add(LD, 'lib/builtin/options/names', 'readings:', '- `pcrec.everything` is the same set as `/(?s:.*)/` over names — SUPPORTED (%s NAMEGRID1202B: it matches every name of the grid, dotted warning names and `_` names included).' % EV)
hist(LD, 'lib/builtin/options/names', '`pcrec.everything` added (a provided filter matching everything; record "%s"); heading "Option names and the selector" became "Option names, the selector and everything".' % R_EV)
hist(LD, 'lib/builtin/warn', '`everything` named as the every-warning selector beside "no wildcard".')
# core export
field_add(CD, 'core/modules/export', 'rejected:', '- (b) the `_` rule alone; (c) all public by default, `export` narrowing — by owner ruling — export-choice (a).')
field_add(CD, 'core/modules/export', 'readings:', '- a file that exports nothing is no error of its own; importing from it is a compile error naming the file (the manager\'s reading in export-choice) — UNTESTABLE (no matching involved). It replaces the older reading "a file that exports nothing is a compile error".')
hist(CD, 'core/modules/export', 'export-choice ruled: reading to ruled. The statement before: "What a library file exports is chosen among its public names, the names `.` reaches by the `_` rule; a file that exports nothing is a compile error." The no-export error moved from the file to the import (the manager\'s reading in the ruling entry).')
hist(CD, 'core/labels/export', 'export-choice cited: the label rule is unchanged; a `_` name is removed from any module export automatically (core/modules/export).')
hist(CD, 'core/modules/map', 'what `.` reaches on an imported file is what its `export(…)` selects (export-choice); the line before ended "`export`\'s selection among them is core/modules/export\'s reading".')
# condition-group / number-in-loop
field_add(CD, 'core/conditions/quantified/group', 'rejected:', '- (b) a group quantified as regex — by owner ruling — condition-group (a): the test would vanish (`[h = rx.digit] ... ((h: <5))?` WHOLE `7` HOLDS).')
hist(CD, 'core/conditions/quantified/group', 'condition-group ruled (a) by parentheses-transparent: open to ruled; the (b) run kept as the rejected witness. The statement before was the question "Is a group holding ONLY conditions … a condition for the quantifier\'s compile error, or a group quantified as regex?"')
field_add(CD, 'core/labels/numbers/in-loop', 'rejected:', '- (b) regex\'s capture; (c) refused — by owner ruling — number-in-loop: the label (WHOLE `3;;` the label FAILS, the capture would HOLD).')
hist(CD, 'core/labels/numbers/in-loop', 'number-in-loop ruled (the label): open to ruled; its run re-run (%s INLOOP1202B, libpcre2 with a per-pass marker).' % EV)
hist(CD, 'core/labels/numbers', 'number-in-loop closed (cited here by the record\'s tags line); no rule of this piece moved.')
# optional
field_add(CD, 'core/conditions/form/optional-general', 'rejected:', '- (b) single labels only, pairs and values compile errors; (c) "any part absent holds" — by owner ruling — optional-general (a): (c) breaks the pair identity on `,9` (the joint holds, the record of the same entries fails) and holds `((a, b) ?: >= (5, 3))` on `4,`.')
field_add(CD, 'core/conditions/form/optional-general', 'readings:', '- `(h ?: <5)` = `(h = "0": <5)` — SUPPORTED (%s OPTIONAL1202B; the line "The default inside the set").' % EV)
hist(CD, 'core/conditions/form/optional-general', 'optional-general ruled (a) as refined: open to ruled. The statement before: "Is the optional entry a special form, or the general case of an expression left of `:`? His flag; nothing is ruled." His two 2026-11-23 leans ("a special case"; the `?:` operator) are history: the operator stands, the special-case lean is superseded by his "agree with lean (a)".')
field_add(CD, 'core/conditions/form/optional-edges', 'rejected:', '- candidate (a) keep the compile errors — by owner ruling — optional-general (a).')
field_add(CD, 'core/conditions/form/optional-edges', 'rejected:', '- candidate (b) "a joint holds when a part has no value, a value when it is nothing" — by owner ruling — optional-general (a): it broke the identity `(h: A, m: B)` = `((h, m): (A, B))` on `,9`; under (a) both answer alike (%s OPTIONAL1202B).' % EV)
field_add(CD, 'core/conditions/form/optional-edges', 'readings:', '- the manager\'s "a + 5 is 5..14, never < 4: always false, a can-never-hold warning" on his `[a = digit? ] ... (math.add(a,5)?: <4)` — SUPPORTED (%s OPTIONAL1202B: no subject holds; the `< 8` contrast holds on the absent label).' % EV)
field_add(CD, 'core/conditions/form/optional-edges', 'readings:', '- DRAFT (this lane): `[a = rx.digit?]` labels `\\d?`, so a is never absent (the empty text when no digit; `math.add` on it gives nothing); the absent label is `[a = rx.digit]?` — SUPPORTED as regex\'s reading of `(?<a>\\d?)` (%s OPTIONAL1202B, libpcre2); not put to him. His example never holds under either reading.' % EV)
field_add(CD, 'core/conditions/form/optional-edges', 'readings:', '- the explicit default asked for over an unbounded group: the manager wrote `($a = "0": …)`; how a default is spelled for a part inside a computed value is NOT STATED (a question left; no program printed).')
hist(CD, 'core/conditions/form/optional-edges', 'optional-entry-edges closed by optional-general (a): open to ruled. The candidate (b) lines replaced by the ruled answers; the joint against a bound now FAILS `2,` (candidate (b) held it) and the FIND-ALL reports `,`@12 for `2,`@11; the value example moved from `<10` (no subject parts (a) from (b) over digits) to `<3`. The statement before: "Is `?:` legal on a joint left part and on a value left of `:`, and what does it mean there? For now both are compile errors."')
hist(CD, 'core/conditions/form/optional-entry', 'optional-general (a) folded: the statement now says the absent case holds only where h\'s group meets S (before: "holds when h is absent or its value is in S"); the two compile-error lines for a joint and a value moved to optional-edges as runs; the `!` identities qualified (they hold where the group meets S, every printed run); the new line "No value of the group in the set" (`(h ?: "x")`: before WHOLE `x` HOLDS, now never, `pcrec.test.never`).')
hist(CD, 'core/conditions/defaults', '`?:` as shorthand for a default inside the set added (optional-general (a)).')
hist(CD, 'core/filters/complement', '`(h ?: ~S)` restated for optional-general (a): absent holds only where the group has a value outside S.')
# modules
field_add(CD, 'core/modules/binding-list', 'readings:', '- `{*,{*} := rx} = pcrec` "not today" (it needs `:=`; a nested list was undefined) — SUPPORTED by the record (the manager\'s answer); now legal with `:=` as sugar, and a clash on `range` (%s NAMEGRID1202B).' % EV)
hist(CD, 'core/modules/binding-list', 'nested-binding-list ruled (low priority): nesting is pure sugar; the `range` clash the worked example.')
hist(CD, 'core/modules/all-symbols', 'nested-binding-list (2): a name brought by two spreads is a compile error naming both; "named entries override `*`" for explicitly written names only.')
hist(CD, 'core/modules/default-set', 'the rx parts live in `pcrec` (`pcrec.rx`), one module tree (the manager\'s answer to "pcrec.rx ?").')
hist(CD, 'core/operators/statements', '`pcrec.rx` named among the provided names\' home.')
hist(CD, 'core/spellings/syntax-summary', 'the closures entry\'s note (`(?:` in a condition resembles PCRE\'s non-capturing group; harmless), export and `pcrec.rx` in the program line, nesting in exception 5.')
hist(CD, 'core/diagnostics/errors', 'cells: two spreads bringing one name; an import from a file that exports nothing (replacing "a library file that exports nothing"); `?:` over an unbounded group under arithmetic.')
for f, t in T.items(): open(f, 'w', encoding='utf-8').write(t)
print('details: %d files' % len(T))
