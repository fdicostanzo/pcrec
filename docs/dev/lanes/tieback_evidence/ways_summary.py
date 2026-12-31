"""The HOLE rows of ways.py, grouped by what was given up first. argv: NAME=FILE..."""
import collections, re, sys
def group(f):
    s = f[8]
    if 'internal error' in f[9]: return 'INTERNAL'
    if 'sel1-collapse' in s: return 'after sel1-collapse'
    if 'sel1-drop' in s: return 'after sel1-drop'
    if 'decline-product' in s: return "the lookaround's DFA"
    if 'decline-dfa-size' in s: return 'the DFA given up'
    return 'the anchored machine kept' if 'anchored' in f[2] else 'all rows used'
for a in sys.argv[1:]:
    name, path = a.split('=', 1); g = collections.defaultdict(list); pats = collections.defaultdict(set); tot = []
    for l in open(path):
        f = l.rstrip('\n').split('\t')
        if f[0] == 'HOLE':
            m = re.search(r'(\d+) bytes of emitted', f[9]); k = group(f)
            g[k].append((int(m[1]) - int(f[3]) if m else -1, f[5][:60], f[8])); pats[k].add((f[5], f[6]))
        elif re.match(r'# \d+ (patterns|ASKED|NODEFAULT|TIGHT)', l) or f[0] == 'TIMEOUT': tot.append(l.strip()[2:] if l[0] == '#' else l.strip())
    print(name, '|', '; '.join(tot))
    for k, v in sorted(g.items()):
        v.sort(); print('   %5d cells %5d patterns  %-26s over the best form by %d / %d / %d bytes; e.g. %s  [%s]' % (len(v), len(pats[k]), k, v[0][0], v[len(v) // 2][0], v[-1][0], v[0][1], v[0][2]))
