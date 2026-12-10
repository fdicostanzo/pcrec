#!/usr/bin/env python3
"""fix2.py -- run ONCE after fix.py (lane predfix157). The successor model's unparsed-parameter guard (built against the
r157 grid critic's mutant W13: a parameter spelling the sweep could not read went unscanned) read the older reference
spelling `R(=date)` and found one more residue reading the census missed: core/operators/bindings/reference, a reference
parameter named `date`, a `{*}` name. The dated readings item (review r157 A6) gains the shape and the tag."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
P = os.path.join(ROOT, 'docs', 'design', 'predicates', 'core_details.md')
MGR = '2026-12-03 MANAGER — review r157 (predfold1203b): dispositions ruled; label-paths to ask'
t = open(P, encoding='utf-8').read()
OPS = [
 ("readings dated before 2026-12-03 that bind or label `date` or name a parameter `rx` are read renamed (`ymd`, `x`)",
  "readings dated before 2026-12-03 that bind, label or name a parameter `date`, or name a parameter `rx`, are read renamed (`ymd`, `x`)"),
 ("core/labels/paths/closed-argument, core/conditions/match-so-far (predfix157_model.py NEGSWEEP157",
  "core/labels/paths/closed-argument, core/conditions/match-so-far, core/operators/bindings/reference (predfix157_model.py NEGSWEEP157"),
]
for o, n in OPS:
    assert t.count(o) == 1, o[:60]
    t = t.replace(o, n)
tag = 'core/operators/bindings'
m = re.search(r'^## ' + re.escape(tag) + ' — .*$', t, re.M); nx = t.find('\n## ', m.end())
seg = t[m.start():nx]; body = seg.rstrip('\n'); assert '\nhistory:' in seg
line = ('- 2026-12-03 (lane predfix157, review r157 A6 (EX-1, GEN-3); record "%s"): the dated readings item names a '
        'parameter `date` too and its residue list gains core/operators/bindings/reference (a reference parameter `=date`, found '
        'by predfix157_model.py\'s unparsed-parameter guard; fix2.py); until then, verbatim: "readings dated before 2026-12-03 '
        'that bind or label `date` or name a parameter `rx` are read renamed (`ymd`, `x`)"' % MGR)
t = t[:m.start()] + body + '\n' + line + seg[len(body):] + t[nx:]
open(P, 'w', encoding='utf-8').write(t)
print('fix2.py: 2 operations, 1 history line')
