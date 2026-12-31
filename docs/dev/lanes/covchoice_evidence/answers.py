"""covchoice answers: python3 -I answers.py OUT RESULT..   every program's (matches, hash) on every text against libpcre2's own find-all.  J processes"""
import ctypes as C, ctypes.util, csv, os, sys
from multiprocessing import Pool
D = sys.argv[1]; P = C.CDLL(ctypes.util.find_library('pcre2-8')); v = C.c_void_p; z = C.c_size_t
P.pcre2_compile_8.restype = v; P.pcre2_compile_8.argtypes = [C.c_char_p, z, C.c_uint32, C.POINTER(C.c_int), C.POINTER(z), v]
P.pcre2_match_data_create_from_pattern_8.restype = v; P.pcre2_match_data_create_from_pattern_8.argtypes = [v, v]
P.pcre2_get_ovector_pointer_8.restype = C.POINTER(z); P.pcre2_get_ovector_pointer_8.argtypes = [v]
P.pcre2_match_8.argtypes = [v, C.c_char_p, z, z, C.c_uint32, v, v]; P.pcre2_jit_compile_8.argtypes = [v, C.c_uint32]
def text(p):
    s = open(p, 'rb').read()
    if '.set' not in p: return s
    a, m = s[0], len(s) - 1 - s[0]; t = bytearray(65536); x = 88172645463325252; M = 2**64 - 1
    for j in range(65536):
        x ^= x << 13 & M; x ^= x >> 7; x ^= x << 17 & M; u = x >> 20; t[j] = s[1 + (u >> 1) % a] if u & 1 else s[1 + a + (u >> 1) % m]
    return bytes(t)
def one(j):
    r, ts = j; e = C.c_int(); o = z(); pat = r['pattern_esc'].encode('latin-1').decode('unicode_escape').encode('latin-1')
    c = P.pcre2_compile_8(pat, len(pat), (8 if r['icase'] == '1' else 0) | (0x04080000 if r['enc'] == 'utf8' else 0), C.byref(e), C.byref(o), None)
    if not c: return [(r['id'], '-', 'NOCOMPILE %d' % e.value)]
    P.pcre2_jit_compile_8(c, 1); md = P.pcre2_match_data_create_from_pattern_8(c, None); ov = P.pcre2_get_ovector_pointer_8(md); out = []
    for p in ts.split():
        s = text(D + '/' + p); H = 1469598103934665603; m = 0; f = lambda H, x: (H ^ x) * 1099511628211 & 2**64 - 1
        if p.endswith('/short'):
            q = 0
            for i in range(256):
                l = 8 + i * 37 % 33; g = P.pcre2_match_8(c, s[q:q + l], l, 0, 0, md, None); H = f(H, 1 if g > 0 else 0)
                if g > 0: m += 1; H = f(f(H, ov[0]), ov[1])
                q += l
        else:
            q = 0; n = len(s)
            while q <= n and P.pcre2_match_8(c, s, n, q, 0, md, None) > 0: H = f(f(H, ov[0]), ov[1]); m += 1; q = ov[1] if ov[1] > ov[0] else ov[0] + 1
        out.append((r['id'], p.split('/')[-1], '%d %016x' % (m, H)))
    return out
if __name__ == '__main__':
    T = dict(l.rstrip('\n').split('\t') for l in open(D + '/texts.tsv')); R = [r for r in csv.DictReader(open(D + '/rows.tsv', encoding='latin-1'), delimiter='\t', quoting=3) if r['arms'] != '-']
    with Pool(int(os.environ.get('J', '4'))) as p: W = {(i, t): a for x in p.imap_unordered(one, [(r, T[r['id']]) for r in R]) for i, t, a in x}
    red = {}; n = 0
    for f in sys.argv[2:]:
        for l in open(f):
            x = l.rstrip('\n').split('\t')
            if x[0] in ('ROUND', 'BAD'): continue
            n += 1; g = '%s %s' % (x[6], x[7])
            if W.get((x[0], x[4])) != g: red.setdefault((x[0], x[4]), set()).add((x[1], g, W.get((x[0], x[4]))))
    nc = {k[0] for k, a in W.items() if 'NOC' in a}; real = {k: v for k, v in red.items() if k[0] not in nc}; self_ = [k for k, v in red.items() if len({g for _, g, _ in v}) > 1]
    print('answers: lines', n, 'cells', len(W), 'libpcre2 refuses', sorted((r['id'], r['pattern_esc'], W[r['id'], '-']) for r in R if r['id'] in nc), 'RED cells (pcrec against libpcre2)', len(real), list(real.items())[:6], 'arms that disagree', self_[:6])
