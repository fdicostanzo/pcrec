"""grouprest: counts behind the causes, no clock.  python3 -B facts.py TREE OUT
1. of the 532 patterns whose groups move, how many carry the "enough bytes left" test in the scan, by search; and how many walk to a landmark
2. p09, p10: how often a landmark byte and how often a first byte of the match stands in each text (the tables of SCAN and OFF)
3. (b|c), ([+-])\\d dense: memchr calls a match in today's DFA form"""
import collections, csv, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); TREE, OUT = sys.argv[1:3]
M = list(csv.DictReader(open(H + '/../capnight_evidence/manifest.tsv', encoding='latin-1'), delimiter='\t', quoting=3)); un = lambda s: s.encode('latin-1').decode('unicode_escape').encode('latin-1')
def one(r, *x):
    q = subprocess.run([TREE + '/build/pcrec-harness', '-p', 'rx', '--features', 'all', *(['-e', 'utf8'] if r['enc'].startswith('utf') else []), *x, '-o', '-', '--pattern', un(r['pattern_esc'])], capture_output=True); t = q.stdout.decode('latin-1')
    s = re.search(r'#define RX_DFA_SCAN "(.*?)"', t); return s and s[1], bool(re.search(r'subject_length - scan_position < \d+ULL\) return 0', t))
with ThreadPoolExecutor(8) as p:
    for n, x in (('today\'s searches', []), ('way (d)', ['--memfn=no-window-search'])): print(n, '(search, test in the scan): patterns', dict(collections.Counter(p.map(lambda r: one(r, *x), M))))
def tab(f, name): m = re.search(r'%s\[256\] = \{(.*?)\}' % name, open(f).read(), re.S); return [int(x) for x in re.findall(r'\d+', m[1])]
for i in ('p09', 'p10'):
    d = f'{OUT}/gcc/p1/{i}'; l, b = tab(d + '/sc.c', 'sc_landmark_bytes'), tab(d + '/ta.c', 'ta_can_begin_match'); print(i, 'landmark bytes', bytes(x for x in range(256) if l[x]), 'first bytes', bytes(x for x in range(256) if b[x]))
    for t in ('prose', 'log', 'source', 'records', 'fox', 'dense'): s = open(f'{d}/{t}.txt', 'rb').read(); print('   %-8s landmark %.4f  first byte %.4f of the bytes' % (t, sum(l[c] for c in s) / len(s), sum(b[c] for c in s) / len(s)))
for i in ('g66', 'w80'):
    d = f'{OUT}/gcc/p2/{i}.grp'; c = OUT + '/count.c'; open(c, 'w').write('#include <string.h>\n#include <stdio.h>\nstatic long calls; static void *cnt(const void *p, int c, size_t n) { calls++; return memchr(p, c, n); }\n#define memchr cnt\n#include "%s/sp.c"\n#undef memchr\nint main(void) { static unsigned char b[8192]; FILE *f = fopen("%s/F.txt", "rb"); size_t n = fread(b, 1, sizeof b, f); long m = 0; ptrdiff_t o[SP_NCAPS][2]; rx_iter it = rx_iter_init(b, n); while (sp_next(&it, o) > 0) m++; printf("%%ld matches, %%.3f memchr calls a match\\n", m, (double)calls / m); return 0; }\n' % (d, d))
    subprocess.run(['gcc', '-O2', '-w', '-I', d, '-o', OUT + '/count', c], check=True); print(i, subprocess.run([OUT + '/count'], capture_output=True, text=True).stdout.strip())
