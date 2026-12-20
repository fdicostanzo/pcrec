"""U1 evidence (F8, F9): per machine of an emitted artifact, every state's stay count and stay set, read from the
EMITTED transition tables only (an independent count: no pcrec internals). For each `rx_<m>_next_state` /
`rx_<m>_byte_class` pair: ncls = max(class)+1, states = len(next)/ncls; a state's stay set is
{ b : next[state][class(b)] == state } (cells are either state indexes or index*ncls: detected).
Prints per machine: states, states with a non-empty stay set (E), states at stay >= 192, DISTINCT stay sets among
the non-empty ones (D: the memoised ask bound), and the asks the rev 1 order needs to accept CAP+1 under S192
(count desc, index asc; ask until CAP+1 accepted or the list ends). It does NOT know pcrec's three declines
(accept-varies, scan edge, prefilter s0): those only REMOVE states, so E, D and the asks here are upper bounds.
usage: stays.py ARTIFACT.c [CAP]"""
import re, sys

def arr(t, name):
    m = re.search(r'static const (?:unsigned )?\w+ ' + re.escape(name) + r'\[\d+\] = \{(.*?)\};', t, re.S)
    return [int(x) for x in re.findall(r'-?\d+', m.group(1))] if m else None

def layout(t, m, nxt):
    """(stride, premultiplied) from the machine's emitted step function: `transitions[s * K + cl]` (cells are
    state indexes, row width K) or `transitions[s + cl]` (cells are premultiplied; row width = gcd of the live
    cells)."""
    f = re.search(re.escape(m) + r'_step\([^)]*\)\s*\{\s*return transitions\[s(?: \* (\d+))? \+ cl\]', t)
    if f.group(1):
        return int(f.group(1)), False
    from math import gcd
    g = 0
    for v in nxt:
        if v > 0 and v != 65535:
            g = gcd(g, v)
    return (g or len(nxt)), True

def main():
    t = open(sys.argv[1]).read()
    cap = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    print('artifact', sys.argv[1], 'header', t.splitlines()[0])
    for m in sorted(set(re.findall(r'(rx_\w+?)_next_state\[', t))):
        nxt, cls = arr(t, m + '_next_state'), arr(t, m + '_byte_class')
        if not nxt or not cls:
            continue
        ncls, scaled = layout(t, m, nxt)
        n = len(nxt) // ncls
        rows = []
        for s in range(n):
            cell = s * ncls if scaled else s
            st = tuple(1 if nxt[s * ncls + cls[b]] == cell else 0 for b in range(256))
            rows.append((sum(st), s, st))
        ne = [r for r in rows if r[0] > 0]
        order = sorted(ne, key=lambda r: (-r[0], r[1]))
        asks = acc = 0
        for cnt, s, st in order:
            asks += 1
            if cnt >= 192:
                acc += 1
                if acc == cap + 1:
                    break
        print(f'{m}: states={n} nonempty(E)={len(ne)} stay>=192={sum(1 for r in ne if r[0] >= 192)} '
              f'distinct_sets(D)={len(set(r[2] for r in ne))} asks_to_cap+1={asks} accepted={acc}'
              f'{"+" if acc == cap + 1 else ""} top={[ (r[1], r[0]) for r in order[:cap + 2]]}')

main()
