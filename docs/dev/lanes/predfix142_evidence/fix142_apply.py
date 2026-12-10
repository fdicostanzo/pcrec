#!/usr/bin/env python3
r"""fix142_apply.py -- lane predfix142: review r142's FIX-NOW and DOC items applied to the predicate documents.

Run ONCE from the worktree root: python3 -I -B <this file> [--apply]. Every edit is an exact replacement whose old text
must occur exactly once (else the run stops, nothing written); details-file items are inserted into a named field of a
named entry. A record of what moved; not re-runnable on the delivered tree (the old texts are gone).
After it ran, the lint (L6 no date or review id in a base file; L7 40-line pieces, 200-character statements) moved
the base text by hand: the optional-entry bullets compressed (the domain, one-witness, `h+`/token, default/capture
bullets merged), optional-edges' ability and `$`-read bullets shortened, the dates "2026-12-02" and "review r142"
dropped from base sentences, lib/builtin/export's statement shortened. The delivered documents are the record.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PRED = 'docs/design/predicates/'
FILES = {k: PRED + k + '.md' for k in ('core', 'library', 'parked', 'core_details', 'library_details', 'parked_details')}
T = {k: open(v, encoding='utf-8').read() for k, v in FILES.items()}
REC2 = '2026-12-02 MANAGER — predfold1202b merged; consequences of optional-general told; the lane\'s questions settled'
CG = '2026-12-01 OWNER RULING — condition-group and number-in-loop CLOSED by later rulings (yes)'
EV = 'docs/dev/lanes/predfix142_evidence/predfix142_model.py'
LANE = '2026-12-02 (lane predfix142, review r142 %s; the predicate manager\'s dispositions)'

def rep(f, old, new):
    n = T[f].count(old)
    if n != 1: sys.exit('fix142_apply: %s: %d occurrences of %r' % (f, n, old[:90]))
    T[f] = T[f].replace(old, new)

def entry_span(f, tag):
    m = re.search(r'^## ' + re.escape(tag) + ' — .*$', T[f], re.M)
    if not m: sys.exit('fix142_apply: no entry %s in %s' % (tag, f))
    e = T[f].find('\n## ', m.end())
    return m.start(), (e + 1 if e >= 0 else len(T[f]))

FIELDS = r'^(slugs|rulings|rejected|readings|evidence|history):'
def add_to_field(f, tag, field, line):
    """append `line` as the last item of `field` in the entry `tag` (the field must exist)."""
    s, e = entry_span(f, tag); body = T[f][s:e]; L = body.split('\n')
    k = [i for i, l in enumerate(L) if l.startswith(field + ':')]
    if not k: sys.exit('fix142_apply: %s has no %s: field' % (tag, field))
    j = k[0] + 1
    while j < len(L) and not re.match(FIELDS, L[j]) and not (L[j] == '' and j == len(L) - 1):
        j += 1
    while j - 1 > k[0] and L[j - 1] == '': j -= 1
    L.insert(j, line); T[f] = T[f][:s] + '\n'.join(L) + T[f][e:]

def hist(f, tag, item, what):
    add_to_field(f, tag, 'history', '- ' + (LANE % item) + ': ' + what)

# ======================================================================== RULING-1: the quote boundary
sys.path.insert(0, HERE)
import add_rulings  # noqa: E402  (this lane's fixed copy)
words = {t: w for t, w, _ in add_rulings.entries()}
for f in ('core_details', 'library_details', 'parked_details'):
    for m in list(re.finditer(r'^- 2026-12-01 "(.*)" \(record: "(.*)"\)$', T[f], re.M)):
        q, title = m.group(1), m.group(2)
        if title in words and q != words[title] and '" Class:' in q:   # the defect only (a hand-joined wrap stays)
            T[f] = T[f].replace(m.group(0), '- 2026-12-01 "%s" (record: "%s")' % (words[title], title), 1)
for tag in ('core/labels/numbers', 'core/labels/numbers/in-loop', 'core/conditions/quantified/group'):
    hist('core_details', tag, 'RULING-1', 'the 2026-12-01 rulings item quoted `"1,2: yes."` and ran on into the record\'s '
         'Class line and the manager\'s re-examination paragraph (the extractor read to the entry\'s end); cut at his closing '
         'quote by the fixed extractor (docs/dev/lanes/predfix142_evidence/add_rulings.py).')

# ======================================================================== core.md
# GENFORM-5: a label no match can set (one-rule) -- a fixed outcome
rep('core', """- A test on a label no match can set draws a warning, not an error: it is a test that can never pass
  (`pcrec.test.never`, core/diagnostics/warnings).""",
"""- A test on a label no match can set draws a warning, not an error: its outcome is fixed, `pcrec.test.never` where it
  can never pass (`:` and `?:` alike: such a label has no value, core/conditions/form/optional-entry) and
  `pcrec.test.always` under `!` (core/diagnostics/warnings).""")
hist('core_details', 'core/labels/one-rule', 'GENFORM-5', 'the warning bullet said "a test that can never pass"; under `!` '
     'such a test can never fail, so it now says "its outcome is fixed" (`never` / `always`), as core/conditions/'
     'pass-start-read already did; `?:` named beside `:` (no value in the domain).')

# GENFORM-1 (domain), GENFORM-4 (one witness per entry): optional-entry
rep('core', """  A group question takes no entry (lib/counting/some), and a setting is never absent.
""", r"""  A group question takes no entry (lib/counting/some), and a setting is never absent.
- Its group's values, the DOMAIN (the manager's reading, put to him as absent-domain): the values the label holds in
  some match of the pattern, conditions excluded, never the group's language read alone; a label of several groups
  ranges over the values it holds at the read in some match, and a label no match can set has none, so `?:` on it
  never holds. A group narrowed by its context answers as its plain spelling (meaning-not-spelling): read alone, the
  first line's `\d` would meet `<5` and hold on `x` (the lines "A group narrowed by its context" and "The same
  labels, spelled plainly").
- Each entry is its own witness: two entries on one absent label may stand for two values, so `(h ?: <5) & (h ?: >7)`
  holds on `x` where `(h ?: <5 & >7)` never does (the manager's reading, from "Two tests may give one label different
  defaults", core/conditions/defaults; the lines "Two entries" and "One entry"). Inside one entry, one value
  (core/conditions/form/optional-edges).
""")
rep('core', """Inside a group question: modes: a compile error (`/(?<h>\\d);(?:(?<h>\\d);)*/ & some((h ?: "7"))`""",
r"""A group narrowed by its context: WHOLE `x` FAILS, `3x` FAILS, `7x` FAILS / SEARCHED `7x x` FAILS / FIND-ALL `7x 3x x` [] (`/(?:(?<h>\d)(?<=[5-9]))?x/ & (h ?: <5)`: h holds `5` to `9` in every match; `pcrec.test.never`)
The same labels, spelled plainly: WHOLE `x` FAILS, `3x` FAILS, `7x` FAILS / SEARCHED `7x x` FAILS / FIND-ALL `7x 3x x` [] (`/(?:(?<h>[5-9]))?x/ & (h ?: <5)`, `pcrec.test.never`)
Two entries: WHOLE `x` HOLDS, `3x` FAILS, `8x` FAILS / SEARCHED `3x x` `x`@1 / FIND-ALL `3x x 8x` [`x`@1, `x`@3, `x`@6] (`/(?<h>\d)?x/ & (h ?: <5) & (h ?: >7)`)
One entry: WHOLE `x` FAILS, `3x` FAILS, `8x` FAILS / SEARCHED `3x x` FAILS / FIND-ALL `3x x 8x` [] (`/(?<h>\d)?x/ & (h ?: <5 & >7)`, `pcrec.test.never`)
Inside a group question: modes: a compile error (`/(?<h>\d);(?:(?<h>\d);)*/ & some((h ?: "7"))`""")

# GENFORM-6 (ability), RULING-2 (c), GENFORM-3, GENFORM-8, EXAMPLES-3: optional-edges
rep('core', """- The absent case is a constant of the program, decided once at compile time: for a label against a set, the
  intersection of its group and the set; for a joint left part, the product of the parts' groups; for a computed
  value over finite groups, every value enumerated; over an unbounded group under arithmetic, a compile error asking
  for an explicit default (his "it will fail if it can't figure it out statically").""",
r"""- The absent case is a constant of the program, decided once at compile time over the absent parts' domains
  (core/conditions/form/optional-entry): for a label against a set, the intersection of its domain and the set, an
  unbounded group with no arithmetic included (settled by the manager, 2026-12-02; the line "An unbounded group, no
  arithmetic"); for a joint left part, the product of the parts' domains; for a computed value, the values it takes
  over them.
- Where the compiler cannot decide the absent case within the budget, the entry is a compile error asking for an
  explicit default: his "it will fail if it can't figure it out statically", drawn by ABILITY, not by the group's
  shape, as count's budget rule is (lib/counting/count; the manager's reading). No number is stated for the budget.
  A finite group may be over it (`\d{1,20}`) and an unbounded one decided: the line "Over an unbounded group" (a + 5
  is 5 or more over every numeral, so `<8` is met by a = 0 to 2, interval reasoning); a compiler that cannot decide
  it there refuses it.
- A `$` read in a `?:` set (`(h ?: <$a)`) is a compile error for now (the manager's reading, conservative-first; told
  to him): the absent case would depend on the match, not be a constant (in `/(?<a>\d)(?<h>\d)?x/`, on `0x` no digit
  is under a, on `5x` some is). The alternative, the absent case a compile-time function of the set's reads, would
  answer wherever the refusal now stands, changing no other answer.
- One absent label stands for ONE value across its occurrences in an entry (the manager's reading): `math.add($a,
  $a)` is even whatever value stands in (the line "One label read twice"). Naming a label in two entries of one
  condition is core/conditions/form's compile error, a different rule.
- An absent part ranges over the TEXTS its group can set (`\d\d`: `00` to `99`); their numeric reading is the number
  domain's (core/values/number-domain): `00` to `09` are no numbers, so `math.add` on them gives nothing (the
  manager's reading; the line "Two digits").""")
rep('core', """matched (regex's `(?<a>\\d?)`), and `math.add` on it gives nothing; the absent label is `[a = rx.digit]?` (a reading).""",
"""matched (regex's `(?<a>\\d?)`), and `math.add` on it gives nothing; the absent label is `[a = rx.digit]?` (a reading,
  told to him 2026-12-02).""")
rep('core', """Over an unbounded group: modes: a compile error (`/(?<a>\\d+)?x/ & (math.add($a, 5) ?: <8)`: the absent case cannot be decided; it asks for an explicit default).""",
r"""Over an unbounded group: WHOLE `x` HOLDS, `2x` HOLDS, `3x` FAILS, `02x` FAILS, `12x` FAILS / SEARCHED `3x x` `x`@1 / FIND-ALL `3x 2x x` [`x`@1, `2x`@3, `x`@6] (`/(?<a>\d+)?x/ & (math.add($a, 5) ?: <8)`: decided by an interval; a compiler that cannot decide it within the budget refuses it, asking for an explicit default)
An unbounded group, no arithmetic: WHOLE `x` HOLDS, `7x` HOLDS, `12x` FAILS, `07x` FAILS / SEARCHED `9x x` `x`@1 / FIND-ALL `9x 7x x` [`x`@1, `7x`@3, `x`@6] (`/(?<a>\d+)?x/ & (a ?: <8)`)
One label read twice: WHOLE `x` FAILS, `1x` FAILS, `2x` FAILS / SEARCHED `1x x` FAILS / FIND-ALL `1x x 2x` [] (`/(?<a>\d)?x/ & (math.add($a, $a) ?: 3)`: a + a is even, `pcrec.test.never`; one value per occurrence would hold on `x`, 1 + 2)
Two digits: WHOLE `x` HOLDS, `10x` HOLDS, `05x` FAILS, `11x` FAILS / SEARCHED `05x x` `x`@2 / FIND-ALL `05x 11x 10x x` [`x`@2, `x`@6, `10x`@8, `x`@12] (`/(?<a>\d\d)?x/ & (math.add($a, 5) ?: <16)`: absent, a = `10` serves; `05` is no number)
A read in the set: modes: a compile error for now (`/(?<a>\d)(?<h>\d)?x/ & (h ?: <$a)`: the absent case would differ between `0x` and `5x`; a reading)""")

# defaults: the domain
rep('core', """any value of h's group in
  the set serving (core/conditions/form/optional-general).""", """any value of h's domain in
  the set serving (core/conditions/form/optional-general; the domain: core/conditions/form/optional-entry).""")
hist('core_details', 'core/conditions/defaults', 'GENFORM-1', '"any value of h\'s group in the set serving" now says '
     '"h\'s domain", the values h holds in some match (the manager\'s reading, core/conditions/form/optional-entry).')

# GENFORM-5: the complement line's title
rep('core', 'Absent or outside: WHOLE `x` HOLDS, `3x` FAILS, `7x` HOLDS / SEARCHED `3x x 7x`',
    'Outside, or absent with a group value outside: WHOLE `x` HOLDS, `3x` FAILS, `7x` HOLDS / SEARCHED `3x x 7x`')

# RULING-4 (d): all-symbols
rep('core', '- "Every member" is every public member (a reading).',
    '- "Every member" is every member `.` reaches: on an imported file, what its `export(…)` selects (core/modules/export;\n  a reading).')
hist('core_details', 'core/modules/all-symbols', 'RULING-4 (d)', '"every public member" now "every member `.` reaches: on an '
     'imported file, what its `export(…)` selects" (export-choice made the export, not the `_` rule alone, what `.` reaches).')

# RULING-4 (e): conflicts
rep('core', '- In separate bindings the override entries handle a shared name.',
    """- Separate bindings bring a shared name twice, the two-spreads compile error (core/modules/all-symbols), unless
  explicit entries handle it: `_ := year` or a rename in one of them (nested-binding-list (2), applied here by the
  predicate manager's disposition of review r142).""")
hist('core_details', 'core/modules/conflicts', 'RULING-4 (e)', 'the bullet "In separate bindings the override entries '
     'handle a shared name" read as if two `{*} := import(…)` lines sharing a name were legal; under nested-binding-list '
     '(2) they are the two-spreads error unless explicit `_ :=` / rename entries handle the name.')

# RULING-3 (a), (c); RULING-2 (a): export
rep('core', """- Ruled: the choice is an explicit call, `pcrec.export(sel)` (`export(sel)` under `{*} := pcrec`); the selector is
  a pattern over the file's names (lib/builtin/export); `pcrec.export(pcrec.everything)` exports every name; a name""",
"""- Ruled: the choice is an explicit call, `pcrec.export(sel)` (`export(sel)` under `{*} := pcrec`);
  `pcrec.export(pcrec.everything)` exports every name; a name""")
rep('core', """  beginning with `_` is removed from any export AUTOMATICALLY, even when the selector matches it.
- What `.` reaches""", """  beginning with `_` is removed from any export AUTOMATICALLY, even when the selector matches it.
- The selector is a pattern matched whole over the file's names (the manager's reading, lib/builtin/export); one that
  selects no exportable name (`export("_x")`: only `_` names) is the selector's compile error (settled by the
  manager, 2026-12-02, from the ruled rules).
- What `.` reaches""")
rep('core', """- The expected library shape, his: helper bindings with chosen labels, then one binding that encapsulates them
  (`jsonl`), exported alone by `export("jsonl")`; the helpers need no `_` (lib/builtin/export).""",
"""- The expected library shape is his: helper bindings with chosen labels, then one binding that encapsulates them
  (`jsonl`); that it is exported alone by `export("jsonl")`, the documents' worked example, is the manager's reading;
  the helpers need no `_` (lib/builtin/export).""")
hist('core_details', 'core/modules/export', 'RULING-3 (a), (c), RULING-2', '"the selector is a pattern over the file\'s '
     'names" moved out of the "Ruled:" bullet into its own, marked the manager\'s reading (the record lists it among "The '
     'manager\'s readings"); "exported alone" marked the manager\'s reading (the shape is his); `export("_x")` stated the '
     'selector\'s compile error (record "%s", SETTLED).' % REC2)

# GENFORM-6, GENFORM-3: the errors table; GENFORM-5: the warnings table
rep('core', "`?:` on a computed value whose absent part's group is unbounded under arithmetic (it asks for an explicit default)",
    "`?:` whose absent case the compiler cannot decide within the budget (it asks for an explicit default); a `$` read in a `?:` set (for now)")
hist('core_details', 'core/diagnostics/errors', 'GENFORM-6, GENFORM-3', 'the `?:` row said "on a computed value whose '
     'absent part\'s group is unbounded under arithmetic" (a SHAPE); now "whose absent case the compiler cannot decide '
     'within the budget" (his "if it can\'t figure it out statically", by ability), and the `$` read in a `?:` set (for now).')
rep('core', '| a test that can never pass (a test on a label no match can set included); one that can never fail; at any polarity |',
    '| a test whose outcome is fixed: one that can never pass (a test on a label no match can set included, `:` and `?:` alike); one that can never fail; at any polarity |')
hist('core_details', 'core/diagnostics/warnings', 'GENFORM-5', 'the `pcrec.test.never` row now says "a test whose '
     'outcome is fixed" and names `:` and `?:` alike for a label no match can set (it has no value to stand in).')

# EXAMPLES-2: the in-loop witness
rep('core', 'WHOLE `3;;` FAILS, `3;` HOLDS / SEARCHED `3;;` `3;`@0 / FIND-ALL `3;; 7;3;` [`3;`@0, `7;3;`@4] (`/(?:(\\d)?;)*/ & ($1: <5)`)',
    'WHOLE `3;;` FAILS, `3;` HOLDS, `4;` HOLDS, `5;` FAILS / SEARCHED `3;;` `3;`@0 / FIND-ALL `3;; 7;3;` [`3;`@0, `7;3;`@4] (`/(?:(\\d)?;)*/ & ($1: <5)`)')
hist('core_details', 'core/labels/numbers/in-loop', 'EXAMPLES-2', 'the WHOLE witnesses `4;` HOLDS and `5;` FAILS added '
     'around the bound (the witnesses were 3 and 7 only, so a bound of 4 to 7 answered alike); no answer moved.')

# ======================================================================== library.md
rep('library', """Examples call every provided name bare, as if
imported; how a `module: ?` name is reached is open (core/modules/default-set/members).""",
"""Examples call every provided name bare, under
`{*} := pcrec` (core/modules/default-set); a `module: ?` name is reached through `pcrec` like every provided name
(core/modules/default-set/members).""")
rep('library', "`pcrec.export(sel)` exports the file's names the selector `sel` matches whole, less every name",
    "`pcrec.export(sel)` exports the file's names the selector `sel` selects (matched whole: the manager's reading), less every name")
rep('library', """one that matches no name is a compile error (the
  selector rule, lib/builtin/options/names; the manager's reading).""",
"""one that matches no name is a compile error (the
  selector rule, lib/builtin/options/names; the manager's reading), and so is one that selects no exportable name
  (`export("_x")`: only `_` names; settled by the manager, 2026-12-02, from the ruled rules).""")
rep('library', """- His expected library shape, the worked example: helpers with carefully chosen labels, then one binding that
  encapsulates them, exported alone:""",
"""- His expected library shape: helpers with carefully chosen labels, then one binding that encapsulates them; exported
  alone, the worked example (the manager's reading):""")
rep('library', """with `?:` it never rejects (the line "If present").""",
"""with `?:` it never rejects (the line "If present"),
  except on a label no match can set, which has no value (core/conditions/form/optional-entry).""")
rep('library', """(a placeholder: `(@x.year ?: capture("years"))`)""",
"""(a placeholder, `(@x.year ?: capture("years"))`, marked: as
  written it is no legal entry, an array read being no single value left of `:` (core/conditions/form/value-left)
  and a group question taking no entry)""")
hist('library_details', 'lib/builtin/export', 'RULING-2, RULING-3 (b), (c)', 'the statement\'s "matches whole" marked the '
     'manager\'s reading; "exported alone" marked the manager\'s reading (the shape is his); `export("_x")` stated the '
     'selector\'s compile error (record "%s", SETTLED); before: NOT STATED, UNDECIDED in the model.' % REC2)
hist('library_details', 'lib/structural/capture', 'GENFORM-5', '"with `?:` it never rejects" qualified: except on a '
     'label no match can set (an empty domain, core/conditions/form/optional-entry).')
hist('library_details', 'lib/structural/capture/add-on', 'EXAMPLES-4', 'the placeholder `(@x.year ?: capture("years"))` '
     'marked: as written no legal entry (an array read is no single value left of `:`; a group question takes no entry).')

# ======================================================================== parked.md (GENFORM-4)
rep('parked', """- `all` is retired (lib/counting/some); a one-string default and the optional entry `?:` are the author's
  controls on an absent label today (core/conditions/defaults, core/conditions/form/optional-entry).""",
"""- `all` is retired (lib/counting/some); a one-string default and the optional entry `?:` are the author's
  controls on an absent label today (core/conditions/defaults, core/conditions/form/optional-entry). `?:` already
  lets an absent label stand for any value of its domain (optional-general (a)), so what is left of this idea is
  the author's own set written out, with `?:`'s mechanism (the manager's reading).""")
rep('parked', """- The mark-in-none diagnostic the trigger names left the language with the per-part mark (the optional entry
  `?:` is a different, one-row test); the trigger reads as a first library-macro diagnostic wanted (details).""",
"""- The mark-in-none diagnostic the trigger names left the language with the per-part mark; the optional entry `?:`
  carries the mark's existential again, per entry over the label's domain, but stands in no group question, where
  mark-in-none lived; the trigger reads as a first library-macro diagnostic wanted (details).""")
hist('parked_details', 'parked/ideas/default-set', 'GENFORM-4', 'after optional-general (a), `?:` is the existential '
     '("some value would do") over the label\'s domain; the bullet now says so: what is left of the idea is an explicit set.')
hist('parked_details', 'parked/ideas/macro-warning', 'GENFORM-4', '"`?:` is a different, one-row test" was false after '
     'optional-general (a) (it is the dropped mark\'s existential, per entry); the bullet now says why mark-in-none still '
     'does not return (no `?:` in a group question).')

# ======================================================================== core_details.md: readings, rulings
# RULING-2: the 2026-12-02 entry at its four tagged pieces
CITE = '- 2026-12-02 (class: MANAGER, no owner words) %s (record: "' + REC2 + '")'
add_to_field('core_details', 'core/conditions/form/optional-entry', 'rulings', CITE % 'TOLD (2): where h\'s group can never '
             'match S, `(h ?: S)` never holds on an absent h (it held before), and the `!` identities hold only where the group '
             'meets S (resp. its complement); told to him, no objection recorded')
add_to_field('core_details', 'core/conditions/form/optional-edges', 'rulings', CITE % 'TOLD (1): `[a = rx.digit?]` is never '
             'absent, the absent label is `[a = rx.digit]?`; SETTLED: `?:` over an unbounded group with no arithmetic is the '
             'intersection case (decidable); QUEUED: how an explicit default is written inside a computed value')
add_to_field('library_details', 'lib/builtin/export', 'rulings', CITE % 'SETTLED from the ruled rules: `export("_x")` '
             'selects no exportable name, the selector compile error')
add_to_field('core_details', 'core/modules/default-set', 'rulings', CITE % 'SETTLED from default-imports (a): `math`, '
             '`assert`, `json` live in `pcrec` as `rx` does; folded next (not by this lane: their pieces keep `module: math`, '
             '`assert`, `json` until that fold)')

# RULING-4 (a), (b) + GENFORM-5: optional-entry readings
rep('core_details', """- (b) `h+`, `h*`, `(a?, b)` are compile errors for now — SUPPORTED as run (docs/dev/lanes/predfix86_evidence/ predfix86_model.py EDGES: `(h+: <5)`, `((a?, b): ..)`, `(h?: <5)` refused); optional-label-general asks it (core/conditions/form/optional-general).""",
"""- (b) `h+`, `h*`, `(a?, b)` are compile errors — SUPPORTED as run (docs/dev/lanes/predfix86_evidence/ predfix86_model.py EDGES: `(h+: <5)`, `((a?, b): ..)`, `(h?: <5)` refused); no longer "for now": optional-general (a) is ruled, and with `?:` there is no mark to generalise (core/conditions/form/optional-general).""")
rep('core_details', """- (c) `NOT (h ?: S)` has the answers of `(h: !S)` — SUPPORTED as run (docs/dev/lanes/predfold1123_evidence/ predfold1123_model.py OPTENTRY, READINGS).""",
"""- (c) `NOT (h ?: S)` has the answers of `(h: !S)` — SUPPORTED as run (docs/dev/lanes/predfold1123_evidence/ predfold1123_model.py OPTENTRY, READINGS) before optional-general (a); since it, wherever h's domain meets S (core/conditions/form/optional-entry; record "%s", TOLD (2)).""" % REC2)
rep('core_details', """- (the empty pass) on a loop whose body can match empty, `?:` never rejects and an "if present" request returns unset""",
"""- (the empty pass) on a loop whose body can match empty, `?:` holds on the absent label wherever its domain meets S (before optional-general (a): never rejects) and an "if present" request returns unset""")
add_to_field('core_details', 'core/conditions/form/optional-entry', 'readings',
    '- the DOMAIN of an absent part is the values the label holds in some match of the pattern, conditions excluded '
    '(the manager\'s reading, put to him as absent-domain) — SUPPORTED as run for the pair (%s DOMAIN142: the domain '
    'computed from each pattern through libpcre2, `5` to `9` for both; the two printed lines alike); the group-alone '
    'reading parts them on `x` (HOLDS against FAILS).' % EV)
add_to_field('core_details', 'core/conditions/form/optional-entry', 'readings',
    '- each entry is its own witness: `(h ?: <5) & (h ?: >7)` holds on `x`, `(h ?: <5 & >7)` never (the manager\'s reading) '
    '— SUPPORTED as run (%s ONEWIT142).' % EV)
hist('core_details', 'core/conditions/form/optional-entry', 'GENFORM-1, GENFORM-4, GENFORM-5, RULING-2, RULING-4 (a), (b)',
     'the domain named (a bullet, the manager\'s reading; the lines "A group narrowed by its context" and "The same '
     'labels, spelled plainly"); one witness per entry (a bullet; the lines "Two entries" and "One entry"); the readings '
     '(b), (c) and the empty pass brought up to optional-general (a); the 2026-12-02 MANAGER entry cited. The refined '
     '`?:` is the existential the dropped mark carried ("some value the label could hold"), per entry over the domain; '
     'the retired questions it re-opens are one-witness (stated here), match-context / domain-scope (the domain, asked '
     'as absent-domain) and zero-pass-empty (a `$` read in the set: core/conditions/form/optional-edges).')

# optional-edges readings + history
rep('core_details', """- DRAFT (this lane): `[a = rx.digit?]` labels `\\d?`, so a is never absent (the empty text when no digit; `math.add` on it gives nothing); the absent label is `[a = rx.digit]?` — SUPPORTED as regex's reading of `(?<a>\\d?)` (docs/dev/lanes/predfold1202b_evidence/predfold1202b_model.py OPTIONAL1202B, libpcre2); not put to him. His example never holds under either reading.""",
"""- DRAFT (lane predfold1202b): `[a = rx.digit?]` labels `\\d?`, so a is never absent (the empty text when no digit; `math.add` on it gives nothing); the absent label is `[a = rx.digit]?` — SUPPORTED as regex's reading of `(?<a>\\d?)` (docs/dev/lanes/predfold1202b_evidence/predfold1202b_model.py OPTIONAL1202B, libpcre2); TOLD to him 2026-12-02 (record "%s"), not ruled. His example never holds under either reading.""" % REC2)
for r in ['- the compile error is drawn by ABILITY within the budget, count\'s shape (the manager\'s reading, his "it will fail '
          'if it can\'t figure it out statically") — SUPPORTED for the printed `\\d+` line (%s ABILITY142: decided by an '
          'interval, a + 5 >= 5; the line reproduced over canonical numerals 0 to 999); the budget has no number (UNTESTABLE).' % EV,
          '- a `$` read in a `?:` set is a compile error for now (the manager\'s reading, conservative-first) — SUPPORTED as '
          'the reason is run (%s READSET142: absent h answers FAILS on `0x`, HOLDS on `5x`, no constant serves).' % EV,
          '- one absent label, one value across its occurrences in an entry (the manager\'s reading) — SUPPORTED as run (%s '
          'ONEVAL142: `math.add($a, $a) ?: 3` holds nowhere; per occurrence it would hold on `x`).' % EV,
          '- an absent part ranges over its group\'s texts, numbers by the number domain (the manager\'s reading) — SUPPORTED '
          'as run (%s DOMAIN142: `\\d\\d` absent, `05` no number; the line "Two digits").' % EV]:
    add_to_field('core_details', 'core/conditions/form/optional-edges', 'readings', r)
hist('core_details', 'core/conditions/form/optional-edges', 'GENFORM-3, GENFORM-6, GENFORM-8, EXAMPLES-3, RULING-2',
     'the absent case over the DOMAINS; the compile-error rule restated by ability within the budget (before: "over an '
     'unbounded group under arithmetic, a compile error"); the line "Over an unbounded group" moved from a compile error to '
     'its answers (decided by an interval); new lines "An unbounded group, no arithmetic" (the SETTLED intersection case), '
     '"One label read twice", "Two digits", "A read in the set"; the 2026-12-02 MANAGER entry cited.')

# RULING-4 (c): quantified/group
rep('core_details', """- open in the draft §R.8 ("condition-group"); never put to the owner (`grep -c condition-group` on the record: 0).""",
"""- open in the draft §R.8 ("condition-group"); put to the owner 2026-12-01 and ruled (a) (record "%s").""" % CG)

# GENFORM-5: the complement readings, the record De Morgan; the family's rejected line
rep('core_details', """- `(h: ~S)` present and outside; `(h ?: ~S)` absent or outside; `!(h: S)` = `(h ?: ~S)` — SUPPORTED (READINGS11 r-entries over 11 states; SPECLINES).""",
"""- `(h: ~S)` present and outside; `(h ?: ~S)` outside, or absent with a domain value outside S; `!(h: S)` = `(h ?: ~S)` wherever the domain has a value outside S — SUPPORTED (READINGS11 r-entries over 11 states; SPECLINES) before optional-general (a), which qualified the absent case (record "%s", TOLD (2)).""" % REC2)
rep('core_details', """- a record stays a product of sets: `!(a: S, b: T)` = `(a ?: ~S) | (b ?: ~T)` — SUPPORTED (READINGS11 r-record, 121 states).""",
"""- a record stays a product of sets: `!(a: S, b: T)` = `(a ?: ~S) | (b ?: ~T)` — SUPPORTED (READINGS11 r-record, 121 states) before optional-general (a); since it, only where each domain has a value outside its set: NOT SUPPORTED in general (%s IDENT142: `/(?<a>\\d)?,(?<b>\\d)?/`, S = T = `/\\d/`, the left HOLDS on `,`, the right never).""" % EV)
rep('core_details', """the complement after `:` writes them (`(h: ~S)` present and outside, `(h ?: ~S)` absent or outside: "0 of 11 differ", the PROPOSAL entry's run 1).""",
"""the complement after `:` writes them (`(h: ~S)` present and outside, `(h ?: ~S)` absent or outside at that ruling, now outside or absent with a domain value outside S: "0 of 11 differ", the PROPOSAL entry's run 1).""")
hist('core_details', 'core/filters/complement', 'GENFORM-5', 'the line "Absent or outside" retitled "Outside, or absent '
     'with a group value outside" (true for `\\d` against `~<5`, not in general); the readings brought up to optional-general (a).')
hist('core_details', 'core/filters/family', 'GENFORM-5', 'the rejected line\'s "(h ?: ~S) absent or outside" dated to its '
     'ruling and qualified (optional-general (a)).')

if '--apply' in sys.argv:
    for k, v in FILES.items(): open(v, 'w', encoding='utf-8').write(T[k])
    print('fix142_apply: written')
else:
    print('fix142_apply: dry run, every replacement found once')
