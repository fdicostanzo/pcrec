#!/usr/bin/env python3
"""fold148_apply.py -- lane predfix148: the document edits of review r148's ruled dispositions and the manager's three
form calls, as applied (a record; not re-runnable on the delivered tree: every replacement asserts it hits once).
The printed lines are taken from runs148.LINES (computed through libpcre2), never typed.
Run once from the worktree root: python3 -I -B <this file>"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import runs148 as RUN  # noqa: E402
DP = 'docs/design/predicates/'
F = {k: open(DP + k, encoding='utf-8').read() for k in
     ('core.md', 'library.md', 'parked.md', 'core_details.md', 'library_details.md', 'parked_details.md')}
L = RUN.LINES
REV = 'docs/dev/reviews/2026-12-02-r148-predfold1202c.md'
MGR148 = '2026-12-02 MANAGER — review r148 (absent-domain fold + predfold1202c): dispositions ruled; domain-context asked'
MGREVAL = "2026-12-02 MANAGER — predfold1202c merged; `eval` settled into `pcrec`"


def sub(f, old, new):
    n = F[f].count(old)
    assert n == 1, (f, n, old[:80])
    F[f] = F[f].replace(old, new)


def entry_span(f, tag):
    m = re.search(r'^## ' + re.escape(tag) + ' — ', F[f], re.M)
    assert m, tag
    e = F[f].find('\n## ', m.end())
    return m.start(), (e if e > 0 else len(F[f]))


FIELDS = ('rulings', 'rejected', 'readings', 'evidence', 'history')


def add_item(f, tag, field, line):
    """Append `line` as the last item of `field` in the details entry `tag`."""
    s, e = entry_span(f, tag)
    seg = F[f][s:e]
    m = re.search(r'^%s:.*$' % field, seg, re.M)
    assert m, (tag, field)
    nxt = [x.start() for x in (re.search(r'^%s:' % g, seg[m.end():], re.M) for g in FIELDS) if x]
    end = m.end() + (min(nxt) if nxt else len(seg[m.end():].rstrip('\n')))
    # end is the start of the next field line (or the end of the entry's text); insert before it
    if nxt:
        seg = seg[:end] + line + '\n' + seg[end:]
    else:
        body = seg.rstrip('\n'); tail = seg[len(body):]
        seg = body + '\n' + line + tail
    F[f] = F[f][:s] + seg + F[f][e:]


# ---------------- core.md ----------------
C = 'core.md'
# RULING-6: the status dates of optional-entry and optional-general move to the ruling's date
sub(C, '[core/conditions/form/optional-entry]   ruled 2026-12-01', '[core/conditions/form/optional-entry]   ruled 2026-12-02')
sub(C, '[core/conditions/form/optional-general]   ruled 2026-12-01', '[core/conditions/form/optional-general]   ruled 2026-12-02')
# RULING-7: the statement names the domain
OLDST = ('`(h ?: S)` holds when h is in S, or when h is absent and some value its group could match is in S (decided '
         'once at compile time); with `:` h must be present and in S.')
NEWST = ('`(h ?: S)` holds when h is in S, or when h is absent and some value of its domain (the values it holds in '
         'the pattern) is in S, decided at compile time; with `:` h must be present and in S.')
assert len(NEWST) <= 200, len(NEWST)
sub(C, OLDST + '\n', NEWST + '\n')
# GENFORM-1 (optional-entry) and RULING-1
sub(C, '''- It is the general form (core/conditions/form/optional-general): `(h ?: <5)` answers as `(h = "0": <5)`; where h's
  domain meets S nowhere it can never hold, `pcrec.test.never` (the line "No value of the group in the set"). Joint
  and value: core/conditions/form/optional-edges; a group question takes no entry (lib/counting/some).
- Ruled (absent-domain): the DOMAIN is the values the label holds in some match of the
  pattern, conditions excluded, not its group read alone; a label of several groups, the values it holds at the read;
  a label no match can set has none. So a group narrowed by its context answers as its plain spelling (read alone,
  `\\d` would meet `<5`: the lines "A group narrowed by its context", "The same labels, spelled plainly").
''', '''- It is the general form (core/conditions/form/optional-general): `(h ?: S)` answers as `(h = v: S)`, v any value of
  h's domain in S (`"0"` for `<5` on `/(?<h>\\d)?x/`); with none it never holds, `pcrec.test.never` (the line "No value
  of the group in the set"). Joint, value: core/conditions/form/optional-edges; a group question takes no entry (lib/counting/some).
- Ruled (absent-domain): the DOMAIN is the values the label holds in some match of the pattern, conditions excluded,
  not its group read alone (which pattern: core/conditions/form/optional-general); the manager's reading: a label of
  several groups, the values it holds at the read; a label no match can set has none. So a group narrowed by its
  context answers as its plain spelling (the lines "A group narrowed by its context", "The same labels, spelled plainly").
''')
# GENFORM-1 (optional-general), EXAMPLES-1 = GENFORM-4 (the manager's reading, told), EXAMPLES-2, GENFORM-8's line
sub(C, '''- The entry holds when some such value satisfies the test; for one label `(h ?: <5)` is `(h = "0": <5)`, a default
  inside the set (core/conditions/defaults). The absent case is decided once at compile time
  (core/conditions/form/optional-edges).
''', '''- The entry holds when some such value satisfies the test; for one label `(h ?: S)` is `(h = v: S)` for any v of the
  domain in S, a default inside the set (core/conditions/defaults); with none, it never holds. The absent case is
  decided once at compile time (core/conditions/form/optional-edges).
''')
sub(C, '''- "Any value their group could match" is the label's DOMAIN, ruled (absent-domain): the values it holds in some
  match of the pattern, conditions excluded (core/conditions/form/optional-entry). One form over a default, `?:` and
  the plain entry: parked/ideas/absent-set.
modes: n/a (the form; the runs are the optional entry's and its edges')
''', '''- "Any value their group could match" is the label's DOMAIN, ruled (absent-domain): the values it holds in some
  match of the pattern, conditions excluded (core/conditions/form/optional-entry).
- The pattern is the FINAL pattern of the definition holding the condition: every `&` pattern operand, `~` and
  lookaround applied, conditions excluded (the manager's reading, told to him, from his "applying a lookaround over
  a pattern to get the final pattern. ultimately, thats what the intersection operation is"). So a second `&`
  operand or a `~` narrows the domain as a lookaround does, and each answers as the plain spelling
  `/(?:(?<h>[5-9]))?x/` (the lines "A second `&` operand", "A `~` operand"). The domain is the definition's own,
  never its use site's (core/principles/binding-fixed).
- A condition does not narrow the domain: `(h ?: >4)` before `(h ?: <5)` leaves it `0` to `9`, so that program holds
  on `x` where the same narrowing written in the regex never holds (the line "A narrowing written as a condition"
  against "The same labels, spelled plainly" in core/conditions/form/optional-entry); with `(h: >4)` the answers
  agree and only the regex spelling draws `pcrec.test.never`.
- A label of several groups takes the values it holds at the read (the manager's reading): a name set before a loop
  and inside it reaches a read after the loop with the loop's values only (core/labels/one-rule; the line "A label
  at two depths").
- One form over a default, `?:` and the plain entry: parked/ideas/absent-set.
A second `&` operand: %s (`/(?<h>\\d)?x/ & /(?:[5-9])?x/ & (h ?: <5)`: h holds `5` to `9` in the final pattern; `pcrec.test.never`)
A `~` operand: %s (`/(?<h>\\d)?x/ & ~/[0-4]x/ & (h ?: <5)`, `pcrec.test.never`)
A narrowing written as a condition: %s (`/(?<h>\\d)?x/ & (h ?: >4) & (h ?: <5)`)
A label at two depths: %s (`/(?<h>[0-4])(?:,(?<h>[5-9]))*/ & (h ?: <5)`: only `5` to `9` reach the read; `pcrec.test.never`)
''' % (L['A second `&` operand'], L['A `~` operand'], L['A narrowing written as a condition'], L['A label at two depths']))
# GENFORM-2 DOC (optional-edges)
sub(C, '''- The absent case is a constant of the program, decided once at compile time over the absent parts' domains
  (core/conditions/form/optional-entry): for a label against a set, the intersection of its domain and the set, an
  unbounded group with no arithmetic included (settled by the manager; the line "An unbounded group, no
  arithmetic"); for a joint left part, the product of the parts' domains; for a computed value, the values it takes
  over them.
''', '''- The absent case is decided once at compile time over the absent parts' domains (core/conditions/form/optional-entry),
  a constant per presence pattern: with every part absent a truth value, otherwise a set the present parts are
  tested against (the line "A joint left part against a bound": `5,` HOLDS, `4,` FAILS). For a label against a set,
  the intersection of its domain and the set, an unbounded group with no arithmetic included (settled by the
  manager; the line "An unbounded group, no arithmetic"); for a joint left part, the product of the parts' domains;
  for a computed value, the values it takes over them.
''')
# form call (a): core/holes/pattern's edge line
sub(C, '''- An assertion at the inserted pattern's edge crosses the border and reads its neighbours' text; one that can
  never hold beside its neighbour draws the can-never-match warning.
''', '''- An assertion at the inserted pattern's edge crosses the border and reads its neighbours' text; one that can
  never hold beside its neighbour draws the can-never-match warning where the compiler can decide it (the manager's
  reading: the warning names pieces known at compile time; core/diagnostics/warnings).
''')
# form call (c): the five lowered-form causes restated in source terms (meanings unchanged)
sub(C, 'an inserted edge that can never hold beside its neighbour, every copy of a product removed, a hole',
    'an inserted edge that can never hold beside its neighbour, a literal whose count holes\' every combination of values is illegal (it names the holes and values), a hole')
sub(C, '''  only the piece holding the hole; "legal" is this language's rules. Every copy removed: that literal never
  matches, with the can-never-match warning (a reading).
''', '''  only the piece holding the hole; "legal" is this language's rules. Every combination illegal: that literal never
  matches, with the can-never-match warning naming its count holes and their values (a reading).
''')
sub(C, '| `pcrec.case.fixed` | a letter made by `&` whose `fixed` mark changes an answer (his "Warning confirm") |',
    '| `pcrec.case.fixed` | an `&` side whose own case flag keeps a letter of the result `fixed`, where that changes an answer (his "Warning confirm"); it names that side and its flag |')
sub(C, '| `pcrec.search.empty` | a searched final pattern that can report an empty find |',
    '| `pcrec.search.empty` | a searched program that can report an empty find; it names the written parts that can match empty |')
sub(C, '| `pcrec.anchor.whole` | an explicit anchor that provably sits at the edge of a filter role\'s stretch |',
    '| `pcrec.anchor.whole` | an explicit anchor that provably sits at the edge of a filter role\'s stretch, named where it is written (in a macro body: there, and the call that placed it) |')
# form call (b): `options.on("eval")` in the errors table
sub(C, '`options.on("vm")` until the VM unit lands (it says the unit is required)',
    '`options.on("vm")` until the VM unit lands (it says the unit is required); `options.on("eval")` likewise until its unit')

# ---------------- library.md ----------------
B = 'library.md'
sub(B, '''- The output would stop being self-contained (it links a pcrec runtime): only as the explicit module `pcrec.eval` (`eval`
  under `{*} := pcrec`), with a budget, never by default.
''', '''- The output would stop being self-contained (it links a pcrec runtime): only as the explicit module `pcrec.eval`, with
  a budget, never by default. The name comes with `{*} := pcrec`; USING it needs `options.on("eval")`, as the `vm`
  switch does: "on" is accepted only once its unit lands, until then a compile error naming the option (the
  manager's reading).
''')
# EXAMPLES-3
sub(B, 'is named and not defined; its spelling is open (`@each(…)`, the lean `assert.each(…)`).',
    'is named and not defined; its spelling is open (the lean `assert.each(…)`).')
sub(B, '''- `@each(…)` would reuse the name of the structural macro `each` (lib/structural/each); hence the lean, a member of
  the assert module.
''', '''- A bare `each(…)` would reuse the name of the structural macro `each` (lib/structural/each); hence the lean, a
  member of the assert module. Effects are calls; there is no `@` form.
''')

# ---------------- parked.md ----------------
P = 'parked.md'
sub(P, '''One general form for an absent part: an absent part stands for a set D: a default is D = {v}, `?:` is D = the label's domain (now ruled: absent-domain (a)), with neither D is empty.
Trigger: the first of the unlocks below to meet its own trigger.
Source: a critic round's general form and unlocks (GENFORM-7), disposed PLAN by the predicate manager, over the optional-general ruling (the details entry).
''', '''An absent part stands for a set D: a default is D = {v}, `?:` is D = the label's domain, and with neither D is empty (the critics' statement).
Trigger: the first of the unlocks below to meet its own trigger (a reading).
Source: two critic rounds' general forms and unlocks (GENFORM-7, then GENFORM-2 and GENFORM-7), disposed PLAN by the predicate manager, over the optional-general ruling (the details entry).
''')
sub(P, '''- An entry holds when the label is present and in S, or absent and some member of D is in S; parked, not a rule of
  the core: the three forms stay stated each in its own piece.
- The three facts it makes one (each then derived): the default-outside-S sentence ("A default outside the test's
  set reads exactly as no default", core/conditions/defaults), `?:`-never-holds (where the domain meets S nowhere,
''', '''- Its proposed home: one statement in core/conditions/defaults. `?:`'s D is now ruled (absent-domain (a)). Its scope
  is ONE label (the manager's reading); several parts: the projection below.
- An entry holds when the label is present and in S, or absent and some member of D is in S (a reading); parked, not
  a rule of the core: the three forms stay stated each in its own piece.
- The three facts it makes one (each then derived): the default-outside-S sentence ("A default outside the test's
  set reads exactly as no default at every polarity", core/conditions/defaults), `?:`-never-holds (where the domain meets S nowhere,
''')
sub(P, '''- UNLOCK: per-part D inside `math.*`. TRIGGER: the first GENFORM-6 refusal a real program meets (the compile error
  by ability, core/conditions/form/optional-edges).
- UNLOCK: one compile-time "values of an expression" analysis serving `?:` and the four warnings. TRIGGER: the first
  of them built.
- The review also lists a line in `every`'s piece on its item-form `?:` equivalence (not applied here).
''', '''- UNLOCK: per-part D inside `math.*`. TRIGGER: the first refusal by ability a real program meets
  (core/conditions/form/optional-edges' compile error asking for an explicit default); that refusal's remedy, how an
  explicit default is written inside a computed value, is not yet stated (queued for the spellings pass).
- UNLOCK: one compile-time "values of an expression" analysis serving `?:` and the four warnings on one fact:
  `pcrec.test.never`, `pcrec.test.always`, `pcrec.match.never` (a `label:` set alternative meeting no value) and
  `pcrec.default.unused` (generalised, a reading: a default or `?:` on a left part that can never be absent). TRIGGER: the first of them
  built. Its block: label-domain (docs/dev/pred/building_blocks.md).
- A QUANTIFIER (parked): an absent part stands for (Q, D), Q `some` or `every`: a default is (some, {v}), `?:`
  (some, the domain), the plain entry (some, {}); `!` maps (some, D, S) to (every, D, ~S), which is the two `!`
  qualifications without a case split (run on the domains `0` to `9`, `5` to `9` and none). "With neither D is
  empty" holds under `some` only: under `every` an empty D holds. UNLOCK: default-set's every-value form as
  (every, D), `!` stated once. TRIGGER: default-set's own, or the first `!` over a joint or a computed value.
- A PROJECTION (parked): a left part f(parts) holds when some completion of its absent parts by members of their D
  puts f in S; per presence pattern that is a set over the present parts, all-absent its corner (a truth value).
  The `!` qualification is then per presence pattern: `!((a, b) ?: ("5", "3"))` and `((a, b): ~("5", "3"))` part on
  `4,` and `,9` (run). UNLOCK: the read-in-set refusal (core/conditions/form/optional-edges, the line "A read in the
  set") lifts on the same machinery, the read a present part. TRIGGER: the first program that meets that refusal.
- `every`'s item-form `?:` line: lib/counting/every.
''')
for f in ('core.md', 'library.md', 'parked.md'):
    pass

# ---------------- details ----------------
CD, LD, PD = 'core_details.md', 'library_details.md', 'parked_details.md'
# RULING-3
sub(CD, 'folded next (not by this lane: their pieces keep `module: math`, `assert`, `json` until that fold)',
    'folded by lane predfold1202c (the pieces now `module: pcrec.math`, `pcrec.assert`, `pcrec.json`)')
# the r148 MANAGER entry, cited at both its tags (rulings items, class MANAGER)
for tag in ('core/conditions/form/optional-entry', 'core/conditions/form/optional-general'):
    add_item(CD, tag, 'rulings', '- 2026-12-02 (class: MANAGER, no owner words) TOLD: the domain is over the FINAL pattern of the definition holding the condition (every `&` pattern operand, `~` and lookaround applied; conditions excluded), the per-use-site variant not taken by binding-fixed; ASKED: domain-context (record: "%s")' % MGR148)
# RULING-5: the eval MANAGER entry, cited at both its tags as rulings items
add_item(CD, 'core/modules/default-set', 'rulings', '- 2026-12-02 (class: MANAGER, no owner words) SETTLED from default-imports (a): `eval` lives in `pcrec` too (`pcrec.eval`); folded by lane predfold1202d (record: "%s")' % MGREVAL)
add_item(LD, 'lib/builtin/eval', 'rulings', '- 2026-12-02 (class: MANAGER, no owner words) SETTLED from default-imports (a): `eval` lives in `pcrec` too (`pcrec.eval`); folded by lane predfold1202d (record: "%s")' % MGREVAL)

# readings (DRAFT READINGS ADDED)
E = 'docs/dev/lanes/predfix148_evidence/predfix148_model.py'
add_item(CD, 'core/conditions/form/optional-general', 'readings', '- the pattern of the domain is the FINAL pattern of the definition holding the condition (every `&` pattern operand, `~` and lookaround applied; conditions excluded), the manager\'s reading TOLD (review r148 EXAMPLES-1 = GENFORM-4) — SUPPORTED as run (%s DOMAIN148: `/(?<h>\\d)?x/ & /(?:[5-9])?x/ & (h ?: <5)` and the `~/[0-4]x/` spelling answer as `/(?:(?<h>[5-9]))?x/` in WHOLE, SEARCHED and FIND-ALL; the left operand alone would give WHOLE `x` HOLDS / SEARCHED `7x x` `x`@1 / FIND-ALL `7x 3x x` [`x`@1, `x`@4, `x`@6]).' % E)
add_item(CD, 'core/conditions/form/optional-general', 'readings', '- a condition does not narrow the domain (from the ruled "conditions excluded"; review r148 EXAMPLES-2) — SUPPORTED as run (%s COND148: `& (h ?: >4) & (h ?: <5)` holds on `x`; `& (h: >4) & (h ?: <5)` and `/(?<h>[5-9])x/ & (h ?: <5)` both never hold).' % E)
add_item(CD, 'core/conditions/form/optional-general', 'readings', '- a label of several groups, the values it holds at the read, pinned at two depths (review r148 GENFORM-8) — SUPPORTED as run with a MODEL LIMIT (%s TWODEPTH148: libpcre2 cannot compile one name at two depths without `(?J)` and pcre2h cannot read it with it, so the outer setting is named apart and the read takes the loop\'s, pcrec\'s loop rule by hand; over every group the read would hold on WHOLE `3`).' % E)
add_item(CD, 'core/conditions/form/optional-entry', 'readings', '- `(h ?: S)` is `(h = v: S)` for any v of the domain in S, never otherwise (review r148 GENFORM-1) — SUPPORTED as run (%s IDENT148: on `/(?:(?<h>\\d)(?<=[5-9]))?x/`, `(h = "0": <5)` holds on WHOLE `x` where `(h ?: <5)` never holds; `(h = "5": <5)`, v outside S, answers as `?:` there).' % E)
add_item(CD, 'core/holes/pattern', 'readings', '- the can-never-match warning at an inserted edge is given where the compiler can decide it (the manager\'s form call on predfold1202d\'s R1; the `pcrec.match.never` row\'s "known at compile time"; the record entry "lookarounds at a sequence join") — SUPPORTED as consistent (docs/dev/lanes/predfold1202d_evidence/predfold1202d_model.py JOIN1202D).')
add_item(CD, 'core/diagnostics/warnings', 'readings', '- the causes of `pcrec.match.never` (the count holes\' copies), `pcrec.case.fixed`, `pcrec.search.empty` and `pcrec.anchor.whole` stated in source terms (the manager\'s form call (c), core/principles/source-terms-diagnostics; meanings unchanged) — UNTESTABLE (wording; no answer moves, %s ANSWERS148).' % E)
add_item(LD, 'lib/builtin/eval', 'readings', '- the name comes with `{*} := pcrec`; USING it needs `options.on("eval")`, as the `vm` switch does, "on" a compile error naming the option until its unit lands; "never by default" stays true (the manager\'s form call (b)) — UNTESTABLE (no matching involved).')
add_item(PD, 'parked/ideas/absent-set', 'readings', '- (Q, D) with `!` mapping (some, D, S) to (every, D, ~S) is the two `!` qualifications without a case split (review r148 GENFORM-7) — SUPPORTED as run (%s PARKED148: `!(h ?: <5)` equals the every-form on the domains `0` to `9`, `5` to `9` and none, WHOLE, SEARCHED and FIND-ALL).' % E)
add_item(PD, 'parked/ideas/absent-set', 'readings', '- with some parts present the absent case is a set over the present parts, so the `!` identity parts per presence pattern (review r148 GENFORM-2) — SUPPORTED as run (%s PARKED148: `!((a, b) ?: ("5", "3"))` holds on WHOLE `4,` and `,9`, `((a, b): ~("5", "3"))` on neither).' % E)

# history lines
H = '- 2026-12-02 (lane predfix148, review %s %s; the predicate manager\'s dispositions, record "%s"): %s'
def hist(f, tag, ids, text, rec=MGR148):
    add_item(f, tag, 'history', H % (REV, ids, rec, text))
hist(CD, 'core/conditions/form/optional-entry', 'GENFORM-1, RULING-1, RULING-6, RULING-7', 'the general-form identity qualified by the domain (before: "`(h ?: <5)` answers as `(h = "0": <5)`", unqualified); the domain bullet\'s two clauses not asked by absent-domain (several groups; no match can set) marked the manager\'s reading (before: under "Ruled"); the statement says "some value of its domain" (before: "some value its group could match", the rejected (b) wording on a scan); status date 2026-12-01 -> 2026-12-02, the absent-domain ruling having changed the rule text (the manager\'s call: yes). No printed line moves.')
hist(CD, 'core/conditions/form/optional-general', 'GENFORM-1, EXAMPLES-1 = GENFORM-4, EXAMPLES-2, GENFORM-8, RULING-6', 'the identity qualified (before: "for one label `(h ?: <5)` is `(h = "0": <5)`"); the FINAL pattern (the manager\'s reading, told), a condition not narrowing the domain, and a label at two depths, each with printed lines (before: `modes: n/a`); status date 2026-12-01 -> 2026-12-02. No earlier printed line moves.')
hist(CD, 'core/conditions/form/optional-edges', 'GENFORM-2', 'the absent case "a constant per presence pattern" (before: "a constant of the program"): with every part absent a truth value, otherwise a set the present parts are tested against. No printed line moves.')
hist(CD, 'core/holes/pattern', 'the manager\'s form call (a)', 'the edge warning qualified "where the compiler can decide it" (before: unqualified), consistent with the `pcrec.match.never` row.')
hist(CD, 'core/holes/count', 'the manager\'s form call (c)', 'the can-never-match cause in source terms: "Every combination illegal ... naming its count holes and their values" (before: "Every copy removed"); meaning unchanged.')
hist(CD, 'core/diagnostics/warnings', 'the manager\'s form call (c)', 'four rows\' causes in source terms (before: `pcrec.match.never` "every copy of a product removed"; `pcrec.case.fixed` "a letter made by `&` whose `fixed` mark changes an answer"; `pcrec.search.empty` "a searched final pattern that can report an empty find"; `pcrec.anchor.whole` with no place named); meanings unchanged.')
hist(CD, 'core/diagnostics/errors', 'the manager\'s form call (b)', 'the errors row names `options.on("eval")` beside `options.on("vm")` until its unit lands.')
hist(CD, 'core/modules/default-set', 'RULING-3, RULING-5', 'the predfold1202b rulings item no longer says math/assert/json are "folded next" (folded by lane predfold1202c); the eval MANAGER entry cited as a rulings item.', rec=MGREVAL)
hist(LD, 'lib/builtin/eval', 'RULING-2, RULING-5, the manager\'s form call (b)', 'RULING-2 found already met (predfold1202d: the header says `pcrec.eval`, "`eval` its own module" gone); the MANAGER entry cited as a rulings item; the bullet: the name comes with `{*} := pcrec` and USING it needs `options.on("eval")` (before: "`eval` under `{*} := pcrec`" with no switch named).', rec=MGREVAL)
hist(LD, 'lib/assert/each', 'EXAMPLES-3', 'the `@each(…)` candidate dropped from the statement and the bullet (`@` effects gone, review r141 C22); the lean `assert.each(…)` kept.')
hist(PD, 'parked/ideas/absent-set', 'GENFORM-2, GENFORM-6, GENFORM-7, RULING-4', 'the statement restored to the critics\' words ("and with neither D is empty"; the proposed home one statement in core/conditions/defaults, now a bullet); the D-entry sentence and the trigger marked readings; the quote of core/conditions/defaults completed ("at every polarity"); scope ONE label; the four warnings named; the GENFORM-6 trigger cites its rule, its unstated remedy named; the quantifier (Q, D) with the `!` duality and the projection over present parts added as parked forms with unlocks and triggers; the `every` line now points at lib/counting/every (folded by predfold1202d).')

# record entries in the range not yet cited at a tag (history only; no sentence moves)
RANGE = [
    ('core/holes/count', "2026-12-02 OWNER (via main, M-5) — a zero count inside a lookbehind's repeat", 'DISCUSSION (a question to main); answered by the zero-count-accept ruling, cited above'),
    ('core/principles/meaning-not-spelling', "2026-12-02 OWNER (via main, M-5) — a zero count inside a lookbehind's repeat", 'DISCUSSION (a question to main); the lean to meaning withdrawn on his concern'),
    ('core/holes/count', '2026-12-02 OWNER — zero-count-lookbehind: a question back, and a concern', 'DISCUSSION; closed by zero-count-accept'),
    ('core/principles/meaning-not-spelling', '2026-12-02 OWNER — zero-count-lookbehind: a question back, and a concern', 'DISCUSSION; closed by zero-count-accept'),
    ('core/holes/pattern', '2026-12-02 OWNER — lookarounds at a sequence join (observation); answered from the record', 'OBSERVATION, answered from the record (the edge assertion crosses the join; a never-holding one the can-never-match warning); the form call (a) above'),
    ('core/spellings/syntax-summary', "2026-12-02 OWNER — \"It's fine\" (the join observation); the sequence mark reopened (OPEN, no decision)", 'the sequence mark reopened, OPEN (sequence-mark): `...` stays in force until he decides; no sentence moves'),
    ('core/diagnostics/errors', '2026-12-02 OWNER — diagnostics must speak the source (concern); asked as source-terms-diagnostics', 'DISCUSSION (a concern), asked as source-terms-diagnostics (ruled: core/principles/source-terms-diagnostics)'),
    ('core/diagnostics/warnings', '2026-12-02 OWNER — diagnostics must speak the source (concern); asked as source-terms-diagnostics', 'DISCUSSION (a concern), asked as source-terms-diagnostics (ruled: core/principles/source-terms-diagnostics)'),
    ('core/patterns/sequence', '2026-12-02 OWNER — diagnostics must speak the source (concern); asked as source-terms-diagnostics', 'DISCUSSION (a concern) whose example is a sequence; asked as source-terms-diagnostics'),
]
for tag, title, what in RANGE:
    add_item(CD, tag, 'history', '- 2026-12-02 (lane predfix148, citation only; record "%s"): %s.' % (title, what))

for k, v in F.items():
    open(DP + k, 'w', encoding='utf-8').write(v)
print('applied')
