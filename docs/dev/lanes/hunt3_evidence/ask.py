#!/usr/bin/env python3
"""ask.py [-i] [-u] [-U] [-O2] PATTERN TEXT.. : one pattern, every switch set, against libpcre2 (interpreter
with and without auto-possessification, JIT) and Python re. TEXT takes Python escapes; TEXT@N starts at N.
Prints the switch sets that differ and the sets the binary refuses (a refused set was not run: it is no evidence)."""
import ctypes as C, subprocess, sys, tempfile, os, re
here = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(here + '/../../../..')
S = os.environ.get('HUNT_TMP', '/var/tmp/pcrec-pcrec/scratch/hunt3')
SETS = ['', '--engine=vm', '-fno-rev-end', '--harness=no-rev-end-onewalk', '-fno-landmark-walk', '-fno-req-byte', '-fno-req-handoff', '-fno-req-run', '-fno-offset-skip', '-fno-start-set',
 '--harness=no-end-window', '--harness=no-start-pinned', '--harness=no-start-landing', '--harness=no-start-width', '--harness=no-min-width', '-fno-scan-edge', '--harness=no-view-edge', '--harness=no-anchored-dfa',
 '--harness=no-ctx-node', '-fno-long-lookaround-dfa', '--harness=no-rev-floor', '-fprefilter', '-fno-prefilter', '--no-captures', '--no-captures -fno-rev-end', '--tune=-2', '--tune=2']
p2 = C.CDLL('libpcre2-8.so.0')
for f in ('pcre2_compile_8','pcre2_match_data_create_8','pcre2_get_ovector_pointer_8','pcre2_match_context_create_8'): getattr(p2, f).restype = C.c_void_p
def code(pat, fl, extra):
    e = C.c_int(); o = C.c_size_t()
    opt = (8 if 'i' in fl else 0) | (0x00080000 if 'u' in fl else 0) | (0x00020000 if 'U' in fl or 'u' in fl else 0) | 0x40 | extra
    c = p2.pcre2_compile_8(pat, C.c_size_t(len(pat)), C.c_uint32(opt), C.byref(e), C.byref(o), None)
    if not c: sys.exit(f'pcre2 refuses: error {e.value} at {o.value}')
    return C.c_void_p(c)
def p2ask(c, s, st, ng, mo=0):
    md = C.c_void_p(p2.pcre2_match_data_create_8(C.c_uint32(ng + 1), None))
    rc = p2.pcre2_match_8(c, s, C.c_size_t(len(s)), C.c_size_t(st), C.c_uint32(mo), md, None)
    if rc == -1: return None
    if rc < 0: return f'error {rc}'
    ov = C.cast(p2.pcre2_get_ovector_pointer_8(md), C.POINTER(C.c_size_t))
    return [(ov[2*i], ov[2*i+1]) if i < rc and ov[2*i] != 2**64-1 else None for i in range(ng + 1)]
DRV = r'''
#include <stdio.h>
#include <stdlib.h>
int main(int c, char **v) { static unsigned char b[1<<20]; size_t n = fread(b, 1, sizeof b, stdin); ptrdiff_t k[RX_NCAPS + 1][2];
 for (int i = 0; i <= RX_NCAPS; i++) k[i][0] = k[i][1] = -1;
 int r = rx_search(b, n, (size_t)atol(v[1]), k); if (r != 1) { printf("%d\n", r); return 0; }
 for (int i = 0; i < RX_NCAPS; i++) printf("%td,%td ", k[i][0], k[i][1]); return 0; }
'''
def main():
    a = sys.argv[1:]; fl = ''; O = '-O0'
    while a and a[0] in ('-i', '-u', '-U', '-O2'):
        if a[0] == '-O2': O = '-O2'
        else: fl += a[0][1]
        a.pop(0)
    pat = a[0].encode(); texts = []
    for t in a[1:]:
        m = re.match(r'(.*)@(\d+)$', t, re.S); st = 0
        if m: t, st = m[1], int(m[2])
        t = t.encode().decode('unicode_escape'); texts.append((t.encode('utf-8' if 'u' in fl else 'latin-1'), st))
    c1, c2, c3 = code(pat, fl, 0), code(pat, fl, 0x4000 | 0x10000), code(pat, fl, 0); p2.pcre2_jit_compile_8(c3, 1)
    n = C.c_uint32(); p2.pcre2_pattern_info_8(c1, 4, C.byref(n)); ng = n.value
    want = []
    for s, st in texts:
        x = [p2ask(c1, s, st, ng, 0x2000), p2ask(c2, s, st, ng, 0x2000), p2ask(c3, s, st, ng)]
        want.append(x[1]); print(f'{s!r}@{st}: pcre2', x[0], '' if x[0] == x[1] == x[2] else f'NO_AUTO {x[1]} JIT {x[2]}')
        try:
            m = re.compile(pat, (re.I if 'i' in fl else 0)).search(s, st) if 'u' not in fl else 0
            if m != 0: print('    python', [m.span(i) if m.span(i)[0] >= 0 else None for i in range(ng + 1)] if m else None)
        except Exception as e: pass
    d = tempfile.mkdtemp(dir=S); os.environ['TMPDIR'] = S; nd = ok = ref = 0
    for i, o in enumerate(SETS):
        f = f'{d}/{i}'
        r = subprocess.run([W + '/build/pcrec-harness', '--features', 'all', *(['-i'] if 'i' in fl else []), *(['-e', 'utf8'] if 'u' in fl else []), *(['--ucp'] if 'U' in fl else []), *o.split(), '-o', '-', '--pattern', pat], capture_output=True)
        if r.returncode: ref += 1; print(f'  [{o}] REFUSED, says nothing: {r.stderr.decode()[:90].strip()}'); continue
        open(f + '.c', 'wb').write(r.stdout + DRV.encode())
        g = subprocess.run(['gcc', O, '-w', '-o', f, f + '.c'], capture_output=True)
        if g.returncode: print(f'  [{o}] GCC FAILS', g.stderr.decode()[:300]); continue
        for (s, st), w in zip(texts, want):
            try: q = subprocess.run([f, str(st)], input=s, capture_output=True, timeout=20)
            except subprocess.TimeoutExpired: print(f'  [{o}] {s[:40]!r}@{st} TIMEOUT'); nd += 1; continue
            t = q.stdout.decode().split()
            got = None if t == ['0'] else [tuple(map(int, x.split(','))) for x in t] if t and ',' in t[0] else f'rc {t} exit {q.returncode}'
            if isinstance(got, list): got = [None if x[0] < 0 else x for x in got]
            w2 = w[:len(got)] if isinstance(got, list) and isinstance(w, list) else w
            if got != w2: print(f'  [{o}] {s[:60]!r}@{st} DIFFERS {got}'); nd += 1
            else: ok += 1
    print(f'{nd} differ, {ok} agree, {ref} sets refused')
main()
