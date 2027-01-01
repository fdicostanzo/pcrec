"""r69build placesweep.py (R-7): the PLACE CLAUSE's movers are EXACTLY the WL sites. Over every distinct corpus pattern
(emit_sweep's enumeration, as wrap_shape_check.py reads it), byte and utf8, at each vector target: compile with BASE
(the build before the clause, 41be30aa4's text: no one-arm pair) and NEW (2ab478075: the clause), same abi. Every pair
must be byte-equal, or differ by EXACTLY the one-arm pair lines `#undef X_WL` / `#define X_WL(..)` directly after X's
block plus the SIMD_GUARDED_BYTES value; and a NEW text holding a WL block at a vector level must hold the pair.
  python3 -I placesweep.py ROOT BASE NEW TARGET.. (J=jobs)
Prints per target and encoding: compiled, movers, movers-with-pair, other-movers (must be 0), WL-blocks-without-pair
(must be 0); last line `placesweep: COMPLETE ... bad N` (exit 0 iff N = 0)."""
import os, re, sys, concurrent.futures as cf
root, base, new, tgs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
sys.path.insert(0, os.path.join(root, 'scripts'))
import emit_sweep as es
PAIR = re.compile(rb'^#undef (\w+_WL)\n#define \1\([^\n]*\n', re.M)
BLOCK = re.compile(rb'^#if defined\(__GNUC__\) && !defined\(__clang__\)\n#define \w+_WL\(', re.M)
GB = re.compile(rb'^(#define \w+_SIMD_GUARDED_BYTES )0x[0-9a-f]+ULL$', re.M)
pats = es.distinct_patterns(es.enumerate_corpus(new, root, 60), 1)
bad = 0
for t in tgs:
    for en, ef in (('byte', []), ('utf8', ['-e', 'utf8'])):
        fl = ef + ['-fmemfn-simd=' + t]
        def one(p):
            a = es.compile_stream_c(base, p, 60, extra=fl); b = es.compile_stream_c(new, p, 60, extra=fl)
            if not (a[0] and b[0]): return ('skip' if a[0] == b[0] else 'asym', p)
            if a[1] == b[1]:
                return ('blockless' if BLOCK.search(b[1]) else 'same', p)
            strip = lambda x: GB.sub(rb'\1X', x)
            if PAIR.search(b[1]) and strip(PAIR.sub(b'', b[1])) == strip(a[1]):
                return ('pair', p)
            return ('other', p)
        with cf.ThreadPoolExecutor(int(os.environ.get('J', '6'))) as ex:
            r = list(ex.map(one, pats))
        c = {k: sum(1 for x in r if x[0] == k) for k in ('same', 'pair', 'other', 'blockless', 'skip', 'asym')}
        print('placesweep %s %s: patterns %d same %d movers %d (with the pair %d, other %d) WL-blocks-without-pair %d '
              'refused %d asymmetric %d' % (t, en, len(pats), c['same'], c['pair'] + c['other'], c['pair'], c['other'],
                                            c['blockless'], c['skip'], c['asym']), flush=True)
        for k, p in r:
            if k in ('other', 'blockless', 'asym'): print('  %s %r' % (k, p[:80]))
        bad += c['other'] + c['blockless'] + c['asym'] + (c['pair'] == 0)
print('placesweep: COMPLETE targets %d bad %d' % (len(tgs), bad))
sys.exit(1 if bad else 0)
