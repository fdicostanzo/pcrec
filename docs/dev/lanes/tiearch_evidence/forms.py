#!/usr/bin/env python3
"""The 88 ties put through three forms, and the count for methods to come (tiearch, 2026-12-25).
  forms.py TIES.TSV > forms.tsv     (the totals go to stderr)
The verdicts below are JUDGMENTS made by reading, one line a condition, in the order of
ties.tsv; the masks are judged by rule from masks.py. The totals are computed.

names: whose name the condition tests today: F who finishes / the engine; L the loop
  (route); S the kind of scan in front (exact or widened); O the LOCATE row; R another
  selected row; M whether a machine was built; U the caller's option; - none of them.
a (pairs of methods):  pair = the pair says it all; value = the pair needs a hand-written
  test of a value beside it; none = no method is named, a pair has nothing to say.
b (gives / needs joined by data): data; exception; price = only a preference is left.
c (conditions stay, but each asks one named question): as b, and a mask stays by hand.
datum: what the condition really asks for."""
import csv, sys
C = """F|value|data|groups
FU|value|exception:switch of a step not turned on|groups
FU|value|exception:a named engine is do-or-die|never-matches
U|pair|exception:the VM alone is the control on the DFA|-
F|pair|data|start+end
-|none|data|can-match-empty
S|value|data|can-match-empty
-|none|exception:a stage not built|-
FSR|value|data|one-start,gives-up
O|pair|price|looked-for
R|value|data|looked-for
L|value|data|looked-for
FL|pair|data|gives-up
R|pair|data|word-place
R|pair|price|word-place
O|pair|data|lower-bound
S|pair|exception:a ruling on where a call gives up|-
FS|value|data|caller-position,exact
LR|value|data|one-start,word-place
R|value|data|can-match-empty
R|value|data|can-match-empty
LR|value|data|machine
FSR|value|data|candidate,one-start
L|pair|data|text
LR|pair|data|text
R|value|data|word-place
S|pair|data|exact
S|value|exception:a ruling on where a call gives up|-
R|pair|data|one-start
R|value|data|looked-for
F|pair|data|start+end
M|value|data|machine
F|pair|data|start
M|value|data|machine
R|pair|data|looked-for
R|value|data|looked-for
O|pair|data|start+end
R|pair|data|candidate
M|value|data|machine
F|pair|data|machine
O|value|data|end-set
F|pair|data|groups
F|pair|data|exact
S|pair|data|exact
F|pair|price|machine
FLRO|pair|data|one-start
F|pair|data|gives-up
O|pair|price|end-set
FL|pair|data|gives-up,one-start
RO|value|data|looked-for
O|pair|data|start""".split('\n')
rows = list(csv.DictReader(open(sys.argv[1]), delimiter='\t', quoting=csv.QUOTE_NONE))
cond = [r for r in rows if not r['component'].startswith('mask:')]
mask = [r for r in rows if r['component'].startswith('mask:')]
assert len(rows) == 88 and len(cond) == len(C) == 51 and len(mask) == 37
out = []
for r, c in zip(cond, C):
    n, a, b, d = c.split('|')
    out.append(dict(r=r, names=n, a=a, b=b, c=b, datum=d))
for r in mask:
    slot = r['component'][5:]
    b, d = 'data', {'recover': 'start+end', 'finish': 'start+end', 'retry': 'candidate'}.get(slot, 'text')
    if slot == 'width': b, d = 'exception:only a stamp spelling', '-'
    out.append(dict(r=r, names='L', a='pair', b=b, c='mask by hand', datum=d))
w = csv.writer(sys.stdout, delimiter='\t', lineterminator='\n')
w.writerow('n component reader condition verdict_choiceties names datum form_a form_b form_c'.split())
for i, o in enumerate(out, 1):
    w.writerow([i, o['r']['component'], o['r']['reader'], o['r']['condition'], o['r']['verdict'],
                o['names'], o['datum'], o['a'], o['b'], o['c']])
def tally(k):
    t = {}
    for o in out:
        v = o[k].split(':')[0]; t[v] = t.get(v, 0) + 1
    return t
p = lambda *a: print(*a, file=sys.stderr)
for k in 'abc': p('form', k, tally(k), 'conditions only:', {v: sum(1 for o in out[:51] if o[k].split(':')[0] == v) for v in tally(k)})
for v in ('RIGHT', 'SPEED', 'NEITHER'):
    p('choiceties', v, 'under b:', {x: sum(1 for o in out if o['r']['verdict'] == v and o['b'].split(':')[0] == x) for x in ('data', 'exception', 'price')})
dat = {}
for o in out:
    if o['b'] == 'data':
        for d in o['datum'].split(','): dat[d] = dat.get(d, 0) + 1
p('data asked (form b):', dict(sorted(dat.items(), key=lambda x: -x[1])))
def places(letters, gives):
    hit = [o for o in out if set(letters) & set(o['names'])]
    left = [o for o in hit if o['b'] != 'data']
    q = {d for o in hit[:] if o['b'] == 'data' and o['c'] != 'mask by hand' for d in o['datum'].split(',')}
    m = sum(o['c'] == 'mask by hand' for o in hit)
    lc = sum(o['c'] != 'mask by hand' for o in left)
    return dict(a=len(hit), b=gives + len(left), c=len(q) + lc + m)
p('a DFA that writes moving groups   ', places('F', 1))
p('captures step 4 (two finishers)   ', places('F', 2))
p('an engine nobody planned          ', places('FL', 1))
# The brief's three words. a: a pair that needs a value test beside it is an exception, a
# condition with no method in it is not carried. b: an exception or a price left is an
# exception. c: a mask kept by hand is not carried.
W3 = {'a': {'pair': 0, 'value': 1, 'none': 2}, 'b': {'data': 0, 'exception': 1, 'price': 1},
      'c': {'data': 0, 'exception': 1, 'price': 1, 'mask by hand': 2}}
for k in 'abc':
    t = [0, 0, 0]
    for o in out: t[W3[k][o[k].split(':')[0]]] += 1
    p('form', k, 'carried %d, by an exception %d, not carried %d' % tuple(t), 'sum', sum(t))
HAND = {'lower-bound', 'candidate', 'start', 'start+end', 'end-set', 'word-place', 'caller-position'}
h = {'position': 0, 'property': 0, 'both': 0}
for o in out[:51]:
    if o['b'] != 'data': continue
    d = [x in HAND for x in o['datum'].split(',')]
    h['position' if all(d) else 'both' if any(d) else 'property'] += 1
p('the conditions form b carries ask for:', h, 'sum', sum(h.values()))
p('exceptions of form b:', [(i, o['b']) for i, o in enumerate(out, 1) if o['b'] != 'data'])
for l in ('F', 'FL'):
    q = sorted({d for o in out if set(l) & set(o['names']) and o['b'] == 'data' and o['c'] != 'mask by hand' for d in o['datum'].split(',')})
    p('questions a new engine must answer', l, len(q), q)
p('lines naming F:', [i for i, o in enumerate(out, 1) if 'F' in o['names']])
