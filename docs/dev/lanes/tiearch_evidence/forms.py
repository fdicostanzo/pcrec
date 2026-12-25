#!/usr/bin/env python3
"""The 88 ties by the data they ask for, both readers, and three roads scored by one rule
(tiearch, revision 2, 2026-12-25, after review r370).
  forms.py TIES.TSV READER2.TSV > forms.tsv     (the totals go to stderr)
The verdicts are JUDGMENTS made by reading, in the order of ties.tsv; the totals are computed.
names: whose name the condition tests today: F who finishes / the engine; L the loop (route);
  S the kind of scan in front; O the LOCATE row; R another selected row; M whether a machine
  was built; U the caller's option; - none.
kind: data = it can ask for its data; exception:<reason> = stays, with the reason;
  price = only a preference is left.
restate: 1 = after the masks are gone, the code still reads an engine, a loop, a kind of scan
  or a row's name where it wants the datum (what step T3 edits)."""
import csv, sys
C = """F|data|groups|0
FU|exception:switch of a step not turned on|groups|0
FU|exception:a named engine is do-or-die|never-matches|0
U|exception:the VM alone is the control on the DFA|-|0
F|data|start+end|1
-|data|can-match-empty,widened|0
S|data|can-match-empty,widened|0
-|exception:a condition with no reason but "not built yet"|-|0
FSR|data|one-start,gives-up,widened|1
O|data|looked-for,widened|0
R|data|looked-for|0
L|data|looked-for,gives-up|0
FL|data|gives-up|1
R|data|word-place|0
R|price|word-place|0
O|data|lower-bound|0
S|exception:a ruling on where a call gives up|widened|0
FS|data|caller-position,widened|1
LR|data|one-start,word-place|0
R|data|can-match-empty|0
R|data|can-match-empty|0
LR|data|machine|0
FSR|data|candidate,one-start|1
L|data|text|0
LR|data|text|0
R|data|word-place|0
S|data|widened|0
S|exception:a ruling on where a call gives up|-|0
R|data|one-start|0
R|data|looked-for|0
F|data|start+end,widened|1
M|data|machine,widened|0
F|data|start,text|1
M|data|machine|0
R|price|looked-for|1
R|price|looked-for|0
O|data|start+end|0
R|data|candidate|0
M|data|machine|0
F|data|machine|1
O|data|end-set|0
F|data|groups|1
F|data|widened|1
S|data|widened|1
F|price|machine|1
FLRO|data|one-start|1
F|data|gives-up|1
O|price|end-set|0
FL|data|gives-up,one-start|0
RO|data|looked-for|0
O|data|start|0""".split('\n')
# the 15 data. FIXED: the method alone decides it. VALUE: the pattern or this compile decides it.
FIXED = 'lower-bound candidate start start+end end-set word-place caller-position text'.split()
VALUE = 'widened gives-up one-start can-match-empty machine groups looked-for'.split()
rows = list(csv.DictReader(open(sys.argv[1]), delimiter='\t', quoting=csv.QUOTE_NONE))
r2 = list(csv.DictReader(open(sys.argv[2]), delimiter='\t', quoting=csv.QUOTE_NONE))
cond = [r for r in rows if not r['component'].startswith('mask:')]
mask = [r for r in rows if r['component'].startswith('mask:')]
assert len(rows) == len(r2) == 88 and len(cond) == len(C) == 51 and len(mask) == 37
out = []
for r, c in zip(cond, C):
    n, k, d, t = c.split('|')
    out.append(dict(r=r, names=n, kind=k, datum=d, t=int(t)))
for r in mask:
    slot = r['component'][5:]
    k, d = 'data', {'recover': 'start+end', 'finish': 'start+end', 'retry': 'candidate'}.get(slot, 'text')
    if slot == 'width': k, d = 'exception:only a stamp spelling', '-'
    out.append(dict(r=r, names='L', kind=k, datum=d, t=0))
seen = {x for o in out if o['kind'] == 'data' for x in o['datum'].split(',')}
assert seen == set(FIXED + VALUE), seen ^ set(FIXED + VALUE)
def group(o):
    if o['kind'] != 'data': return 'reason'
    return 'fixed' if all(x in FIXED for x in o['datum'].split(',')) else 'value'
w = csv.writer(sys.stdout, delimiter='\t', lineterminator='\n')
w.writerow('n component reader condition verdict_choiceties names datum kind asks restate reader2'.split())
for i, (o, q) in enumerate(zip(out, r2), 1):
    w.writerow([i, o['r']['component'], o['r']['reader'], o['r']['condition'], o['r']['verdict'],
                o['names'], o['datum'], o['kind'], group(o), o['t'], q['form_b']])
p = lambda *a: print(*a, file=sys.stderr)
def tally(f, L=out):
    t = {}
    for o in L: t[f(o)] = t.get(f(o), 0) + 1
    return dict(sorted(t.items()))
K = lambda o: o['kind'].split(':')[0]
p('this reader, all 88:', tally(K), ' conditions:', tally(K, out[:51]), ' masks:', tally(K, out[51:]))
t2 = {}
for q in r2: v = q['form_b'].split(':')[0]; t2[v] = t2.get(v, 0) + 1
p('second reader, all 88:', t2, ' unsure', sum(q['sure'] == 'unsure' for q in r2))
bad = [(i, K(o), q['form_b'].split(':')[0]) for i, (o, q) in enumerate(zip(out, r2), 1) if K(o) != q['form_b'].split(':')[0]]
p('the two readers differ on', len(bad), 'lines (n, this, second):', bad)
p('ties found needed for a right answer:', tally(K, [o for o in out if o['r']['verdict'] == 'RIGHT']))
p('what the line asks, in EVERY road:', tally(group), ' conditions:', tally(group, out[:51]))
p('T3: conditions to restate:', sum(o['t'] for o in out), [i for i, o in enumerate(out, 1) if o['t']])
p('lines that ask "widened":', [i for i, o in enumerate(out, 1) if 'widened' in o['datum']])
# Four methods to come. L: the lines whose condition names what the method changes.
# `now` = lines to change in today's code for that method, by the notes cited in the text.
def lines(letters): return [i for i, o in enumerate(out, 1) if set(letters) & set(o['names'])]
M = {'moving-groups DFA': (lines('F'), [1, 2, 42]),
     'captures step 4': (lines('F'), [2, 43]),
     'window search, then the VM': ([10, 31, 32, 40], [31, 40]),
     'an engine nobody planned': (lines('FL'), None)}
for m, (L, now) in M.items():
    D = sorted({x for i in L if out[i-1]['kind'] == 'data' for x in out[i-1]['datum'].split(',')})
    X = [i for i in L if out[i-1]['kind'] != 'data']
    p('%s: lines %d, changed today %s; data %d %s; exceptions and prices %d %s; READ after any road %d'
      % (m, len(L), '-' if now is None else len(now), len(D), D, len(X), X, len(D) + len(X)))
