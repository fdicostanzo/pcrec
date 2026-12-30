"""The patterns with an '&' for the finisher's gate, and how many reach row 1.
  and_reach.py list TREE > and_patterns.txt     the patterns of the two tables of tests/bool_ops*, escaped for --patterns-file
  and_reach.py count TRACEBIN and_patterns.txt  counts, for each arm, the patterns answered by `and-refused` and by
                                                `boundary-refused`; exit 1 below the floor
TRACEBIN: a build with -DPCREC_CAND_TRACE."""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ARMS = (('', 40), ('--engine=dfa', 40), ('--engine=vm', 200), ('-e utf8 --ucp', 45), ('-e utf8 --ucp --engine=vm', 200))
def esc(b):
    return ''.join({92: '\\\\', 10: '\\n', 9: '\\t', 13: '\\r'}.get(c, chr(c) if 32 < c < 127 and c != 35 or c == 32
                   else '\\x%02x' % c) for c in b)
def unesc(s):
    out, i = bytearray(), 0
    while i < len(s):
        if s[i] != '\\': out += s[i].encode(); i += 1
        elif s[i + 1] == 'x': out.append(int(s[i + 2:i + 4], 16)); i += 4
        else: out += {'n': b'\n', 't': b'\t', 'r': b'\r', '\\': b'\\'}[s[i + 1]]; i += 2
    return bytes(out)
if sys.argv[1] == 'list':
    pats = set()
    for f, col in (('tests/bool_ops_d27/cases.tsv', 0), ('tests/bool_ops/refusals.tsv', 2)):
        for l in open(sys.argv[2] + '/' + f, 'rb'):
            c = l.rstrip(b'\n').split(b'\t')
            if l[:1] != b'#' and len(c) > col and b'&' in c[col]: pats.add(c[col])
    print('\n'.join(esc(p) for p in sorted(pats)))
else:
    pats = [unesc(l.rstrip('\n')) for l in open(sys.argv[3])]
    bad = 0
    for arm, floor in ARMS:
        def one(p):
            r = subprocess.run([sys.argv[2].encode(), b'-p', b'rx', b'--features', b'all,bool-ops', b'-o', b'/dev/null',
                                *arm.encode().split(), b'--pattern', p], capture_output=True, timeout=60)
            return [r.stderr.count(b'finisher\tmatch\t' + k) > 0 for k in (b'and-refused', b'boundary-refused')]
        with ThreadPoolExecutor(8) as ex: got = list(ex.map(one, pats))
        n = [sum(g[k] for g in got) for k in (0, 1)]
        print('%-28s %d patterns: and-refused %d (floor %d), boundary-refused %d' % (arm or 'default', len(pats), n[0], floor, n[1]))
        bad |= n[0] < floor
    sys.exit(bad)
