#!/usr/bin/env python3
r"""details_fold.py -- lane predfix151: the DETAILS edits for review r151's ruled dispositions (run once, after
fold.py). Each replacement must match the stated count; each added item lands at the end of its field. Run from the
worktree root: python3 -I -B <this file>"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
DP = os.path.join(ROOT, 'docs', 'design', 'predicates')
T = {n: open(os.path.join(DP, n + '.md'), encoding='utf-8').read() for n in ('core_details', 'library_details', 'parked_details')}
FILE = {'core': 'core_details', 'lib': 'library_details', 'parked': 'parked_details'}
def rep(f, old, new, n=1):
    c = T[f].count(old)
    if c != n: sys.exit('details_fold.py: %s: expected %d, found %d: %r' % (f, n, c, old[:90]))
    T[f] = T[f].replace(old, new)
FIELDS = ('slugs', 'rulings', 'rejected', 'readings', 'evidence', 'history')
def span(tag):
    f = FILE[tag.split('/')[0]]; t = T[f]
    m = re.search(r'^## ' + re.escape(tag) + ' — .*$', t, re.M)
    if not m: sys.exit('details_fold.py: no entry ' + tag)
    e = t.find('\n## ', m.end()); e = len(t) if e < 0 else e
    return f, m.start(), e
def add(tag, field, item):
    """append `item` as the last line of `field` in tag's entry"""
    f, s, e = span(tag); seg = T[f][s:e]
    lines = seg.split('\n'); i = [k for k, l in enumerate(lines) if l.startswith(field + ':')]
    if len(i) != 1: sys.exit('details_fold.py: %s has %d %s: lines' % (tag, len(i), field))
    k = i[0] + 1
    while k < len(lines) and not any(lines[k].startswith(x + ':') for x in FIELDS): k += 1
    while k > i[0] + 1 and not lines[k - 1].strip(): k -= 1
    lines.insert(k, item)
    T[f] = T[f][:s] + '\n'.join(lines) + T[f][e:]
def slug(tag, s):
    f, a, e = span(tag); seg = T[f][a:e]
    m = re.search(r'^slugs:(.*)$', seg, re.M); v = m.group(1).strip()
    v = s if v in ('', '-', 'none') else v + ' ' + s
    T[f] = T[f][:a] + seg[:m.start()] + 'slugs: ' + v + seg[m.end():] + T[f][e:]

TD = '2026-12-02 OWNER DISCUSSION — bare-name-conditions: his word "placement" (the group as labelled where it is set)'
TM = '2026-12-02 MANAGER — review r151 (predfold1202h): dispositions ruled; reading (3) withdrawn; label-rhs-binding and clash-spread-names to ask'
HIS = ('"bare name-conditions. please provide a table of label contexts. when is it what using your leans. my read: a bare label is a placement now only in a condition left of :." '
       'and "your understanding of "placement" is different than mine. placement to me is the group as labeled in the place it is set. your table reads it as the pattern"')
def td(tag, why): add(tag, 'rulings', '- 2026-12-02 (class: DISCUSSION) %s (record: "%s"); %s' % (HIS, TD, why))
def tm(tag, why): add(tag, 'rulings', '- 2026-12-02 (class: MANAGER, no owner words) (record: "%s"); %s' % (TM, why))
H = '- 2026-12-02 (lane predfix151, review r151 %s; record "%s"): %s'
def hist(tag, items, what): add(tag, 'history', H % (items, TM, what))

# ---- in-range record entries, cited at every tag their `tags:` lines name ----
td('core/labels/paths/placed-part', 'his placement is the labelled group where it is set; this piece\'s place and placed part (a part\'s pattern put in position) keep their words, and the documents do not use placement for that sense (the census: docs/dev/lanes/predfix151_evidence/predfix151_model.py PLACEMENT151); cited, no meaning moved')
td('lib/builtin/pattern', 'the manager\'s reading: in his terms his read and the manager\'s table agree, left of `:` a bare label is the placement (the group where it is set, its match) and everywhere else its pattern; the value side and the own-name cells are asked as bare-name-conditions, pending')
td('core/conditions/form', 'his read, left of `:` a bare label is the placement; the cells still open (a bare name only a label on the value side; a label\'s own name inside its own setting, left of `:` or on the value side) marked pending bare-name-conditions in the piece')
tm('core/labels/paths/placed-part', 'F10: a bare label is the one-step path, so this piece\'s rule on the labels inside a placed part (they come with it, behind its gate) reaches a bare label\'s copy (a reading, told); the manager\'s reading (3) on a bare label\'s copy WITHDRAWN as contradicting it')
tm('lib/builtin/pattern', 'F1 ASK label-rhs-binding (pending; the written-out lines marked); F2 a label written in the definition; F4 what a bare label shares with PCRE\'s call and where it differs; F8 readings; F9 the three edges; F10 reading (3) WITHDRAWN; F11 plan lines and F12 (a) in the readings')
tm('core/modules/default-set', 'F2 a label written in the definition; F3 the clause on a binding this line brings marked a reading; ASK clash-spread-names (pending)')
tm('core/labels/paths', 'F1: his `[=year]` read `[year = year]` and the four-forms row `[=A]` marked contradicted pending label-rhs-binding (the written-out `[A = A]` is by the letter both the clash and own-name recursion)')

# ---- slugs ----
slug('lib/builtin/pattern', 'label-rhs-binding')
slug('core/modules/default-set', 'clash-spread-names')
slug('core/conditions/form', 'bare-name-conditions')

# ---- F6: the stale details items that state a rule ----
rep('library_details', 'queued as bare-label-pattern (not asked)', 'queued as bare-label-pattern (not asked) [RULED 2026-12-02 by bare-label-pattern: a bare label in pattern position is `pattern(x)`, the item below]')
rep('core_details', 'queued as bare-label-pattern (not asked)', 'queued as bare-label-pattern (not asked) [RULED 2026-12-02 by bare-label-pattern: a bare label in pattern position is `pattern(x)`, lib/builtin/pattern]')
rep('core_details', 'the point-scope rule; rx-skip-scope OPEN)', 'the point-scope rule; rx-skip-scope OPEN [RULED 2026-12-02 by rx-skip-scope (a): the RULED item beside it])')
# noted in passing (the entries touched): the namespace-construction "queued" lines
rep('library_details', 'queued as namespace-construction (not asked)', 'queued as namespace-construction (not asked) [RULED 2026-12-02 by namespace-construction (a), the item below]', 2)
rep('core_details', 'queued as namespace-construction (not asked)', 'queued as namespace-construction (not asked) [RULED 2026-12-02 by namespace-construction (a), the item below]')
# ---- F7 ----
rep('core_details', 'with his asked wording "the skip in this literal stops at its edge"', 'with the wording of option (a) as asked, the manager\'s, "the skip in this literal stops at its edge"')
hist('core/diagnostics/warnings', 'F7', 'the history item of rx-skip-scope\'s row said "his asked wording"; the wording is the manager\'s, in option (a)')
# ---- F5 ----
OLD5 = 'an exported binding whose value is a module staying a module, read through by paths (`lib.rx.digit`)'
for f, n in (('library_details', 2), ('core_details', 1), ('parked_details', 1)):
    rep(f, OLD5, OLD5 + ' (the reading inside (a), taken with it; his words do not address it)', n)
rep('library_details', '(the manager\'s reading, record "2026-12-02 OWNER RULING — namespace-construction: (a) now (a file per namespace, re-exported); (b) probably later") — RULED (namespace-construction (a));',
    '(the manager\'s reading inside option (a) as asked, record "2026-12-02 OWNER RULING — namespace-construction: (a) now (a file per namespace, re-exported); (b) probably later") — TAKEN WITH (a), a reading (his words do not address it; review r151 F5);')
for tag in ('lib/builtin/export', 'lib/builtin/import', 'core/modules/map'):
    hist(tag, 'F5', 'a module member staying a module marked the reading inside (a), taken with it (before: "the manager\'s reading, now the ruled mechanism" at export, unmarked at import and map); the "queued (not asked)" item marked RULED')

# ---- lib/builtin/pattern ----
rep('library_details', '(3) the placed copy sets no labels, as PCRE (folded as a reading);', '(3) the placed copy sets no labels, as PCRE (folded as a reading; WITHDRAWN by the r151 item below);')
rep('library_details', '- a bare label is `(?&x)` in effect, and the placed copy sets no labels, as PCRE discards a call\'s captures (the manager\'s reading (3), record',
    '- WITHDRAWN (review r151 F10): a bare label is `(?&x)` in effect, and the placed copy sets no labels, as PCRE discards a call\'s captures (the manager\'s reading (3), record')
P = 'docs/dev/lanes/predfix151_evidence/predfix151_model.py'
for r in (
    '- (r151 F10) the labels inside a bare label\'s copy come with it, behind its gate (core/labels/paths/placed-part, a bare label the one-step path; the manager\'s reading, told); a bare read never passes that gate, so `[x = /(?<d>\\d)/] .. x & (d: <5)` reads the group\'s `d`: WHOLE `37` HOLDS, `73` FAILS / SEARCHED `73 37` `37`@3 / FIND-ALL `37 73 41` [`37`@0, `41`@6] — SUPPORTED as run (%s PLACED151, python3 -I re, and libpcre2 `(?<x>(?<d>\\d))(?&x)` as PCRE\'s contrast, equal here); the answer under the copy\'s `d` (the last mention) would be `37` FAILS, `73` HOLDS. Residue: core/labels/rule/gates names a gate as a crossing into ANOTHER definition\'s text; a bare label\'s copy crosses none, so its gate is placed-part\'s, by the F10 reading (this lane\'s application). The capture witness `(?<x>(?<d>\\d)+),(?&x)` on `12,345` (rc 3, d = `2`) re-run as PCRE\'s contrast only.' % P,
    '- (r151 F10) `[y = x]` then `y.d` reads the copy\'s labels — UNTESTED (a reading, not run).',
    '- (r151 F4) what a bare label shares with PCRE\'s call (the pattern, not the text; the flags where the group is written; a `::` kept inside) and where it differs — RUN as PCRE\'s contrast (%s CALL151, libpcre2 both option sets): `(?<x>ab),(?i)(?&x)` WHOLE `ab,AB` FAILS where pcrec places `(?<x>ab),(?i:ab)`, HOLDS (the line "No flag at the group"); `(?J)(?:(?\'x\'a)|(?\'x\'b))(?&x)` WHOLE `ab` FAILS, `ba` HOLDS, `aa` HOLDS (the call takes the first group; the union of the two patterns would take `ab`).' % P,
    '- (r151 F8) a bare label nested in a group that is itself placed is resolved statically, its pattern, not a call; any label cycle and a forward use are recursion, under construction, never illegal — the manager\'s readings, told; PCRE allows a forward call, `(?&x),(?<x>\\d+)` WHOLE `12,345` HOLDS (%s EDGES151).' % P,
    '- (r151 F9) the edges of own-name recursion — RUN in PCRE (%s EDGES151, both option sets): `(?<x>a(?<=(?&x))?b)` a compile error, "length of lookbehind assertion is not limited"; `(?<x>(?&x)a|b)` on `ba` the run-time error "nested recursion at the same subject position".' % P,
    '- PLAN (r151 F9) binding-own-name: a binding naming itself, `A := "a" .. A? .. "b"`, not stated beside the parameterised-recursion row; to ask when recursion\'s meaning is built.',
    '- PLAN (r151 F11) a bare label in pattern position, site by site (this lane\'s drafts of the manager\'s readings, UNTESTED): in a hole `${x}` UNDECIDED (core/holes/value calls a hole\'s content the value side), to ask later as bare-name-in-hole; as an rx-typed argument (`occurrences(x)`, `contains(x)`) pattern position, so `pattern(x)`; a bare name of a label the definition does not write is label-reference\'s compile error, never a placed copy.',
    '- (r151 F12 (a)) a bare label as the one-step path of core/labels/paths/placed-part, one self-containment rule and one label rule — the unification TAKEN by F10 (a reading, told).',
):
    add('lib/builtin/pattern', 'readings', r)
add('lib/builtin/pattern', 'evidence', P + ' PLACED151, CALL151, EDGES151, F1_151, F2_151 (review r151\'s dispositions)')
hist('lib/builtin/pattern', 'F1, F2, F4, F8, F9, F10, F11, F12', 'the bullets bare-label-pattern and bare-label-clash say "a label written in the definition (a part label or a named group; the manager\'s reading of the ruled words)" (before: "a label of the definition"), the clash bullet gains label-rhs-binding (pending); the bullet "A bare label is PCRE\'s subroutine call `(?&x)` in effect … The placed copy sets no labels, as PCRE discards a call\'s captures: label the placement to read anything (the manager\'s reading; the line …)" became two: what a bare label shares with PCRE\'s call and where it differs (F4), and the labels inside the copy by placed-part (F10, reading (3) withdrawn); a bullet for F8\'s readings; the own-name bullet gains its three edges (F9); a line "A label read beside the copy"')

# ---- core pieces touched ----
add('core/labels/paths/placed-part', 'readings', '- (r151 F10) the labels inside the placed part reach a bare label\'s copy, a bare label the one-step path (the manager\'s reading, told): a bare read beside it reads the group\'s own setting (gate-beside-optional) — RUN for the bare label (lib/builtin/pattern, the line "A label read beside the copy"; %s PLACED151); for a path through a binding still UNTESTED.' % P)
hist('core/labels/paths/placed-part', 'F10', 'no line moved here; the rule cited from lib/builtin/pattern for a bare label\'s copy (the manager\'s reading (3) withdrawn there)')
hist('core/labels/paths', 'F1', 'his `[=year]` and its run as `[A = A]` marked "contradicted pending label-rhs-binding"; the four-forms table row `[=A]` (core/labels/export) likewise; no answer moved')
hist('core/labels/paths/argument-default', 'F1', 'five written-out lines ("Written out", "Alone first, written out", the three "From outside, written out" lines) marked "(contradicted pending label-rhs-binding)", their answers kept; a bullet "Pending label-rhs-binding"')
hist('core/labels/paths/shorthand-outside', 'F1', 'four written-out lines (the three "From outside, written out" lines, "From a binding that uses the caller, written out") marked "(contradicted pending label-rhs-binding)", their answers kept')
add('core/labels/paths/argument-default', 'readings', '- (r151 F1) the written-out `[A = A]` (a bare `A` right of a label slot\'s `=`, A a binding in scope) is by the letter both bare-label-clash and own-name recursion; the review\'s lean, a bare name in a label slot\'s right-hand side that names a binding in scope is the binding — PENDING label-rhs-binding (asked); the nine lines keep their answers (%s F1_151).' % P)
add('core/modules/default-set', 'readings', '- (r151 F3) "one this line brings included": a name the `{*}` line brings counts as a binding in scope for the clash — a reading, PENDING clash-spread-names (asked; the critic\'s lean: names spread in lose to the label, own bindings and parameters clash); its cost: under `{*} := pcrec` a label named like a first-level name can never be placed bare, and a name a library adds later turns a working program into a compile error.')
hist('core/modules/default-set', 'F2, F3', 'the shadow bullet says "a label written in the definition (a part label or a named group; the manager\'s reading of the ruled words)" (before: "a label of the definition"); "one this line brings included" marked "(a reading, pending clash-spread-names)"')
hist('core/modules/all-symbols', 'F3', 'a name a library adds later "can start a warning, or in pattern position the clash error (core/modules/default-set; pending clash-spread-names)" (before: "can start a warning")')
hist('core/diagnostics/errors', 'F2, F8', 'the clash row says "a label written in the definition (a part label or a named group; the manager\'s reading)" (before: "a label of the definition"); the UNDER CONSTRUCTION bullet adds a cycle of labels and a bare label used before its group (the manager\'s readings)')
hist('core/labels/flow', 'F7', 'the own-name bullet said "never a label outside set after", which fused his two alternatives; now "never a name outside it, with x set only after"')
hist('core/spellings/syntax-summary', 'F2', 'exception 2 says "a label written in the definition (a part label or a named group; the manager\'s reading)" (before: "a label of the definition")')
hist('core/conditions/form', 'bare-name-conditions', 'a bullet "Pending bare-name-conditions (asked)" with his read quoted')
hist('core/modules/names', 'F6', 'the item stating "a name only a label there is a compile error … queued as bare-label-pattern (not asked)" marked RULED')
hist('core/patterns/no-go-back', 'F6', 'the reading stating "rx-skip-scope OPEN" marked RULED')

# ---- parked: F12 (b), (c), (d) ----
PE = '''
## parked/ideas/recursion-kinds — Recursion as one property of a definition
slugs: -
rulings:
rejected:
readings:
- (review r151 F12 (b), the GENFORM lens) recursion as one property of a definition, bounded (unrolled, regular, the DFA's) or subject-dependent (the VM's), whatever spells it — PARKED with the critic's trigger "the first `json` member that nests" (the manager's PLAN, record "%(tm)s"); UNTESTED.
evidence: %(p)s PLAN151 (the piece, its trigger and source present)
history:
- 2026-12-02 (lane predfix151, review r151 F12 (b); record "%(tm)s"): a new parked piece.

## parked/ideas/namespace-node — A namespace is one map node, however built
slugs: -
rulings:
rejected:
readings:
- (review r151 F12 (c), the GENFORM lens) a namespace is a map node however built; core/modules/map's "a member whose value is a module stays a module" already makes a map-valued export a one-file sub-namespace for pattern-valued members; the edges (file-name collisions between libraries, import cycles, a library `rx` hiding pcrec's `rx`) unstated — PARKED with the critic's trigger "the first library with two sub-namespaces sharing a helper" (the manager's PLAN); UNTESTED.
evidence: %(p)s PLAN151
history:
- 2026-12-02 (lane predfix151, review r151 F12 (c); record "%(tm)s"): a new parked piece.

## parked/ideas/skip-warning-site — Where the skip-in-a-literal warning fires
slugs: -
rulings:
rejected:
readings:
- (review r151 F12 (d), the GENFORM lens) the `(*SKIP)` warning's site: per literal or per use; a library literal used alone by the user; whether `sys.warn.off` reaches it — PARKED with the critic's trigger "the first library literal carrying `(*SKIP)`" (the manager's PLAN); UNTESTED.
evidence: %(p)s PLAN151
history:
- 2026-12-02 (lane predfix151, review r151 F12 (d); record "%(tm)s"): a new parked piece.
''' % {'tm': TM, 'p': P}
T['parked_details'] = T['parked_details'].rstrip('\n') + '\n' + PE
for n_, t in T.items():
    open(os.path.join(DP, n_ + '.md'), 'w', encoding='utf-8').write(t)
print('details_fold.py: done')
