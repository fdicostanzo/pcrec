"""forms.py ROOT MAINDIR OUT [LIMIT] -- form/acceptance differences, main vs tip, ship and lowsize."""
import collections, re, sys
ROOT, D, OUT = sys.argv[1:4]
sys.path.insert(0, ROOT + '/scripts')
import emit_sweep as es

DEF = re.compile(rb'^#define (RX_[A-Z0-9_]+) (.*)$', re.M)

def form(bin_, p, fl):
    ok, c, err = es.compile_stream_c(bin_, p, 60, extra=fl)
    if not ok:
        e = err if isinstance(err, str) else (err or b'').decode('latin1')
        return {'ACCEPT': 'refused'}, e
    d = {'ACCEPT': 'ok'}
    for k, v in DEF.findall(c):
        d[k.decode()] = re.sub(r'\d+ > \d+', 'N > M', v.decode('latin1'))
    return d, ''

pats = es.distinct_patterns(es.enumerate_corpus(D + '/tip_ship', ROOT, 60))
if len(sys.argv) > 4:
    pats = pats[::max(1, len(pats) // int(sys.argv[4]))]
tot = collections.Counter()
with open(OUT, 'w') as f:
    print(len(pats), 'patterns', flush=True)
    for i, p in enumerate(pats):
        for tag, fl in (('byte', ()), ('utf8', ('-e', 'utf8'))):
            for caps in ('ship', 'low'):
                a, ea = form(f'{D}/main_{caps}', p, fl)
                b, eb = form(f'{D}/tip_{caps}', p, fl)
                tot[caps, tag, 'compared'] += 1
                tot[caps, tag, 'main refused'] += a['ACCEPT'] != 'ok'
                tot[caps, tag, 'tip refused'] += b['ACCEPT'] != 'ok'
                if a != b:
                    tot[caps, tag, 'DIFF'] += 1
                    ks = {k: (a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)}
                    f.write('%s\t%s\t%r\t%r\t%r\n' % (caps, tag, p, ks, (ea + ' | ' + eb)[:300]))
                    f.flush()
        if i % 500 == 0:
            print('at', i, flush=True)
for k, n in sorted(tot.items()):
    print(*k, n, sep='\t')
print('forms: DONE')
