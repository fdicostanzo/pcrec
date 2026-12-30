"""r67 prototype (THROWAWAY): U3's bracket B over the R-67 text, by text. After the #if block: the selector <H>wv (a
scalar body standing for a level: the walk macro's use, then return), then the WV pair of D240 add. 3 and the WL pair
proposed here (#undef <UP>_MF<h>_WL, then OFF's #else-arm line byte for byte). Checks per row: gcc-16 and clang
preprocess the statement to the two-step loop calling <H>wv; answers equal to main's default under gcc and clang.
python3 u3comp.py DIR every"""
import os, re, sys, json, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage2
DIR = sys.argv[1]; EVERY = int(sys.argv[2])
def one(x):
    d = DIR + '/' + x['id']; t = open(d + '/r.c', encoding='latin-1').read()
    m = re.search(r'^#else\n(#define (\w+_WL)\((.*?)\) .*\n)#endif\n', t, re.M)
    wv = re.search(r'^#define (\w+_WV)\((\w+), (\w+), (\w+)\) .*\n', t, re.M)
    S, N, C = wv[2], wv[3], wv[4]; h = C[:-1]
    sel = ('static inline __attribute__((always_inline, unused)) size_t %swv(const unsigned char *%s, size_t %s, size_t %s)\n'
           '{\n    %s(%s, %s, %s) \n    return %s;\n}\n' % (h, S, N, C, wv[1], S, N, C, C))
    pair = '#undef %s\n#define %s(%s, %s, %s) %s = %swv(%s, %s, %s);\n' % (wv[1], wv[1], S, N, C, C, h, S, N, C)
    pair2 = '#undef %s\n%s' % (m[2], m[1])
    on = t.replace(m[0], m[0] + sel + pair + pair2, 1)
    open(d + '/u3.c', 'w', encoding='latin-1').write(on)
    r = {'id': x['id']}
    for cc, nm in ((stage2.GCC, 'gcc'), (stage2.ARM, 'clang')):
        rc, o, e = stage2.sh(cc + ['-E', '-P', 'u3.c'], d)
        r['pp_' + nm] = ('%swv(' % h) in o and ('%sp' % h) not in o.split('static int ' + h[:2] + '__search')[-1] if rc == 0 else 'na'
        rc, _, e = stage2.sh(cc + ['-O2', '-Wall', '-Wextra', '-Werror', '-o', 'u3_' + nm, 'driver.c', 'u3.c'], d)
        r['ans_' + nm] = stage2.sh(['./u3_' + nm, 'subj.bin'], d)[1].strip() if rc == 0 else 'NOBUILD ' + e[:200]
    rc, _, e = stage2.sh(stage2.GCC + ['-O2', '-w', '-o', 'x_ref', 'driver.c', 'a.c'], d)
    r['ref'] = stage2.sh(['./x_ref', 'subj.bin'], d)[1].strip()
    r['ok'] = r['ans_gcc'] == r['ref'] == r['ans_clang']
    return r
rows = [x for x in json.load(open(DIR + '/stage1.json')) if x.get('sites')][::EVERY]
with ThreadPoolExecutor(8) as P: R = list(P.map(one, rows))
from collections import Counter
print('rows', len(R), 'answers equal', sum(r['ok'] for r in R), 'gcc pp calls wv, no one loop', Counter(r['pp_gcc'] for r in R), 'clang', Counter(r['pp_clang'] for r in R))
for r in R:
    if not r['ok']: print('ATTN', r)
