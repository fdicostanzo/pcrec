#!/usr/bin/env python3
r"""fold3.py -- lane predfold1203b, step 4 (R-1 of its rulings file; run once, after merging lane/pred-rev28 at
5e6791d8d): the owner's ruling binding-names-own-group ("error") folded. The UNDECIDED own-group cell in
lib/builtin/pattern becomes the error; the no-shadowing bullet (core/operators/bindings) and the errors table's
one-kind row gain the case; details: the ruling at its four tags, the slug at lib/builtin/pattern, the manager's three
readings with verdicts, argument-default's UNDECIDED item marked RULED, history items with the replaced text verbatim.
Every replacement asserts its old text occurs exactly once."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); DP = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'design', 'predicates')) + '/'
T = {n: open(DP + n + '.md', encoding='utf-8').read() for n in ('core', 'core_details', 'library', 'library_details')}
BNOG = "2026-12-03 OWNER RULING — binding-names-own-group: error (a binding's own name is in scope in its body for name clashes)"
W = "binding-names-own-group: error"
LANE = '2026-12-03 (lane predfold1203b, R-1; record "%s")' % BNOG
def rep(n, old, new):
    k = T[n].count(old); assert k == 1, (n, k, old[:80]); T[n] = T[n].replace(old, new)

# ---- base: lib/builtin/pattern ----
P_OLD = ("Not decided either: a label's own name in a hole inside its setting (`[x = \"a\" .. /${x}/? .. \"b\"]`) and a binding naming "
         "its own group (`year := /(?<year>\\d{4})/`, binding-names-own-group, a question for the owner).")
P_NEW = ("Not decided either: a label's own name in a hole inside its setting (`[x = \"a\" .. /${x}/? .. \"b\"]`). A binding naming "
         "its own group (`year := /(?<year>\\d{4})/`) is a compile error (ruled, binding-names-own-group): the binding's own name is in "
         "scope in its body for name clashes, so one-label-rule decides it, a part label `[year = …]` or a label-only group "
         "`(?<:year>…)` in the body alike; the message names the binding and asks to rename the group or the binding (the manager's "
         "readings); what a self-reference means stays binding-own-name.")
rep('library', P_OLD, P_NEW)
rep('library', '### pattern   [lib/builtin/pattern]   ruled 2026-12-02', '### pattern   [lib/builtin/pattern]   ruled 2026-12-03')
# ---- base: core/operators/bindings (the no-shadowing bullet's last line; the piece is at its 40-line cap) ----
B_OLD = "  name in its body (under construction), are no reuse (the manager's reading). Examples name a parameter `x`, not `rx`.\n"
B_NEW = ("  name in its body (under construction), are no reuse (the manager's reading). Examples name a parameter `x`, not `rx`. "
         "A binding's own name is in scope in its body for these clashes: `year := /(?<year>\\d{4})/` is the error (ruled, "
         "binding-names-own-group; lib/builtin/pattern).\n")
rep('core', B_OLD, B_NEW)
# ---- base: errors, the one-kind row ----
E_OLD = "a label set to the name of a binding in scope, however set (`B([A = A])`, a named group `(?<A>…)`; one-label-rule;"
E_NEW = ("a label set to the name of a binding in scope, however set (`B([A = A])`, a named group `(?<A>…)`, the binding's own body "
         "included, `year := /(?<year>\\d{4})/`, ruled, binding-names-own-group; one-label-rule;")
rep('core', E_OLD, E_NEW)

# ---- details ----
def ent_span(n, tag):
    t = T[n]; m = re.search(r'^## ' + re.escape(tag) + ' — .*$', t, re.M); assert m, tag
    e = t.find('\n## ', m.end()); return m.start(), (e + 1 if e > 0 else len(t))
def field_insert(n, tag, fld, text):
    s, e = ent_span(n, tag); seg = T[n][s:e]
    fields = ['slugs', 'rulings', 'rejected', 'readings', 'evidence', 'history']
    k = seg.find('\n%s:' % fld); assert k >= 0, (tag, fld)
    nxt = [x for x in (seg.find('\n' + f + ':', k + 1) for f in fields) if x > k]
    end = min(nxt) if nxt else len(seg.rstrip('\n'))
    T[n] = T[n][:s] + seg[:end] + '\n' + text + seg[end:] + T[n][e:]
def slug_add(n, tag, slug):
    s, e = ent_span(n, tag); seg = T[n][s:e]; m = re.search(r'^slugs:(.*)$', seg, re.M); assert m, tag
    cur = m.group(1).strip(); T[n] = T[n][:s] + seg[:m.start()] + 'slugs: ' + (cur + ' ' if cur else '') + slug + seg[m.end():] + T[n][e:]
ITEM = '- 2026-12-03 "%s" (record: "%s")' % (W, BNOG)
DT = {'core/operators/bindings': 'core_details', 'lib/builtin/pattern': 'library_details', 'core/labels/paths/argument-default': 'core_details', 'core/diagnostics/errors': 'core_details'}
GLOSS = {'core/operators/bindings': "; RULED: a binding's own name is in scope in its body for name clashes (one-label-rule, one-kind-per-name, no-shadowing).",
         'lib/builtin/pattern': "; RULED: `year := /(?<year>\\d{4})/` is a compile error (asked r152 A6; legal before, run as `(?P<year>\\d{4})`).",
         'core/labels/paths/argument-default': "; RULED: the r152 A6 cell `year := /(?<year>\\d{4})/` is one-label-rule's error.",
         'core/diagnostics/errors': "; the one-kind row covers the binding's own body."}
for tag, d in DT.items(): field_insert(d, tag, 'rulings', ITEM + GLOSS[tag])
slug_add('library_details', 'lib/builtin/pattern', 'binding-names-own-group')
field_insert('library_details', 'lib/builtin/pattern', 'readings', (
    "- (binding-names-own-group, the manager's reading 1) the binding's own name is in scope in its body for name clashes only; what a "
    "self-reference MEANS stays binding-own-name (under construction) — SUPPORTED by the record (the RULING's class line) and the grid "
    "(docs/dev/lanes/predfold1203b_evidence/predfold1203b_model.py NAMEGRID1203B: the binding being defined, 5 spellings x 5 read kinds, "
    "each the error; the own-name use row still UNDER CONSTRUCTION).\n"
    "- (binding-names-own-group, reading 2) a part label `[year = …]` in the body and a symbol or label-only group `(?<:year>…)` are the "
    "same error — SUPPORTED: one-label-rule covers every spelling that sets a label (`[x = …]`, `(?<x>…)`, `(?<:x>…)`, `(?P<x>…)`, "
    "`(?'x'…)`), the grid's five spellings.\n"
    "- (binding-names-own-group, reading 3) the message names the binding and asks to rename the group or the binding — UNTESTED (no "
    "build; the D26 tier)."))
s, e = ent_span('core_details', 'core/labels/paths/argument-default'); seg = T['core_details'][s:e]
U = '- UNDECIDED (review r152 A6) a binding naming the label it sets,'
assert seg.count('\n' + U) == 1
T['core_details'] = T['core_details'][:s] + seg.replace('\n' + U, '\n- [RULED 2026-12-03 by binding-names-own-group: the error] ' + U[2:], 1) + T['core_details'][e:]
field_insert('library_details', 'lib/builtin/pattern', 'history', '- %s: the sentence until then, verbatim: "%s"; now the ruled error. Status date 2026-12-02 to 2026-12-03.' % (LANE, P_OLD))
field_insert('core_details', 'core/operators/bindings', 'history', "- %s: the no-shadowing bullet's last line gains the binding's own name in its body (appended; nothing replaced)." % LANE)
field_insert('core_details', 'core/diagnostics/errors', 'history', '- %s: the one-kind row, until then "%s"; now it names the binding\'s own body.' % (LANE, E_OLD))
field_insert('core_details', 'core/labels/paths/argument-default', 'history', "- %s: the UNDECIDED r152 A6 readings item marked RULED (no base text moved)." % LANE)
for n, t in T.items(): open(DP + n + '.md', 'w', encoding='utf-8').write(t)
print('fold3.py: done')
