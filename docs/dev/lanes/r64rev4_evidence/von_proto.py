#!/usr/bin/env python3
"""r64rev4 (ruling R-1, R-2): the macro's SIMD SIDE, made BY HAND on real
artifacts with a vector level ON (walk_vector.md rev 4 §0.5 (P), §0.9).
Throwaway text, never kit text. No timing.

Per pattern (ROWS) it compiles, with build/pcrec at main 3a139fb2d:
  rd.c       the DEFAULT build (no -fmemfn-simd), prefix `rd`: the answer
             reference (a separate compile, not the subject's own text);
  on.c       today's ON artifact, `-fmemfn-simd=armv8-a`, prefix `rx` (its
             walk is inline at ON today: no walk vector row exists);
  onmac.c    on.c with rev 4's macro (§0, as macro_proto.py): the ON text
             with no level rendered (only (a) of §0.5);
  von.c      onmac.c plus §0.5 (b) as WHOLE INSERTED LINES after the macro's
             #define: `#include <arm_neon.h>`, the q16 tables, `__body` (its
             statement the macro's use), the q16 level body (rev 3
             §3.4.4/§4.3: V's bitmap membership with the `bb` lookup and the
             first-lane reduction, r64rev3_evidence/wv_cand.c's checked
             candidate), the selector `<H>wv` (body: one call to `__q16`),
             then `#undef <UP>_MF<h>_WV` and the redefinition
             `#define <UP>_MF<h>_WV(S, N, C) C = <H>wv(S, N, C);`.
CHECKS, each against a named text:
  T1 onmac against on.c: preprocessed C tokens equal (gcc-16 and clang);
  T2 von.c MINUS its inserted lines IS onmac.c (difflib: insertions only, whole
     lines), so the ON text minus brackets is the OFF-shaped text;
  T3 R-2's NARROW exclusivity rule over von.c's inserted lines (EXCL below;
     rev 4.1, review r414 W4-W6: today's DETECTOR `^\s*#` over every inserted
     line, `#include` only of an ADMITTED level's header, read from the levels
     dumper tests/memfn/simd_levels.c, as simd_floor_check.py does), and its
     plants, each of which must go RED: S5892 a redefinition of ANOTHER name;
     S5893 this name with another body; S5893 indented by four spaces (W5); an
     indented `#if 0`/`#endif` pair (W5); `#include <stdio.h>`, no admitted
     level's header (W4); S5894 an extra statement after the call (the `$`
     anchor, W6); S5895 another site's stem (W6);
  D  S5898 (main's plant): the admitted pair moved INSIDE the matcher's body.
     The lint judges shape, not place, so it reads clean; today's leg (d)
     (tests/memfn/routing_shape.py, conditionals only) reads clean; the
     AMENDED leg (d) (routing_shape.check plus: no function body holds an
     `#undef`/`#define` of a walk name `<UP>_MF<h>_WV`) must go RED. Its answers
     against the default build at gcc-16 -O2 are printed (a lint-only class);
  T4 preprocessed von.c: the statement holds `C = <H>wv(S, N, C);` where the
     macro stood (the same name now stands for the function), and the loop
     text `C++` / `K++` survives only inside `__body`;
  C  von.c compiles clean at -O2 and -O3 with gcc-16 and Apple clang, -Wall
     -Wextra -Wshadow -Werror;
  A  answers: von against rd, every (subject, search_from) of a generated
     set, subject's end against a PROT_NONE page (an over-read faults);
  M  machine code: objdump of von.o and on.o, counts of the q16 body's NEON
     instructions (tbl, cmtst, shrn) in each, so the vector body is IN von
     and absent from today's ON build.
Usage: von_proto.py PCREC OUTDIR   (prints the report; rc 1 on any failure)
"""
import difflib, os, re, subprocess, sys

PC, OUT = sys.argv[1:3]
TREE = os.path.dirname(os.path.dirname(os.path.abspath(PC)))   # PCREC is <tree>/build/pcrec
sys.path.insert(0, os.path.join(TREE, 'tests', 'memfn'))
import routing_shape, target_text   # C18's leg (d) and its level-table reader, read-only
ROWS = [('v01', ['--no-captures'], r'\d{8}'),
        ('v02', ['--no-captures'], r'[aeiou0-9_]{2}[A-Z]'),
        ('v03', [], r'\w*\b\w')]
CCS = ['gcc-16', 'clang']
WALK = re.compile(r'while \((rx_mf(\d+))_c( [+-] \d+)? < rx_mf\d+_n && !\(.*?\)\) rx_mf\d+_c\+\+; ')
TABW = re.compile(r'\{ size_t (rx_mf(\d+))_k = rx_mf\d+_c; while \(rx_mf\d+_k( [+-] \d+)? < rx_mf\d+_n && '
                  r'!rx_mf\d+_st\[rx_mf\d+_s\[rx_mf\d+_k(?: [+-] \d+)?\]\]\) rx_mf\d+_k\+\+; '
                  r'rx_mf\d+_c = rx_mf\d+_k; \} ')
DEFPOINT = '\n#ifndef __has_attribute\n'
TOK = re.compile(r'''\s*(?:([A-Za-z_]\w*)|(\.?\d(?:[eEpP][+-]|[\w.])*)|("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|'''
                 r'''(<<=|>>=|\.\.\.|->|\+\+|--|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^!=<>]=|##|[^\s]))''')

# R-2's NARROW exclusivity rule, as a grep-able pattern pair. An inserted
# preprocessor line is admitted ONLY as
#   (i)  `#include <...>`, as C18 admits today; or
#   (ii) `#undef NAME` IMMEDIATELY followed by
#        `#define NAME(P1, P2, P3) P3 = <stem>wv(P1, P2, P3);`
#        where NAME(P1, P2, P3) is a function-like macro the OFF text defines
#        (this site's own `<UP>_MF<h>_WV`, the same parameter list) and <stem>
#        is P3's own `<prefix>_mf<h>_` stem.
#
# rev 4.1 (review r414 W4-W6): the DETECTOR is today's, `^\s*#` over EVERY
# inserted line (simd_floor_check.py's EXCLUSIVITY loop), so an indented
# directive is judged, never skipped; (i) admits only an ADMITTED level's
# header, as today; (ii) is written with NAMED groups, and the stem is tied to
# the name: <stem> uppercased is NAME without its `WV` (`rx_mf1_` <-> `RX_MF1_`).
DIRECTIVE = re.compile(r'^\s*#')
EXCL_INC = re.compile(r'^#include <(?P<hdr>[^>]*)>$')
EXCL_UNDEF = re.compile(r'^#undef (?P<name>[A-Z_][A-Z0-9_]*_MF[0-9]+_WV)$')
EXCL_REDEF = (r'^#define (?P<name>{name})\((?P<p1>{ident}), (?P<p2>{ident}), (?P<p3>{ident})\) '
              r'(?P=p3) = (?P<stem>{stem})wv\((?P=p1), (?P=p2), (?P=p3)\);$')
IDENT = r'[A-Za-z_][A-Za-z0-9_]*'


def excl(inserted, off_text, headers):
    """R-2's rule over the inserted lines (in order). `headers`: the admitted
    levels' headers at this target. Returns a list of reds."""
    reds = []
    offdefs = dict(re.findall(r'^#define ([A-Z_][A-Z0-9_]*_MF[0-9]+_WV)\(([^)]*)\) ', off_text, re.M))
    i = 0
    while i < len(inserted):
        l = inserted[i]
        if not DIRECTIVE.match(l):
            i += 1
            continue
        m = EXCL_INC.match(l)
        if m and m.group('hdr') in headers:
            i += 1
            continue
        m = EXCL_UNDEF.match(l)
        if m and m.group('name') in offdefs and i + 1 < len(inserted):
            name = m.group('name')
            ps = [x.strip() for x in offdefs[name].split(',')]
            stem = ps[2][:-1] if len(ps) == 3 and ps[2].endswith('_c') else None
            ok = stem is not None and stem.upper() == name[:-2]
            r = re.match(EXCL_REDEF.format(name=re.escape(name), ident=IDENT, stem=re.escape(stem or '\x00')),
                         inserted[i + 1]) if ok else None
            if r and [r.group('p1'), r.group('p2'), r.group('p3')] == ps:
                i += 2
                continue
            reds.append(f'redefinition of {name} not of the admitted shape: {inserted[i + 1]!r}')
            i += 2
            continue
        reds.append(f'inserted preprocessor line not admitted: {l!r}')
        i += 1
    return reds


# S5898's net: leg (d) AMENDED. Today's leg (d) (routing_shape.check) reds a
# CONDITIONAL directive in a function body; the amendment adds: no function
# body holds an `#undef`/`#define` of a walk name. Bodies are routing_shape's
# own (a column-0 `{` line to its column-0 `}` line).
WALK_DIRECTIVE = re.compile(r'^\s*#\s*(define|undef)\s+[A-Z_][A-Z0-9_]*_MF[0-9]+_WV\b')


def leg_d(text, amended):
    _, why = routing_shape.check(text)
    if amended:
        for name, _, body in routing_shape.bodies(text.split('\n')):
            for ln in body:
                if WALK_DIRECTIVE.match(ln):
                    why.append(f'{name or "(a function)"} holds a walk-name directive: {ln.strip()}')
                    break
    return why


def tokens(path, cc):
    r = subprocess.run([cc, '-E', '-P', '-w', path], capture_output=True, text=True, encoding='latin-1')
    return [m.group(0).strip() for m in TOK.finditer(r.stdout) if m.group(0).strip()] if r.returncode == 0 else None


def splice_mac(src):
    hits = [(m, 'cmp') for m in WALK.finditer(src)] + [(m, 'tab') for m in TABW.finditer(src)]
    assert len(hits) == 1, f'{len(hits)} walk pieces'
    m, form = hits[0]
    h = m.group(1)
    S, N, C = h + '_s', h + '_n', h + '_c'
    up = h.upper() + '_WV'
    params = f'{S}, {N}, {C}'
    define = f'#define {up}({params}) {m.group(0)}\n'
    at = src.rfind(DEFPOINT, 0, m.start()) + 1
    assert at > 0
    mac = src[:at] + define + src[at:m.start()] + f'{up}({params}) ' + src[m.end():]
    d = int((m.group(3) or ' + 0').replace(' ', ''))
    return mac, dict(h=h, S=S, N=N, C=C, up=up, params=params, at=at, deflen=len(define), form=form, d=d)


def bitmap(d, macsrc, info, wd):
    """The stop set, read off the macro itself: x is a stop iff the walk does
    not step from C = 0 with S[d] = x and N = d + 1."""
    probe = macsrc + (
        f'\n#include <stdio.h>\nint main(void) {{ unsigned char b[32] = {{0}};\n'
        f' for (unsigned x = 0; x < 256; x++) {{ unsigned char s[32] = {{0}}; s[{d}] = (unsigned char)x;\n'
        f'  const unsigned char *{info["S"]} = s; size_t {info["N"]} = {d + 1}, {info["C"]} = 0;\n'
        f'  {info["up"]}({info["params"]}) if ({info["C"]} == 0) b[x >> 3] |= (unsigned char)(1u << (x & 7)); }}\n'
        f' for (int i = 0; i < 32; i++) printf("%u%s", b[i], i < 31 ? "," : "\\n"); return 0; }}\n')
    open(f'{wd}/probe.c', 'w', encoding='latin-1').write(probe)
    subprocess.run(['gcc-16', '-O1', '-w', '-o', f'{wd}/probe', f'{wd}/probe.c'], check=True)
    return subprocess.run([f'{wd}/probe'], capture_output=True, text=True, check=True).stdout.strip()


def level_text(info, bm):
    h, S, N, C, d, up, P = info['h'], info['S'], info['N'], info['C'], info['d'], info['up'], info['params']
    pd = f' + {d}' if d else ''
    md = f' - {d}' if d else ''
    sig = f'(const unsigned char *{S}, size_t {N}, size_t {C})'
    return (
        '#include <arm_neon.h>\n'
        f'static const unsigned char {h}_wvm[32] = {{ {bm} }};\n'
        f'static const unsigned char {h}_wvb[16] = {{ 1, 2, 4, 8, 16, 32, 64, 128, 1, 2, 4, 8, 16, 32, 64, 128 }};\n'
        f'static inline __attribute__((always_inline, unused)) size_t {h}_wv__body{sig}\n'
        f'{{\n    {up}({P}) \n    return {C};\n}}\n\n'
        f'static inline __attribute__((always_inline)) uint64_t {h}_wv__q16b(const unsigned char *{h}_p, uint8x16x2_t {h}_t, uint8x16_t {h}_bb)\n'
        f'{{\n    const uint8x16_t {h}_x = vld1q_u8({h}_p);\n'
        f'    const uint8x16_t {h}_y = vqtbl2q_u8({h}_t, vshrq_n_u8({h}_x, 3));\n'
        f'    const uint8x16_t {h}_z = vqtbl1q_u8({h}_bb, vandq_u8({h}_x, vdupq_n_u8(7)));\n'
        f'    return vget_lane_u64(vreinterpret_u64_u8(vshrn_n_u16(vreinterpretq_u16_u8(vtstq_u8({h}_y, {h}_z)), 4)), 0);\n}}\n'
        f'static inline __attribute__((always_inline)) size_t {h}_wv__q16{sig}\n'
        f'{{\n    if ({C}{pd} >= {N} || {N} - ({C}{pd}) < 16) return {h}_wv__body({P});\n'
        f'    const uint8x16x2_t {h}_t = {{ {{ vld1q_u8({h}_wvm), vld1q_u8({h}_wvm + 16) }} }};\n'
        f'    const uint8x16_t {h}_bb = vld1q_u8({h}_wvb);\n'
        f'    size_t {h}_i = {C}{pd};\n'
        f'    for (; {N} - {h}_i >= 16; {h}_i += 16) {{ uint64_t {h}_m = {h}_wv__q16b({S} + {h}_i, {h}_t, {h}_bb); '
        f'if ({h}_m) return {h}_i + ((size_t)__builtin_ctzll({h}_m) >> 2){md}; }}\n'
        f'    if ({h}_i == {N}) return {N}{md};\n'
        f'    uint64_t {h}_m = {h}_wv__q16b({S} + ({N} - 16), {h}_t, {h}_bb);\n'
        f'    return {h}_m ? {N} - 16 + ((size_t)__builtin_ctzll({h}_m) >> 2){md} : {N}{md};\n}}\n\n'
        f'static inline __attribute__((always_inline)) size_t {h}_wv{sig}\n'
        f'{{\n    return {h}_wv__q16({P});\n}}\n\n'
        f'#undef {up}\n#define {up}({P}) {C} = {h}_wv({P});\n')


DRIVER = r'''
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stddef.h>
#include <sys/mman.h>
#include <unistd.h>
int rd_search(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
int rx_search(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
static uint64_t rs = 88172645463325252ull;
static unsigned rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (unsigned)(rs >> 11); }
int main(void)
{
    static const char *pools[] = { "0123456789", "abcxyz ", "aeiouAEZ09_ -", "ab\xc3\xa9 !?", "", "Zq " };
    long pg = sysconf(_SC_PAGESIZE);
    unsigned char *reg = mmap(NULL, (size_t)(2 * pg), PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0);
    mprotect(reg + pg, (size_t)pg, PROT_NONE);
    unsigned long calls = 0, bad = 0;
    for (unsigned t = 0; t < 30000; t++) {
        size_t n = t < 2000 ? t % 80 : rnd() % 600;
        unsigned dens = rnd() % 101, pa = rnd() % 6, pb = rnd() % 6;
        unsigned char *s = reg + pg - n;
        for (size_t j = 0; j < n; j++) {
            const char *p = (rnd() % 100 < dens) ? pools[pa] : pools[pb];
            size_t pl = strlen(p);
            s[j] = pl ? (unsigned char)p[rnd() % pl] : (unsigned char)(rnd() % 256);
        }
        size_t f0 = n > 40 ? n - 40 : 0;
        for (size_t f = 0; f <= n; f = (f < 40 || f >= f0) ? f + 1 : f + 1 + rnd() % 23) {
            ptrdiff_t a[64][2], b[64][2];
            memset(a, 0, sizeof a); memset(b, 0, sizeof b);
            int ra = rd_search(s, n, f, a), rb = rx_search(s, n, f, b);
            calls++;
            if (ra != rb || (ra == 1 && (a[0][0] != b[0][0] || a[0][1] != b[0][1]))) {
                if (!bad) fprintf(stderr, "first: n %zu from %zu rd %d [%td,%td] rx %d [%td,%td]\n", n, f, ra, a[0][0], a[0][1], rb, b[0][0], b[0][1]);
                bad++;
            }
        }
    }
    printf("calls %lu mismatches %lu\n", calls, bad);
    return bad != 0;
}
'''


def neon_counts(obj):
    t = subprocess.run(['objdump', '-d', '--no-show-raw-insn', obj], capture_output=True, text=True).stdout
    ins = [re.sub(r'^\s*[0-9a-f]+:\s*', '', l).split()[0].split('.')[0] for l in t.splitlines()
           if re.match(r'^\s*[0-9a-f]+:\s+\S', l)]   # llvm-objdump spells `tbl.16b`
    return {k: sum(1 for x in ins if x == k) for k in ('tbl', 'cmtst', 'shrn')}


def main():
    global HEADERS
    fails = 0
    os.makedirs(OUT, exist_ok=True)
    # the admitted levels' headers at armv8-a, from the kit's own levels dumper
    # (run_simd_floor.sh's build line), read by target_text as C18 reads them
    subprocess.run(['gcc-16', '-O2', '-I', f'{TREE}/memfn/include', '-o', f'{OUT}/simd_levels',
                    f'{TREE}/tests/memfn/simd_levels.c', f'{TREE}/build/libpcrec.a'], check=True)
    levels, targets = target_text.read_table(f'{OUT}/simd_levels')
    HEADERS = {l['header'] for t in targets if t['name'] == 'armv8-a' for l in target_text.admitted(t, levels)}
    print(f'admitted headers at armv8-a (levels dumper): {sorted(HEADERS)}')
    for vid, args, pat in ROWS:
        wd = f'{OUT}/{vid}'
        os.makedirs(wd, exist_ok=True)
        subprocess.run([PC, '-p', 'rd', '--features', 'all', *args, '-o', f'{wd}/rd.c', '--pattern', pat], check=True)
        subprocess.run([PC, '-p', 'rx', '--features', 'all', *args, '-fmemfn-simd=armv8-a', '-o', f'{wd}/on.c',
                        '--pattern', pat], check=True)
        on = open(f'{wd}/on.c', encoding='latin-1').read()
        onmac, info = splice_mac(on)
        bm = bitmap(info['d'], onmac, info, wd)
        lv = level_text(info, bm)
        cut = info['at'] + info['deflen']
        von = onmac[:cut] + lv + onmac[cut:]
        for name, txt in (('onmac', onmac), ('von', von)):
            open(f'{wd}/{name}.c', 'w', encoding='latin-1').write(txt)
        print(f'--- {vid} {pat!r} form {info["form"]} d {info["d"]} macro {info["up"]}')
        # T1
        t1 = True
        for cc in CCS:
            tm, to = tokens(f'{wd}/onmac.c', cc), tokens(f'{wd}/on.c', cc)
            t1 = t1 and tm is not None and tm == to
        print(f'T1 onmac vs on.c (today ON), tokens gcc-16+clang: {"equal" if t1 else "DIFFER"}')
        # T2
        a, b = onmac.split('\n'), von.split('\n')
        ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
        ins = [l for tag, i1, i2, j1, j2 in ops if tag == 'insert' for l in b[j1:j2]]
        only_ins = all(tag in ('equal', 'insert') for tag, *_ in ops)
        print(f'T2 von minus inserted lines == onmac: {"yes" if only_ins else "NO"} ({len(ins)} whole lines inserted)')
        # T3 + plants (rev 4.1: ids S5892-S5895 from main; W4-W6's controls)
        reds = excl(ins, onmac, HEADERS)
        print(f'T3 R-2 narrow exclusivity over the inserted lines: {"clean" if not reds else "RED " + "; ".join(reds)}')
        up, isdef = info['up'], (lambda l: l.startswith(f'#define {info["up"]}('))
        plants = [
            ('S5892 redefine ANOTHER name RX_MF9_WV',
             [l.replace(f'#undef {up}', '#undef RX_MF9_WV') if l.startswith('#undef') else
              l.replace(f'#define {up}(', '#define RX_MF9_WV(') if isdef(l) else l for l in ins]),
            ('S5893 this name, other body (`= <H>wv__body(`)',
             [re.sub(r' = (\w+)wv\(', r' = \1wv__body(', l) if isdef(l) else l for l in ins]),
            ('S5893 indented by four spaces (W5)',
             ['    ' + re.sub(r' = (\w+)wv\(', r' = \1wv__body(', l) if isdef(l) else
              ('    ' + l if l.startswith(f'#undef {up}') else l) for l in ins]),
            ('an indented `#if 0` / `#endif` pair (W5)', ['    #if 0', '    #endif'] + ins),
            ('`#include <stdio.h>`, no admitted level\'s header (W4)', ['#include <stdio.h>'] + ins),
            ('S5894 an extra statement after the call (the `$` anchor, W6)',
             [l + f' {info["C"]}++' if isdef(l) else l for l in ins]),
            ('S5895 another site\'s stem (W6)',
             [l.replace(f'= {info["h"]}_wv(', '= rx_mf2_wv(') if isdef(l) else l for l in ins]),
        ]
        missed = 0
        for label, txt in plants:
            r = excl(txt, onmac, HEADERS)
            missed += not r
            print(f'T3 plant {label}: {"RED (caught): " + r[0][:90] if r else "clean (MISSED)"}')
        # D: S5898, the admitted pair moved INSIDE the matcher's body
        pair = lv.rstrip('\n').split('\n')[-2:]
        assert pair[0].startswith('#undef') and pair[1].startswith('#define'), pair
        vd = von.replace('\n'.join(pair) + '\n', '', 1)
        use = vd.rfind(f'{up}({info["params"]}) ')   # the statement's use (the last one; __body's is above)
        sol = vd.rfind('\n', 0, use) + 1
        vd = vd[:sol] + '\n'.join(pair) + '\n' + vd[sol:]
        open(f'{wd}/von_inbody.c', 'w', encoding='latin-1').write(vd)
        opsd = difflib.SequenceMatcher(None, a, vd.split('\n'), autojunk=False).get_opcodes()
        insd = [l for tag, i1, i2, j1, j2 in opsd if tag == 'insert' for l in vd.split('\n')[j1:j2]]
        rd_l, rd_t, rd_a = excl(insd, onmac, HEADERS), leg_d(vd, False), leg_d(vd, True)
        base_t, base_a = leg_d(von, False), leg_d(von, True)
        inbody = [n for n, _, body in routing_shape.bodies(vd.split('\n')) if any(x in body for x in pair)]
        print(f'D  unplanted von: leg (d) today {"clean" if not base_t else "RED " + base_t[0]}, '
              f'amended {"clean" if not base_a else "RED " + base_a[0]}')
        print(f'D  plant S5898 the pair inside {inbody or "NO BODY"}: lint {"clean" if not rd_l else "RED"}; '
              f'leg (d) today {"clean (MISSED)" if not rd_t else "RED " + rd_t[0]}; '
              f'amended {"RED (caught): " + rd_a[0][:90] if rd_a else "clean (MISSED)"}')
        subprocess.run(['gcc-16', '-O2', '-w', '-c', '-o', f'{wd}/rd.o', f'{wd}/rd.c'], check=True)
        open(f'{wd}/driver.c', 'w').write(DRIVER)
        sd = subprocess.run(['gcc-16', '-O2', '-w', '-c', '-o', f'{wd}/vd.o', f'{wd}/von_inbody.c'],
                            capture_output=True, text=True)
        ad = None
        if sd.returncode == 0 and subprocess.run(['gcc-16', '-O2', '-w', '-o', f'{wd}/drv.vd', f'{wd}/driver.c',
                                                  f'{wd}/rd.o', f'{wd}/vd.o']).returncode == 0:
            ad = subprocess.run([f'{wd}/drv.vd'], capture_output=True, text=True, timeout=600)
        print(f'D  plant S5898 at gcc-16 -O2: compiles {"yes" if sd.returncode == 0 else "NO"}; answers vs default '
              f'build: {ad.stdout.strip() if ad else "not run"} (a lint-only class when 0)')
        fails += missed + bool(rd_l) + bool(base_t) + bool(base_a) + (not rd_a) + (not inbody)
        # T4
        pp = subprocess.run(['gcc-16', '-E', '-P', '-w', f'{wd}/von.c'], capture_output=True, text=True,
                            encoding='latin-1').stdout
        call = f'{info["C"]} = {info["h"]}_wv({info["params"]});'
        step = f'{info["h"]}_k++' if info['form'] == 'tab' else f'{info["C"]}++'
        body_at = pp.find(f'{info["h"]}_wv__body(const')
        body_end = pp.find('\n}', body_at)
        pp_on = subprocess.run(['gcc-16', '-E', '-P', '-w', f'{wd}/on.c'], capture_output=True, text=True,
                               encoding='latin-1').stdout
        loops = [m.start() for m in re.finditer(re.escape(step), pp)]
        inside = sum(1 for x in loops if body_at < x < body_end)
        today = pp_on.count(step)
        # the walk's step leaves the statement and lives in __body once; every
        # other use of the same text (the resume step `C++`) is untouched
        t4 = call in pp and call not in pp_on and inside == 1 and len(loops) - inside == today - 1
        print(f'T4 preprocessed von: statement has `{call}`; `{step}` in __body {inside}, elsewhere '
              f'{len(loops) - inside} (today\'s ON: {today}, the walk one of them): {"yes" if t4 else "NO"}')
        # C, A, M
        fails += (not t1) + (not only_ins) + bool(reds) + (not t4)
        for cc in CCS:
            for lvl in ('O2', 'O3'):
                st = subprocess.run([cc, f'-{lvl}', '-std=gnu11', '-Wall', '-Wextra', '-Wshadow', '-Werror', '-c',
                                     '-o', f'{wd}/von.{cc}.{lvl}.o', f'{wd}/von.c'], capture_output=True, text=True)
                subprocess.run([cc, f'-{lvl}', '-w', '-c', '-o', f'{wd}/on.{cc}.{lvl}.o', f'{wd}/on.c'], check=True)
                exe = f'{wd}/drv.{cc}.{lvl}'
                lk = subprocess.run([cc, f'-{lvl}', '-w', '-o', exe, f'{wd}/driver.c', f'{wd}/rd.o',
                                     f'{wd}/von.{cc}.{lvl}.o'], capture_output=True, text=True)
                ans = subprocess.run([exe], capture_output=True, text=True, timeout=600) if lk.returncode == 0 else None
                nv, no = neon_counts(f'{wd}/von.{cc}.{lvl}.o'), neon_counts(f'{wd}/on.{cc}.{lvl}.o')
                ok = st.returncode == 0 and ans is not None and ans.returncode == 0 and nv['tbl'] > 0 and no['tbl'] == 0
                fails += not ok
                print(f'{cc} -{lvl}: strict {"clean" if st.returncode == 0 else "FAIL " + st.stderr[:200]}; '
                      f'answers vs default build: {ans.stdout.strip() if ans else "LINK FAIL " + lk.stderr[:200]}'
                      f'{" rc " + str(ans.returncode) if ans and ans.returncode else ""}; '
                      f'NEON in von.o tbl/cmtst/shrn {nv["tbl"]}/{nv["cmtst"]}/{nv["shrn"]}, '
                      f'in today\'s ON on.o {no["tbl"]}/{no["cmtst"]}/{no["shrn"]}')
        sys.stdout.flush()
    print(f'TOTAL failures {fails}')
    return 1 if fails else 0


sys.exit(main())
