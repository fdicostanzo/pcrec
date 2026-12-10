#!/usr/bin/env python3
r"""fold.py -- lane predfix152's fold of review r152's ruled dispositions (A1-A7) and the owner's ruling
one-kind-per-name, run ONCE at the cut 2d53b18cd (lane/pred-rev28). Every base edit is an exact replacement that must
match once; every details item names its record entry; a base sentence replaced is quoted verbatim in the history.
Run from anywhere: python3 -I -B <this file>.  Historical after the lane's first commit; never re-run.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
DP = os.path.join(ROOT, 'docs', 'design', 'predicates')
F = {n: open(os.path.join(DP, n + '.md'), encoding='utf-8').read() for n in
     ('core', 'library', 'parked', 'core_details', 'library_details', 'parked_details')}
MGR = '2026-12-03 MANAGER — review r152 (predfold1203): dispositions ruled; one-kind-per-name to ask'
OKPN = '2026-12-03 OWNER RULING — one-kind-per-name: yes (a binding may not be made where a label of its name is set; in any scope a name has one kind)'
WORDS = "one-kind-per-name: yes. I can't think of a legitimate need for shadowing names"
HIST = {}   # tag -> [history items]

def rep(f, old, new, tag=None, why=None):
    n = F[f].count(old)
    assert n == 1, (f, n, old[:80])
    F[f] = F[f].replace(old, new, 1)
    if tag:
        HIST.setdefault(tag, []).append('%s; until then, verbatim: "%s"' % (why, ' '.join(old.split())))

def entry_span(det, tag):
    m = re.search(r'^## ' + re.escape(tag) + ' — ', F[det], re.M); assert m, tag
    e = F[det].find('\n## ', m.end()); return m.start(), (e + 1 if e > 0 else len(F[det]))

FIELDS = ('slugs', 'rulings', 'rejected', 'readings', 'evidence', 'history')
def add(det, tag, field, item):
    """append `item` (one line) at the end of `field` in the entry of `tag`"""
    s, e = entry_span(det, tag); seg = F[det][s:e]
    k = re.search(r'^%s:' % field, seg, re.M); assert k, (tag, field)
    nxt = [m.start() for m in re.finditer(r'^(%s):' % '|'.join(FIELDS), seg, re.M) if m.start() > k.start()]
    at = nxt[0] if nxt else len(seg.rstrip('\n')) + 1
    if not nxt: item_txt = item + '\n'; seg = seg.rstrip('\n') + '\n' + item_txt + '\n'
    else: seg = seg[:at] + item + '\n' + seg[at:]
    F[det] = F[det][:s] + seg + F[det][e:]

def mark(det, tag, old, new):
    s, e = entry_span(det, tag); seg = F[det][s:e]
    assert seg.count(old) == 1, (tag, seg.count(old), old[:60])
    F[det] = F[det][:s] + seg.replace(old, new, 1) + F[det][e:]

def det_of(tag): return {'core': 'core_details', 'lib': 'library_details', 'parked': 'parked_details'}[tag.split('/')[0]]

# ======================= BASE: core.md =======================
rep('core', "A part label written in the definition with the binding's own name wins, with the hide-label warning.",
    "A part label set to the binding's own name is a compile error (ruled, label-rhs-binding and one-label-rule: core/labels/paths/argument-default).",
    'core/labels/paths/binding-prefix', '2026-12-03 (lane predfix152, review r152 A2; record "%s"): the last sentence of the bullet "The name reaches the UNLABELLED uses only" restated to the compile error (label-rhs-binding, one-label-rule); no printed line moved' % MGR)

rep('core', "- With no label ever set to a binding's name, the clash rule (bare-label-clash, lib/builtin/pattern) keeps only names that enter scope from outside the definition (the manager's reading); the names `{*}` spreads are bindings (clash-spread-names, core/modules/default-set), so a label set to one is this error too. Own-name recursion is unchanged where no binding of the name exists (the manager's reading).",
    "- Ruled (one-kind-per-name): in any scope a name has one kind, so a binding made where a label of its name is set is a compile error too (`[x = /\\d+/] .. \",\" .. /${ x := /\\w/ ; x }/`; its message names the label and asks to rename the binding: the manager's reading); a bare name is never both a label and a binding, and the clash rule (bare-label-clash, lib/builtin/pattern) has no case left (the manager's reading). The names `{*}` spreads are bindings (clash-spread-names, core/modules/default-set), so a label set to one is this error too. A symbol `->l` is the label its body sets, not a binding at that setting; an unmarked parameter set as a label is label-needs-mark's error, this rule's row with the mark's message (core/operators/bindings/label-needs-mark; the manager's readings). Own-name recursion is unchanged where no binding of the name exists (the manager's reading).",
    'core/labels/paths/argument-default', '2026-12-03 (lane predfix152, review r152 A1, A3, A4 (a); records "%s" and "%s"): the clash-population bullet restated: one-kind-per-name (ruled), the clash rule with no case left, the symbol and the unmarked parameter (the manager\'s readings, A1); no printed line moved' % (MGR, OKPN))

rep('core', """- An undeclared name that is not a label is a compile error with a suggestion (for a standard name: `{*} := pcrec`
  or `pcrec.NAME`); a binding that hides a label
  draws a warning (`pcrec.label.hidden`), and `$x` still reaches the label; in pattern position and on the value side of `:` a bare label with no
  binding of its name is `pattern(x)`, and with one the compile error (ruled, lib/builtin/pattern; the value side: bare-name-conditions). Since label-reference only the labels a
  definition itself writes can meet a binding's name, so it fires on a label written in the definition against a
  binding of the same name whose scope does not reach the label's setting, a hole's own binding its one case
  today (set in the binding's scope, a `{*} := sys.import(…)` name included, it is the one-label-rule compile error;
  core/modules/all-symbols) (a reading, the manager's, on his observation that "The textually visible rules solves
  a problem of a label from a binding reference hiding another binding").""",
    """- An undeclared name that is not a label is a compile error with a suggestion (for a standard name: `{*} := pcrec`
  or `pcrec.NAME`). In any scope a name has one kind (ruled, one-kind-per-name): a label set to the name of a binding
  in scope is a compile error however it is set (one-label-rule, core/labels/paths/argument-default), and so is a
  binding made where a label of its name is set (a hole's own binding, `/${ x := /\\w/ ; x }/` beside `[x = …]`); in
  pattern position and on the value side of `:` a bare label is `pattern(x)` (ruled, lib/builtin/pattern; the value
  side: bare-name-conditions).
- A program's bindings are its namespace: each is in scope over the whole program, before its own line as after, a
  `{*} := sys.import(…)` name included; a hole's own binding is in scope inside its hole only (the manager's readings).""",
    'core/operators/statements', '2026-12-03 (lane predfix152, review r152 A4 (b); records "%s" and "%s"): the name-resolution bullet restated: the hide-label warning `pcrec.label.hidden` has no case left (its one case, a hole\'s own binding, is the one-kind-per-name compile error) and leaves the bullet; a new bullet states a program binding\'s scope (the manager\'s reading, a details-only premise until then)' % (MGR, OKPN))

rep('core', "- The rule on a binding that hides a label applies to each bound name.",
    "- One kind per name applies to each bound name: a name bound where a label of it is set is a compile error (ruled, one-kind-per-name: core/operators/statements).",
    'core/modules/binding-list', '2026-12-03 (lane predfix152, review r152 A3; record "%s"): the hiding bullet restated to one-kind-per-name' % OKPN)
rep('core', """literal). That the hide-label warning is where the two name spaces meet is the manager's addition (a reading),
  qualified by his caveat.""",
    """literal). Where the two name spaces meet a name has one kind in any scope (ruled, one-kind-per-name), qualified
  by his caveat.""",
    'core/modules/binding-list', '2026-12-03 (lane predfix152, review r152 A3; record "%s"): the two-lists bullet\'s last sentence restated (the hide-label warning has no case left)' % OKPN)

rep('core', "it can break a program that used `{*}`: a label set to that name, or a bare name in pattern position, becomes a compile error (ruled, clash-spread-names:",
    "it can break a program that used `{*}`: a label set to that name (`[range = …]`, `(?<range>…)`) becomes a compile error (ruled, clash-spread-names and one-label-rule:",
    'core/modules/all-symbols', '2026-12-03 (lane predfix152, review r152 A3; record "%s"): the second cause (a bare name in pattern position) dropped, unreachable apart from the setting; the named group named' % MGR)

rep('core', """- A program's own binding or parameter named like a name the line brings (`date := …`, a parameter `text`) hides
  it, by the shadow rule (the inner name wins, core/operators/bindings): legal, and not the two-spreads error;
  `pcrec.label.hidden` only where its own case applies, a label hidden (the manager's reading). In pattern position
  a bare name that is a label written in the definition (a part label or a named group; the manager's reading of the ruled words) and a binding in scope, one this line brings included (ruled, clash-spread-names), is the
  compile error naming `pattern(x)` or a rename (ruled, bare-label-clash: lib/builtin/pattern).""",
    """- A program's own binding or parameter named like a name the line brings (`date := …`, a parameter `text`) hides
  it, by the shadow rule (the inner name wins, core/operators/bindings): legal, and not the two-spreads error. A
  label is never set under a name the line brings (one-label-rule, the next bullet), so a bare name is never both a
  label and a binding in scope (ruled, one-kind-per-name; bare-label-clash has no case left: lib/builtin/pattern).""",
    'core/modules/default-set', '2026-12-03 (lane predfix152, review r152 A3; records "%s" and "%s"): the shadow bullet\'s hide-label clause and clash sentence restated (no case left); the shadow rule itself unchanged (no-shadowing pending)' % (MGR, OKPN))

rep('core', "; a name only a binding there is a compile error; a name both is the placement; a label's own name",
    "; a name only a binding there is a compile error; a label's own name",
    'core/conditions/form', '2026-12-03 (lane predfix152; record "%s"): his table\'s "both" row left of `:` leaves the base (no case: one-kind-per-name)' % OKPN)
rep('core', "On the value side a bare name only a label is its PATTERN, a binding its value, both the clash compile error, the label's own name recursion (under construction).",
    "On the value side a bare name only a label is its PATTERN, a binding its value, the label's own name recursion (under construction). His rows for a name both a label and a binding have no case: in any scope a name has one kind (ruled, one-kind-per-name).",
    'core/conditions/form', '2026-12-03 (lane predfix152; record "%s"): his table\'s "both" row on the value side leaves the base, the no-case sentence added' % OKPN)

rep('core', "| `pattern($x)` (it names `pattern(x)`); a bare name in pattern position or on the value side of `:` both a label written in the definition (a part label or a named group; the manager's reading) and a binding in scope (it names `pattern(x)` or a rename; ruled, bare-label-clash); a label set to the name of a binding in scope, however set (`B([A = A])`, a named group `(?<A>…)`; one-label-rule) (it says \"write B(A): the placed binding is read as A\"; ruled, label-rhs-binding);",
    "| `pattern($x)` (it names `pattern(x)`); a name given two kinds in one scope (ruled, one-kind-per-name; bare-label-clash has no case left): a label set to the name of a binding in scope, however set (`B([A = A])`, a named group `(?<A>…)`; one-label-rule; the label-only group `(?<:A>…)` alike, the manager's reading) (for `B([A = A])` it says \"write B(A): the placed binding is read as A\", ruled, label-rhs-binding; for a named group its message is not stated), or a binding made where a label of its name is set (it names the label and asks to rename the binding: the manager's reading);",
    'core/diagnostics/errors', '2026-12-03 (lane predfix152, review r152 A5 (RUL-6); records "%s" and "%s"): the cell restated to the one-kind rule; label-rhs-binding\'s message kept to `B([A = A])`, the named group\'s not stated' % (MGR, OKPN))
rep('core', "| lib/builtin/pattern, core/labels/paths/argument-default, core/labels/numbers,",
    "| lib/builtin/pattern, core/labels/paths/argument-default, core/operators/statements, core/labels/numbers,")

rep('core', "| `pcrec.label.hidden` | a label written in the definition against a binding of the same name whose scope does not reach the label's setting, a hole's own binding; set where the binding is in scope (a name a library adds under `{*} := sys.import(…)` included) it is the compile error instead, one-label-rule (a reading, core/operators/statements) | name resolution |\n",
    "", 'core/diagnostics/warnings', '2026-12-03 (lane predfix152; records "%s" and "%s"): the row `pcrec.label.hidden` removed, its one case (a hole\'s own binding) now the one-kind-per-name compile error; the warning name is not reused' % (MGR, OKPN))

rep('core', """- A bare label in the hole is its pattern, `/${x}/` as `x` (ruled, bare-name-in-hole: lib/builtin/pattern, the line
  "A bare label in a hole").""",
    """- A bare label (no binding of the name) in the hole is its pattern, `/${x}/` as `x` (ruled, bare-name-in-hole:
  lib/builtin/pattern, the line "A bare label in a hole").""",
    'core/holes/pattern', '2026-12-03 (lane predfix152, review r152 A5 (RUL-5); record "%s"): the asked qualifier "(no binding of the name)" restored' % MGR)
rep('core', """A bare label `${x}` is its
  pattern, not its text (ruled, bare-name-in-hole: lib/builtin/pattern).""",
    """A bare label `${x}` (no binding
  of the name) is its pattern, not its text (ruled, bare-name-in-hole: lib/builtin/pattern).""",
    'core/holes/value', '2026-12-03 (lane predfix152, review r152 A5 (RUL-5); record "%s"): the asked qualifier "(no binding of the name)" restored' % MGR)

rep('core', "- A body's own label that shares no name with a parameter is untouched; a parameter marked `->l` is unchanged (the\n  manager's readings).",
    "- A body's own label that shares no name with a parameter is untouched; a parameter marked `->l` is unchanged (the\n  manager's readings).\n- It is one-label-rule's row for a parameter (a binding in the body's scope) set as a label, its message the mark's;\n  a symbol `->l` is the label the body sets, not a binding there, so neither rule reaches it (the manager's readings;\n  core/labels/paths/argument-default).",
    'core/operators/bindings/label-needs-mark', '2026-12-03 (lane predfix152, review r152 A1; record "%s"): a bullet added: this rule is one-label-rule\'s row for an unmarked parameter (the manager\'s reading, to tell); the text before it unchanged' % MGR)

rep('core', "- Declining, `->_`: core/operators/bindings/label-omitted; the mark's rule: core/operators/bindings/label-needs-mark.",
    "- Declining, `->_`: core/operators/bindings/label-omitted; the mark's rule: core/operators/bindings/label-needs-mark. A symbol is the label its body sets, not a binding there: one-label-rule and one-kind-per-name do not reach the body's own setting of it (the manager's reading).",
    'core/operators/bindings/label-variables', '2026-12-03 (lane predfix152, review r152 A1; record "%s"): a sentence added to the bullet "Declining" (the manager\'s reading, to tell)' % MGR)

# ======================= BASE: library.md =======================
rep('library', """- Ruled (bare-label-clash): a bare name that is both a label written in the definition (a part label or a named group; the manager's reading of the ruled words) and a binding in scope is a compile
  error naming `pattern(x)` or a rename (core/diagnostics/errors). A label SET to the name of a binding in scope, however set (`[A = A]`, `(?<A>…)`, `(?<:A>…)`), is a compile error before any clash (ruled, label-rhs-binding and one-label-rule: core/labels/paths/argument-default), so the clash keeps only a binding whose scope does not reach the label's setting, a hole's own binding its one case today (`[x = /\\d+/] .. "," .. /${ x := /\\w/ ; x }/`), and own-name recursion is unchanged where no binding of the name exists (the manager's readings).""",
    """- Ruled (one-label-rule, one-kind-per-name): in any scope a name has one kind. A label set to the name of a binding in scope, however set (`[A = A]`, `(?<A>…)`; the label-only group `(?<:A>…)` alike, the manager's reading), is a compile error (core/labels/paths/argument-default), and so is a binding made where a label of its name is set (`[x = /\\d+/] .. "," .. /${ x := /\\w/ ; x }/`; its message names the label and asks to rename the binding, the manager's reading).
  So a bare name is never both a label and a binding: bare-label-clash has no case left, and own-name recursion is unchanged where no binding of the name exists (the manager's readings).""",
    'lib/builtin/pattern', '2026-12-03 (lane predfix152, review r152 A5 (RUL-4); records "%s" and "%s"): the clash bullet restated: one-kind-per-name (ruled), bare-label-clash with no case left (retired as a rule, its ruling kept in this entry), `(?<:A>…)` marked the manager\'s reading' % (MGR, OKPN))
rep('library', "- Ruled (bare-name-in-hole): inside a pattern-position hole a bare label is its pattern too, `/${x}/` as `x` (core/holes/pattern); in the other hole positions (a count, a class member, an option) a bare label is a compile error, a pattern being no value those positions take (the manager's reading); the message cannot offer `$x` there, a read being under construction in a count, not stated in a class member and the option hole's own compile error (core/holes/value/other-positions).",
    "- Ruled (bare-name-in-hole): inside a pattern-position hole a bare label (no binding of the name) is its pattern too, `/${x}/` as `x` (core/holes/pattern); in the other hole positions (a count, a class member, an option) a bare label is a compile error, a pattern being no value those positions take, and the message cannot offer `$x` there, a read being under construction in a count, not stated in a class member and the option hole's own compile error (core/holes/value/other-positions) (the manager's reading).",
    'lib/builtin/pattern', '2026-12-03 (lane predfix152, review r152 A5 (RUL-5, RUL-7); record "%s"): the asked qualifier restored; the message clause brought inside the manager\'s reading' % MGR)
rep('library', """The clash rule applies unchanged: a binding x in scope as well is the
  compile error.""",
    """A binding x in scope as well makes the setting the one-label-rule
  compile error (the manager's reading).""",
    'lib/builtin/pattern', '2026-12-03 (lane predfix152; record "%s"): the own-name bullet\'s clash sentence restated (bare-label-clash has no case left)' % OKPN)
rep('library', "is not stated (binding-own-name, to ask when recursion's meaning is built).",
    "is not stated (binding-own-name, to ask when recursion's meaning is built). Not decided either: a label's own name in a hole inside its setting (`[x = \"a\" .. /${x}/? .. \"b\"]`) and a binding naming its own group (`year := /(?<year>\\d{4})/`, binding-names-own-group, a question for the owner).",
    'lib/builtin/pattern', '2026-12-03 (lane predfix152, review r152 A6; record "%s"): two UNDECIDED cells printed after the own-name bullet\'s edges' % MGR)

rep('library', "his example: `[ hits = occurences(...) ] & (hits.hit: <5)` (core/labels/paths/call-prefix).",
    "his example, `[ hits = occurences(...) ] & (hits.hit: <5)`, sets a label named like the first-level `hits`, so under `{*} := pcrec` it is the one-label-rule compile error (clash-spread-names; the manager's reading): label the call otherwise, `[found = occurrences(…)]` (core/labels/paths/call-prefix).",
    'lib/search/occurrences', '2026-12-03 (lane predfix152, review r152 A3; record "%s"): his quoted example kept, marked the compile error under `{*} := pcrec` (ANSWER CHANGED: it was printed legal)' % MGR)

# ======================= BASE: parked.md =======================
rep('parked', """  binding": what is left of hiding (a reading): a label written in the definition against a binding of the same
  name (`pcrec.label.hidden`, core/operators/statements), and a binding name a library adds under `{*} :=
  sys.import(…)` (core/modules/all-symbols). At the part grain""",
    """  binding": no hiding is left (the manager's reading): in any scope a name has one kind (ruled, one-kind-per-name:
  core/operators/statements), so a label never meets a binding of its name, a name a library adds under `{*} :=
  sys.import(…)` included (the setting is then a compile error: core/modules/all-symbols). At the part grain""",
    'parked/ideas/label-hygiene', '2026-12-03 (lane predfix152, review r152 A3; record "%s"): "what is left of hiding" restated: nothing (one-kind-per-name)' % OKPN)
rep('parked', """- Today a spread name is a binding in scope like any other, and setting a label of its name is a compile error
  (ruled, clash-spread-names)""",
    """- Today a spread name is a binding in scope like any other, and setting a label of its name, by any spelling
  (`[range = …]`, `(?<range>…)`: one-label-rule), is a compile error (ruled, clash-spread-names)""",
    'parked/ideas/spread-names-yield', '2026-12-03 (lane predfix152, review r152 A3 (GEN-8); record "%s"): widened to the named group (one-label-rule)' % MGR)

# ======================= DETAILS =======================
OKPN_RULING = ('- 2026-12-03 "%s" (record: "%s"); RULED: a binding may not be made where a label of its name is set; in any scope a name has one kind '
               '(the asked example `[x = /\\d+/] .. "," .. /${ x := /\\w/ ; x }/` a compile error); with one-label-rule a name is never both a label and a binding in scope. '
               'NOT applied: the OBSERVATION "I can\'t think of a legitimate need for shadowing names" reaches naming-pass item (5), "A name may be shadowed" (core/operators/bindings), which stays as written: asked as no-shadowing') % (WORDS, OKPN)
for tag in ('core/labels/paths/argument-default', 'core/diagnostics/warnings', 'core/diagnostics/errors', 'lib/builtin/pattern', 'core/operators/bindings'):
    add(det_of(tag), tag, 'rulings', OKPN_RULING)
mark('core_details', 'core/labels/paths/argument-default', 'nested-made named-group-binding-name one-label-rule\n', 'nested-made named-group-binding-name one-label-rule one-kind-per-name\n')

SHARE = '; the asked word was "share": its other direction, a binding made where a label of its name is set, is ruled by one-kind-per-name (2026-12-03; review r152 A4 (a))'
for tag in ('core/principles/meaning-not-spelling', 'core/labels/paths/argument-default', 'core/modules/default-set', 'core/diagnostics/errors'):
    s, e = entry_span('core_details', tag); seg = F['core_details'][s:e]
    m = re.search(r'RULED: setting a label whose name is a binding in scope is a compile error however it is set \([^\n]*?\)(?=\n|$)', seg)
    assert m, tag
    F['core_details'] = F['core_details'][:s] + seg[:m.end()] + SHARE + seg[m.end():] + F['core_details'][e:]
    HIST.setdefault(tag, []).append('2026-12-03 (lane predfix152, review r152 A4 (a); record "%s"): the one-label-rule RULED summary qualified (the asked "share" against the folded "set")' % MGR)

BNH_Q = ' (a bare label: no binding of the name, as asked)'
for det, tag in (('library_details', 'lib/builtin/pattern'), ('core_details', 'core/holes/pattern'), ('core_details', 'core/holes/value')):
    s, e = entry_span(det, tag); seg = F[det][s:e]
    old = 'RULED: in a pattern-position hole a bare label is its pattern'
    assert seg.count(old) == 1, tag
    F[det] = F[det][:s] + seg.replace(old, old + BNH_Q, 1) + F[det][e:]
    HIST.setdefault(tag, []).append('2026-12-03 (lane predfix152, review r152 A5 (RUL-5); record "%s"): the bare-name-in-hole RULED summary qualified as asked' % MGR)

# A1: reading (2) of one-label-rule restated; A4 (a) "No question" withdrawn; A4 (b) the scope premise placed in the base
mark('core_details', 'core/labels/paths/argument-default',
     "a body's parameter (in scope over the whole body, so a label the body sets of its name is the one-label-rule error). No question for the owner: the rule keeps a case.",
     "a body's parameter (in scope over the whole body, so a label the body sets of its name is the one-label-rule error) [RESTATED by review r152 A1 (record \"%s\"): an UNMARKED parameter set as a label is label-needs-mark's error, one-label-rule's row with the mark's message; a symbol `->l` is the label the body sets, not a binding at its setting (core/operators/bindings/label-variables): the manager's reading, to tell; NAMEGRID152's rows \"unmarked parameter\" and \"symbol\"]. [WITHDRAWN by review r152 A4 (a): \"No question for the owner: the rule keeps a case.\" Asked as one-kind-per-name and RULED 2026-12-03: the case kept, a hole's own binding, is the compile error, so bare-label-clash has no case left.] [review r152 A4 (b): the premise \"a program's bindings are its namespace, in scope throughout\" is now a base sentence, the manager's reading (core/operators/statements).]" % MGR)
add('core_details', 'core/labels/paths/argument-default', 'readings',
    '- (one-kind-per-name, the manager\'s readings; tested by lane predfix152, docs/dev/lanes/predfix152_evidence/predfix152_model.py NAMEGRID152, RETIRE152, SWEEP152) (1) its message names the label and asks to rename the binding — UNTESTABLE (no build), kept a reading; (2) bare-label-clash has no case left — SUPPORTED by the grid: every cell where a bare name would be both a label and a binding is a compile error at the setting or at the binding; retired as a rule, its ruling kept (lib/builtin/pattern); (3) `pcrec.label.hidden` has no trigger left — SUPPORTED: its one case, a hole\'s own binding, is the error; the row removed (core/diagnostics/warnings); (4) the bare-name-conditions "both" rows have no case — SUPPORTED (core/conditions/form). No printed answer of the base files moves except his quoted `[ hits = occurences(...) ]` (lib/search/occurrences, review r152 A3).')
add('core_details', 'core/labels/paths/argument-default', 'readings',
    '- (review r152 A4 (c)) the restated trigger of `pcrec.label.hidden` reaching a caller\'s label against a callee\'s parameter (`W([a = A], (a.h: <5))`, W(a, b) := `[{*} = a] .. [{*} = b]`, lib/control/when\'s line "The caller\'s own label") — MOOT: the warning has no row; a parameter is in scope in its body only, not at the caller\'s setting, so the line stays legal (the manager\'s reading; re-run by NAMEGRID152).')
add('core_details', 'core/labels/paths/argument-default', 'readings',
    '- UNDECIDED (review r152 A6) a binding naming the label it sets, `x := [x = /\\d/] .. "," .. x` and his idiom `year := /(?<year>\\d{4})/`: whether a binding is in scope inside its own definition (one-label-rule\'s error) or not (legal) is not stated: binding-names-own-group, a question for the owner (planned; printed by NAMEGRID152).')
add('core_details', 'core/labels/paths/argument-default', 'readings',
    '- (review r152 A6) a path through a hole\'s own binding beside a label of its name (`x.d` inside `${ x := B ; … }` beside `[x = …]`) — was UNDECIDED (named-group-binding-name reading (3) withdrawn as moot); now the binding itself is the one-kind-per-name compile error, before any path (the manager\'s reading).')
add('core_details', 'core/labels/paths/argument-default', 'evidence',
    'docs/dev/lanes/predfix152_evidence/predfix152_model.py NAMEGRID152 (spelling x name state x read kind, independent per spelling: python3 -I re for `[x = …]`, libpcre2 for the rx-text spellings, the label-only group non-capturing), RETIRE152, SWEEP152')

mark('core_details', 'core/labels/paths/binding-prefix', "- (DES-6, the manager's) a part label written in the definition wins over a binding's or macro's name, with the hide-label warning — SUPPORTED as run",
     "- [NOT SUPPORTED after label-rhs-binding / one-label-rule (review r152 A2): a part label set to a binding's or macro's name is the compile error] (DES-6, the manager's) a part label written in the definition wins over a binding's or macro's name, with the hide-label warning — SUPPORTED as run")
mark('core_details', 'core/labels/paths/binding-prefix', "- (review r83 A5, the manager's) a binding's own name reaches its UNLABELLED uses only;",
     "- [its last clause NOT SUPPORTED after label-rhs-binding / one-label-rule (review r152 A2): `[A = A] SEQ A` is the compile error] (review r83 A5, the manager's) a binding's own name reaches its UNLABELLED uses only;")

mark('core_details', 'core/conditions/form', "is now that compile error (docs/dev/lanes/predfold1203_evidence/predfold1203_model.py NAMEGRID1203; no printed line).",
     "is now that compile error (docs/dev/lanes/predfold1203_evidence/predfold1203_model.py NAMEGRID1203; no printed line). [The \"both\" rows have NO CASE: RULED 2026-12-03 by one-kind-per-name (a hole's own binding is the compile error); the rows leave the base, his table kept in the rulings item; docs/dev/lanes/predfix152_evidence/predfix152_model.py NAMEGRID152.]")
HIST.setdefault('core/conditions/form', [])

mark('core_details', 'core/operators/statements', "- (one-label-rule applied, lane predfold1203) `pcrec.label.hidden` fires only",
     "- [NO CASE LEFT 2026-12-03 by one-kind-per-name: a hole's own binding is the compile error; the warning's row removed] (one-label-rule applied, lane predfold1203) `pcrec.label.hidden` fires only")
add('core_details', 'core/operators/statements', 'readings',
    '- (review r152 A4 (b), the manager\'s reading) a program\'s bindings are its namespace, each in scope over the whole program, before its own line as after; a hole\'s own binding inside its hole only — STATED in the base (until then a details-only premise of one-label-rule\'s reading (2)); no run (a scope rule). So `A := [x = /\\d/] .. "-" .. x ; x := /z/` is the one-label-rule compile error, not a second case of the warning.')
mark('core_details', 'core/diagnostics/warnings', "- (one-label-rule applied, lane predfold1203) the row `pcrec.label.hidden`:",
     "- [NO CASE LEFT 2026-12-03 by one-kind-per-name; the row removed] (one-label-rule applied, lane predfold1203) the row `pcrec.label.hidden`:")
add('core_details', 'core/operators/bindings', 'readings',
    '- (one-kind-per-name, his OBSERVATION) "I can\'t think of a legitimate need for shadowing names" — NOT APPLIED: the sentence "A name may be shadowed" (naming-pass item (5)) stays as written; the question no-shadowing (binding over binding, a parameter over a provided name, `{*}` names) is pending. A binding over a LABEL is ruled by one-kind-per-name (core/operators/statements).')
add('core_details', 'core/operators/bindings/label-needs-mark', 'readings',
    '- (review r152 A1, the manager\'s reading, to tell) this rule is one-label-rule\'s row for an unmarked parameter set as a label (a parameter is a binding in the body\'s scope), its message the mark\'s; a symbol `->l` is not reached (core/operators/bindings/label-variables) — STATED; printed by NAMEGRID152 (rows "unmarked parameter", "symbol").')
add('core_details', 'core/operators/bindings/label-variables', 'readings',
    '- (review r152 A1, the manager\'s reading, to tell) a symbol is the label its body sets, not a binding at that setting, so one-label-rule and one-kind-per-name do not reach it: the printed symbol lines stay legal — SUPPORTED as run (docs/dev/lanes/predfix152_evidence/predfix152_model.py NAMEGRID152, the row "symbol", his example line re-run).')

mark('library_details', 'lib/builtin/pattern', "- (one-label-rule applied, this lane) the clash bullet's",
     "- [the case it kept RULED the compile error 2026-12-03 by one-kind-per-name; bare-label-clash has no case left] (one-label-rule applied, lane predfold1203) the clash bullet's")
add('library_details', 'lib/builtin/pattern', 'readings',
    '- (one-kind-per-name, the manager\'s reading) bare-label-clash (a bare name both a label written in the definition and a binding in scope: the compile error naming `pattern(x)` or a rename) — RETIRED as a rule: no case left, a name having one kind in any scope (docs/dev/lanes/predfix152_evidence/predfix152_model.py NAMEGRID152); his ruling stays in `rulings:` as the record.')
add('library_details', 'lib/builtin/pattern', 'readings',
    '- UNDECIDED (review r152 A6) a label\'s own name in a hole inside its own setting, `[x = "a" .. /${x}/? .. "b"]`: no sentence joins bare-name-in-hole and own-name recursion; by the letter of both, recursion (under construction) — not decided; printed in the base and by NAMEGRID152.')
add('library_details', 'lib/builtin/pattern', 'readings',
    '- (review r152 A5) RUL-4: `(?<:A>…)` in the clash bullet marked the manager\'s reading; RUL-7: the message clause of the other hole positions brought inside "(the manager\'s reading)"; the reading told with bare-name-in-hole ("a compile error naming `$x`") is restated, to tell (the record\'s MANAGER entry).')
add('library_details', 'lib/builtin/pattern', 'evidence',
    'docs/dev/lanes/predfix152_evidence/predfix152_model.py NAMEGRID152, RETIRE152, HOLE152')
mark('library_details', 'lib/search/occurrences', "- his example `[hits = occurrences(/\\d+/)] & (hits.hit: <5)` is legal (a part label the definition writes)",
     "- [NOT SUPPORTED after clash-spread-names and one-label-rule (review r152 A3): under `{*} := pcrec` `hits` is a first-level name, so this label is the compile error; his words kept, marked, in the base] his example `[hits = occurrences(/\\d+/)] & (hits.hit: <5)` is legal (a part label the definition writes)")

for tag, items in HIST.items():
    for it in items: add(det_of(tag), tag, 'history', '- ' + it)
for n, t in F.items():
    open(os.path.join(DP, n + '.md'), 'w', encoding='utf-8').write(t)
print('fold.py: %d history items in %d entries' % (sum(len(v) for v in HIST.values()), len(HIST)))
