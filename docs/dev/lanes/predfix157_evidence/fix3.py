#!/usr/bin/env python3
"""fix3.py -- run ONCE after fix2.py (lane predfix157), on R-1 of docs/dev/lanes/predfix157_rulings.md: label-paths is
RULED (record "2026-12-03 OWNER RULING — label-paths: two labels (a label is in scope by its full path; `b.x` and `c.x`
are not a reuse)", merged from lane/pred-rev28). The UNDECIDED sentence of the no-shadowing bullet becomes the ruled
sentence; the ruling is cited in `rulings:` at its three tags and its slug placed at core/operators/bindings; the
UNDECIDED readings item (review r157 A5) is marked ANSWERED; history lines carry the replaced text verbatim."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
DP = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'design', 'predicates'))
REC = '2026-12-03 OWNER RULING — label-paths: two labels (a label is in scope by its full path; `b.x` and `c.x` are not a reuse)'
T = {n: open(os.path.join(DP, n + '.md'), encoding='utf-8').read() for n in ('core', 'core_details')}
LOG = []
def norm(t): return ' '.join(t.split())
def rep(f, o, n):
    assert T[f].count(o) == 1, (f, o[:60], T[f].count(o)); T[f] = T[f].replace(o, n); LOG.append('EDIT %s' % f)
def entry_span(tag):
    t = T['core_details']; m = re.search(r'^## ' + re.escape(tag) + ' — .*$', t, re.M); assert m, tag
    nx = t.find('\n## ', m.end()); return m.start(), (nx if nx >= 0 else len(t))
def add_field_item(tag, fld, line):
    a, b = entry_span(tag); seg = T['core_details'][a:b]
    m = re.search(r'^%s:\n' % fld, seg, re.M); assert m, (tag, fld)
    j = m.end()
    while j < len(seg) and seg[j:j + 2] == '- ': j = seg.find('\n', j) + 1 or len(seg)
    T['core_details'] = T['core_details'][:a] + seg[:j] + line + '\n' + seg[j:] + T['core_details'][b:]; LOG.append('ITEM %s %s' % (fld, tag))
def add_history(tag, line):
    a, b = entry_span(tag); seg = T['core_details'][a:b]; body = seg.rstrip('\n'); assert '\nhistory:' in seg, tag
    T['core_details'] = T['core_details'][:a] + body + '\n' + line + seg[len(body):] + T['core_details'][b:]; LOG.append('HISTORY %s' % tag)

# base: the UNDECIDED sentence -> the ruled sentence (core/operators/bindings, the no-shadowing bullet)
OLDS = ('Two labels of one last name under different parents in one definition (`[y = /(?<v>\\d)/] .. "-" .. [m = /(?<v>\\d)/]`)'
        ' are UNDECIDED (label-paths, asked; six printed lines rest on it: the details entry).')
NEWS = ('A label is in scope by its full path (ruled, label-paths): two labels of one last name under different parents in one'
        ' definition (`[y = /(?<v>\\d)/] .. "-" .. [m = /(?<v>\\d)/]`) are two labels, neither a reuse; one name written twice'
        ' at one path is one label set twice.')
rep('core', OLDS, NEWS)
# details: slug, the rulings item at the three tags, the readings item marked
a, b = entry_span('core/operators/bindings')
seg = T['core_details'][a:b]; assert '\nslugs: no-shadowing\n' in seg
T['core_details'] = T['core_details'][:a] + seg.replace('\nslugs: no-shadowing\n', '\nslugs: no-shadowing label-paths\n', 1) + T['core_details'][b:]
RI = '- 2026-12-03 "label-paths: agree with lean" (record: "%s")' % REC
NOTE = {'core/operators/bindings': '; RULED, the lean as stated: a label is in scope by its full path; the no-shadowing bullet says so; the six printed lines stay legal with their answers (review r157 A5)',
        'core/labels/rule/one-path': '; RULED: two labels of one last name under different parents are two labels, neither a reuse; this piece\'s "A loop around an alternation, the array form" stays legal, unchanged',
        'core/labels/paths/binding-prefix': '; RULED: labels are in scope by their full paths (core/operators/bindings); no sentence here moves'}
for tag, n in NOTE.items():
    add_field_item(tag, 'rulings', RI + n)
OLDI = '- UNDECIDED (review r157 A5; asked as label-paths) a label written under'
rep('core_details', OLDI, '- [ANSWERED 2026-12-03 by label-paths (ruled): two labels, neither a reuse; the six lines below stay legal, unchanged] (review r157 A5; asked as label-paths) a label written under')
# history
H = '- 2026-12-03 (lane predfix157, rulings R-1; record "%s"): %s' % (REC, '%s')
add_history('core/operators/bindings', H % ('the no-shadowing bullet\'s UNDECIDED label-paths sentence replaced by the ruled one; slug label-paths placed; the review r157 A5 readings item marked ANSWERED; until then, verbatim: "%s"' % norm(OLDS)))
add_history('core/labels/rule/one-path', H % 'the ruling cited in rulings: (no base sentence moves)')
add_history('core/labels/paths/binding-prefix', H % 'the ruling cited in rulings: (no base sentence moves)')
for n, t in T.items():
    open(os.path.join(DP, n + '.md'), 'w', encoding='utf-8').write(t)
print('fix3.py: %d operations, %d history lines' % (len(LOG), sum(1 for l in LOG if l.startswith('HISTORY'))))
